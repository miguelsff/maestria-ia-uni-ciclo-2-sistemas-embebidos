"""Prepara cuatro escenarios Wokwi y, con --hex, ejecuta el firmware del Uno."""
import argparse
import csv
from itertools import groupby
from pathlib import Path
import shutil
import subprocess


def escenario(caso, filas):
    lineas = [f"name: Imata {caso}", "version: 1", "author: Grupo 3", "steps:"]

    def control(pieza, nombre, valor):
        lineas.append(f"  - set-control: {{part-id: {pieza}, name: {nombre}, value: {valor}}}")

    for f in filas:
        i = int(f["intervalo"])
        lineas.append(f"  - wait-serial: 'INICIO i={i}'")
        control("term", "temperature", float(f["T_C"]))
        control("dht", "humidity", int(f["HR_pct"]))
        if int(f["pulsos"]):
            lineas.append("  - delay: 250ms")  # Primer cierre tras la apertura estable.
        for _ in range(int(f["pulsos"])):
            control("lluvia", "pressed", 1)
            lineas.append("  - delay: 150ms")
            control("lluvia", "pressed", 0)
            lineas.append("  - delay: 250ms")
    # El siguiente anuncio confirma que ya salió el último RESUMEN completo.
    lineas.append(f"  - wait-serial: 'INICIO i={i + 1}'")
    return "\n".join(lineas) + "\n"


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("salida", type=Path, help="carpeta de trabajo para escenarios y registros")
    cli.add_argument("--hex", type=Path, help="firmware compilado de este sketch para Arduino Uno")
    args = cli.parse_args()
    carpeta = args.salida.resolve()
    carpeta.mkdir(parents=True, exist_ok=True)
    wokwi = Path(__file__).resolve().parents[1]
    with (wokwi.parent / "modelo-predictivo/casos.csv").open(encoding="utf-8") as archivo:
        for caso, filas in groupby(csv.DictReader(archivo), key=lambda f: f["caso"]):
            (carpeta / f"{caso}.yaml").write_text(escenario(caso, filas), encoding="utf-8")
    print(f"Escenarios A-D en {carpeta}.", flush=True)
    if args.hex:
        shutil.copyfile(args.hex, carpeta / "programa.hex")
        shutil.copyfile(wokwi / "diagram.json", carpeta / "diagram.json")
        (carpeta / "wokwi.toml").write_text(
            '[wokwi]\nversion = 1\nfirmware = "programa.hex"\n', encoding="utf-8"
        )
        for caso in "ABCD":
            subprocess.run(
                ["wokwi-cli", ".", "--scenario", f"{caso}.yaml", "--timeout", "230000",
                 "--serial-log-file", f"{caso}.txt"], cwd=carpeta, check=True
            )
