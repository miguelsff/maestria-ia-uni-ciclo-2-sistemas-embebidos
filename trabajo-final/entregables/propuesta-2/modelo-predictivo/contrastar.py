"""Contrasta el monitor del firmware con las lecturas y el modelo de scikit-learn."""
from math import isclose
import re

import pandas as pd


def leer_serial(ruta):
    registros = {"MUESTRA": [], "RESUMEN": [], "CIERRE": []}
    for linea in ruta.read_text(encoding="utf-8-sig").splitlines():
        tipo = re.search(r"\b(MUESTRA|RESUMEN|CIERRE) ", linea)
        if tipo:
            registros[tipo[1]].append(dict(re.findall(r"(\w+)=([^\s]+)", linea[tipo.end():])))
    return registros


def contrastar(carpeta, secuencias, modelo, umbral):
    """Las cuatro entradas de Python se reconstruyen sin usar el riesgo del Arduino."""
    decisiones = 0
    max_error = 0
    print(f"\nContraste del monitor: {carpeta}")
    print("Caso   T °C     Δ2h °C  HR %   mm  p Python   p Arduino  ángulo  tonos  latencia ms")
    for caso, filas in secuencias.groupby("caso"):
        reg = leer_serial(carpeta / f"{caso}.txt")
        temperaturas, pulsos = [], []
        cerrada = False
        dif_t = dif_hr = 0
        for f in filas.itertuples():
            i = f.intervalo
            def exigir(prueba, detalle):
                if not prueba:
                    raise ValueError(f"{caso}{i}: {detalle}")

            muestras = [r for r in reg["MUESTRA"] if int(r["i"]) == i]
            resumen = [r for r in reg["RESUMEN"] if int(r["i"]) == i]
            cierres = [r for r in reg["CIERRE"] if int(r["i"]) == i]
            exigir(len(resumen) == 1, "falta el resumen o aparece más de una vez")
            exigir([int(m["n"]) for m in muestras] == [1, 2, 3, 4, 5], "se requieren cinco muestras en orden")
            r = resumen[0]
            t = sum(float(m["T_C"]) for m in muestras) / 5
            hr = sum(float(m["HR_pct"]) for m in muestras) / 5
            # El monitor redondea las muestras y las medias a cuatro decimales.
            exigir(isclose(t, float(r["T_C"]), abs_tol=0.00011), "promedio de temperatura distinto")
            exigir(isclose(hr, float(r["HR_pct"]), abs_tol=0.00011), "promedio de humedad distinto")
            temperaturas.append(t)
            dif_t = max(dif_t, abs(t - f.T_C))
            dif_hr = max(dif_hr, abs(hr - f.HR_pct))
            pulsos.append(int(r["pulsos"]))
            exigir(pulsos[-1] == f.pulsos, "pulsaciones distintas al episodio histórico")
            exigir(isclose(float(r["lluvia_mm"]), pulsos[-1] / 10, abs_tol=0.0001), "mm por pulso distintos")
            exigir(int(r["validos"]) == min(i, 6), "número de intervalos válidos distinto")
            aviso = False
            if i < 6:
                exigir(r["riesgo"] == r["cambio2h_C"] == r["lluvia6h_mm"] == "NA"
                       and r["motivo"] == "historial_incompleto", "pronóstico sin historial")
            else:
                delta = t - temperaturas[-3]
                mm = sum(pulsos[-6:]) / 10
                exigir(isclose(float(r["cambio2h_C"]), delta, abs_tol=0.0002), "cambio en 2 h distinto")
                exigir(isclose(float(r["lluvia6h_mm"]), mm, abs_tol=0.0001), "lluvia en 6 h distinta")
                entradas = pd.DataFrame([[t, delta, hr, mm]], columns=modelo.feature_names_in_)
                p = modelo.predict_proba(entradas)[0, 1]
                p_arduino = float(r["riesgo"])
                error = abs(p - p_arduino)
                exigir(error <= 0.001, "el riesgo difiere de Python en más de 0,001")
                max_error = max(max_error, error)
                aviso = p >= umbral
                exigir((p_arduino >= umbral) == aviso, "el umbral produce decisiones distintas")
                exigir(aviso == (caso in ("A", "C")), "la decisión difiere del caso histórico previsto")
                exigir(r["motivo"] == ("riesgo_previsto" if aviso else "riesgo_bajo"), "motivo distinto")
                decisiones += int(i == 6)
                print(f"{caso}{i:1} {t:9.4f} {delta:8.4f} {hr:6.2f} {mm:4.1f}  {p:.6f}   "
                      f"{p_arduino:.6f}  {r['servo_deg']:>5}  {r['tonos']:>5}  {r['latencia_ms']:>11}")
            nueva_orden = aviso and not cerrada
            cerrada = cerrada or aviso
            exigir(len(cierres) == int(nueva_orden), "cantidad inesperada de órdenes de cierre")
            if nueva_orden:
                exigir(cierres[0]["motivo"] == "riesgo_previsto", "orden por otra causa")
                exigir(float(r["latencia_ms"]) >= 0, "falta la marca de tiempo de la orden")
            else:
                exigir(r["latencia_ms"] == "NA", "latencia informada sin una orden nueva")
            exigir(int(r["servo_deg"]) == (90 if cerrada else 0), "ángulo comandado incorrecto")
            exigir(int(r["tonos"]) == int(cerrada), "cantidad de tonos indicada incorrecta")
        print(f"  {caso}: diferencia máxima entre medias leídas y valores históricos "
              f"{dif_t:.4f} °C / {dif_hr:.4f} puntos porcentuales de humedad.")
    print(f"Decisiones al sexto intervalo: {decisiones}/4. Diferencia máxima de riesgo "
          f"con las mismas entradas (incluye A7): {max_error:.8f}.")
