"""Reproduce la señal física registrada en D2 y casos límite en el sketch compilado."""
import re
import subprocess
from pathlib import Path


def reproducir(exe, eventos, fin, agrupar_us=0, bloqueo=(0, 0)):
    # El pin siempre sigue la grabación. En la prueba de agrupamiento solo se
    # entrega una interrupción por ventana y el ISR lee el nivel en ese instante.
    # La duración de la ventana es una condición de prueba, no una medición del AVR.
    if agrupar_us:
        entradas = [(us, 0, nivel, 0) for us, nivel in eventos]
        despachos = {(us // agrupar_us + 1) * agrupar_us for us, _ in eventos if us}
        entradas += [(us, 1, -1, 1) for us in despachos]
        entradas.sort(key=lambda fila: fila[:2])
    else:
        entradas = [(us, 0, nivel, int(us > 0)) for us, nivel in eventos]
    datos = "".join(f"{us} {nivel} {atender}\n" for us, _, nivel, atender in entradas)
    salida = subprocess.check_output([str(exe), "--traza", str(fin), *map(str, bloqueo)],
                                     input=datos, text=True)
    return [int(p) for p in re.findall(r"^RESUMEN .*? pulsos=(\d+)", salida, re.M)]


def probar_contacto(exe, carpeta=None):
    archivo = Path(__file__).with_name("contacto-b-original.vcd")
    texto = archivo.read_text(encoding="ascii")
    assert "$timescale 1ns $end" in texto and "$var wire 1 ! Contacto_D2 $end" in texto
    eventos = [(int(ns) // 1000, int(nivel))
               for ns, nivel in re.findall(r"#(\d+)\s+([01])!", texto)]
    assert len(eventos) == 2174
    esperados = [2, 3, 3, 2]
    resultados = []
    for grupo, bloqueo in [(0, (0, 0)), (16, (0, 0)), (64, (1_900_000, 3_500_000))]:
        nombre = f"D2 grabado, ventana de interrupcion {grupo} us, bloqueo loop {bloqueo}"
        medidos = reproducir(exe, eventos, 122_000_000, grupo, bloqueo)
        assert medidos == esperados, (nombre, medidos, esperados)
        resultados.append(f"{nombre}: {medidos}, total={sum(medidos)}")

    # Arranque cerrado, espurio bajo de 2 ms, un cierre largo, apertura de solo
    # 20 ms y un segundo cierre real que ocurre con el loop detenido.
    limites = [(0, 0), (100_000, 1), (200_000, 0), (202_000, 1),
               (300_000, 0), (2_000_000, 1), (2_020_000, 0), (2_120_000, 1),
               (2_250_000, 0), (2_351_000, 1)]
    medidos = reproducir(exe, limites, 30_000_000, 16, (2_200_000, 2_400_000))
    assert medidos == [2], medidos
    resultados.append(f"Arranque cerrado, espurio y reapertura corta: {medidos}")
    print("Contacto D2: OK (3 reproducciones del VCD y 1 ensayo de limites)")
    if carpeta:
        (carpeta / "contacto-D2.txt").write_text(
            "# Banco C++ en PC. Entrada VCD de Wokwi; los resultados son del banco.\n"
            + "\n".join(resultados) + "\n", encoding="utf-8")
