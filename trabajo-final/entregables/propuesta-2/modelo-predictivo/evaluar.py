"""Reproduce la evaluación de la alerta de helada con datos horarios de Imata."""
from pathlib import Path
from argparse import ArgumentParser

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, precision_recall_curve
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


cli = ArgumentParser(description=__doc__)
cli.add_argument("--serial", type=Path, metavar="CARPETA",
                 help="contrastar los registros A.txt, B.txt, C.txt y D.txt del firmware")
args = cli.parse_args()
carpeta = Path(__file__).parent
datos = pd.read_csv(Path(__file__).with_name("imata.csv.gz"), dtype={"FECHA": str, "HORA": str})
datos.index = pd.to_datetime(datos.FECHA + datos.HORA.str.zfill(6), format="%Y%m%d%H%M%S")
print(f"Imata · {len(datos)} registros · {datos.index.min()} a {datos.index.max()}")
# Con un calendario horario continuo, un hueco genera un valor ausente.
datos = datos[["TEMP", "HR", "PP"]].sort_index().asfreq("h")
datos["cambio_2h"] = datos.TEMP - datos.TEMP.shift(2)
datos["lluvia_6h"] = datos.PP.rolling(6).sum()
datos["temp_mas_1h"] = datos.TEMP.shift(-1)
datos["temp_mas_2h"] = datos.TEMP.shift(-2)

# Solo se evalúan decisiones preventivas con todos los datos conocidos.
casos = datos.loc[datos.TEMP > 0].dropna().copy()
casos["helada"] = (casos[["temp_mas_1h", "temp_mas_2h"]].min(axis=1) <= 0).astype(int)
una_hora = pd.Timedelta(hours=1)
horizonte = 2 * una_hora
inicio_validacion = pd.Timestamp("2022-01-01")
inicio_prueba = pd.Timestamp("2023-01-01")
# La etiqueta de cada ejemplo debe conocerse antes de comenzar el siguiente tramo.
entrenamiento = casos[casos.index + horizonte < inicio_validacion]
validacion = casos[(casos.index >= inicio_validacion) & (casos.index + horizonte < inicio_prueba)]
prueba = casos[casos.index >= inicio_prueba]
for nombre, tramo in [("Entrenamiento", entrenamiento), ("Validación", validacion), ("Prueba", prueba)]:
    print(f"{nombre}: {len(tramo)} horas evaluables, {tramo.helada.sum()} positivas")

# Contar cada cruce observado de temperatura positiva a cero o menos una vez.
cruces = datos.index[(datos.TEMP <= 0) & (datos.TEMP.shift(1) > 0) & (datos.index >= inicio_prueba)]
horas_evaluables = set(prueba.index)


def evaluar(nombre, puntaje_validacion, puntaje_prueba):
    """Elige el umbral por F1 en validación y mide su rendimiento en la prueba."""
    precision, sensibilidad, umbrales = precision_recall_curve(validacion.helada, puntaje_validacion)
    suma = precision + sensibilidad
    f1 = np.divide(2 * precision * sensibilidad, suma, out=np.zeros_like(suma), where=suma > 0)
    umbral = umbrales[np.argmax(f1[:-1])]
    alerta = np.asarray(puntaje_prueba) >= umbral
    vn, fp, fn, vp = confusion_matrix(prueba.helada, alerta, labels=[0, 1]).ravel()
    print(f"\n{nombre} · umbral {umbral:.6f}")
    print(f"VP {vp}, FP {fp}, FN {fn}, VN {vn}")
    print(f"Precisión {vp/(vp+fp):.4f}, sensibilidad {vp/(vp+fn):.4f}, F1 {2*vp/(2*vp+fp+fn):.4f}")

    horas_con_alerta = set(prueba.index[alerta])
    evaluables = aviso_1h = aviso_2h = 0
    for cruce in cruces:
        h1, h2 = cruce - una_hora, cruce - horizonte
        if h1 in horas_evaluables or h2 in horas_evaluables:
            evaluables += 1
        if h2 in horas_con_alerta:
            aviso_2h += 1
        elif h1 in horas_con_alerta:
            aviso_1h += 1
    print(f"Cruces observados {len(cruces)}, evaluables {evaluables}, anticipados {aviso_1h + aviso_2h}")
    print(f"Primer aviso a 1 paso horario: {aviso_1h}, a 2 pasos: {aviso_2h}")
    return umbral


for nombre, columnas in [
    ("Tres sensores", ["TEMP", "cambio_2h", "HR", "lluvia_6h"]),
    ("Sin pluviómetro", ["TEMP", "cambio_2h", "HR"]),
    ("Solo temperatura y su cambio", ["TEMP", "cambio_2h"]),
]:
    modelo = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    modelo.fit(entrenamiento[columnas], entrenamiento.helada)
    prob_validacion = modelo.predict_proba(validacion[columnas])[:, 1]
    prob_prueba = modelo.predict_proba(prueba[columnas])[:, 1]
    umbral = evaluar(nombre, prob_validacion, prob_prueba)

    if nombre == "Tres sensores":
        escala, regresion = modelo.steps[0][1], modelo.steps[1][1]
        pesos = regresion.coef_[0] / escala.scale_
        constante = regresion.intercept_[0] - np.dot(pesos, escala.mean_)
        print("Orden de entradas:", ", ".join(columnas))
        print("Coeficientes en unidades originales:", pesos, "constante:", round(constante, 8))

        secuencias = pd.read_csv(carpeta / "casos.csv", parse_dates=["fecha_hora"])
        print("Casos históricos (las temperaturas futuras solo califican el aviso):")
        for caso, filas in secuencias.groupby("caso"):
            for fila in filas.itertuples():
                h = datos.loc[fila.fecha_hora]
                if not np.allclose([fila.T_C, fila.HR_pct, fila.pulsos / 10], [h.TEMP, h.HR, h.PP]):
                    raise ValueError(f"{caso}{fila.intervalo}: el estímulo no coincide con Imata.")
                if fila.intervalo >= 6:
                    p = prob_prueba[prueba.index.get_loc(fila.fecha_hora)]
                    print(f"{caso}{fila.intervalo}  {fila.fecha_hora}  T={h.TEMP:g} °C  "
                          f"cambio={h.cambio_2h:g} °C  HR={h.HR:g} %  lluvia={h.lluvia_6h:g} mm  "
                          f"p={p:.6f}  aviso={'sí' if p >= umbral else 'no'}  "
                          f"+1h={h.temp_mas_1h:g} °C  +2h={h.temp_mas_2h:g} °C")
        if args.serial:
            from contrastar import contrastar
            contrastar(args.serial, secuencias, modelo, umbral)

# Invertir el signo permite expresar ambas referencias como «mayor puntaje, mayor riesgo».
evaluar("Umbral de temperatura actual (puntaje = -T)", -validacion.TEMP, -prueba.TEMP)
evaluar("Extrapolación a 2 h (puntaje = -(T + cambio_2h))",
        -(validacion.TEMP + validacion.cambio_2h), -(prueba.TEMP + prueba.cambio_2h))
