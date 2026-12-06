"""Ejecuta el .ino en PC con entradas controladas. No requiere Arduino ni Wokwi."""
import argparse
import csv
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from probar_contacto import probar_contacto

BASE = Path(__file__).resolve().parent
CASOS = BASE.parent.parent / "modelo-predictivo" / "casos.csv"


def compilar(tmp):
    # Las cuatro interfaces de periféricos se definen antes del .ino en banco.cpp.
    for h in ("OneWire", "DallasTemperature", "DHT", "Servo"):
        (tmp / f"{h}.h").touch()
    exe = tmp / ("banco.exe" if os.name == "nt" else "banco")
    fuente = BASE / "banco.cpp"
    cpp = shutil.which("g++") or shutil.which("clang++")
    if cpp:
        subprocess.run([cpp, "-std=c++17", "-I", tmp, fuente, "-o", exe], check=True)
    elif os.name == "nt":
        vswhere = Path(os.environ["ProgramFiles(x86)"]) / "Microsoft Visual Studio/Installer/vswhere.exe"
        vs = subprocess.check_output([vswhere, "-latest", "-products", "*", "-requires",
              "Microsoft.VisualStudio.Component.VC.Tools.x86.x64", "-property", "installationPath"], text=True).strip()
        batch = tmp / "compilar.cmd"
        batch.write_text(f'@call "{vs}\\VC\\Auxiliary\\Build\\vcvars64.bat" > nul\n'
                         f'@cl /nologo /EHsc /utf-8 /std:c++17 /I"{tmp}" "{fuente}" '
                         f'/Fo"{tmp / "banco.obj"}" /Fe"{exe}"\n')
        subprocess.run(["cmd.exe", "/d", "/c", str(batch)], cwd=BASE, check=True)
    else:
        raise SystemExit("Instale un compilador C++ (g++ o clang++).")
    return exe


def registros(salida, tipo):
    return [dict(c.split("=", 1) for c in linea.split()[1:])
            for linea in salida.splitlines() if linea.startswith(tipo + " ")]


def probar(exe, nombre, filas, carpeta):
    entradas = "".join(f"{t} {h} {p}\n" for t, h, p in filas)
    log = subprocess.check_output([exe], input=entradas, text=True)
    r = registros(log, "RESUMEN")
    salidas = registros(log, "SALIDA_PC")
    assert len(r) == len(salidas) == len(filas)
    assert len(registros(log, "MUESTRA")) == 5 * len(filas)
    assert [int(i["pulsos"]) for i in r] == [int(i[2]) for i in filas]
    assert all(i["tonos"] == j["tonos"] and i["servo_deg"] == j["servo_deg"]
               for i, j in zip(r, salidas))
    cierres = registros(log, "CIERRE")
    if nombre in "ABCD" and len(nombre) == 1:
        cerrado = nombre in "AC"
        assert all(i["riesgo"] == "NA" for i in r[:5])
        assert r[5]["motivo"] == ("riesgo_previsto" if cerrado else "riesgo_bajo")
        assert len(cierres) == int(cerrado)
        assert int(salidas[-1]["cierres"]) == int(cerrado)
        assert int(salidas[-1]["tonos"]) == int(cerrado)
        if nombre == "A":
            assert r[6]["motivo"] == "riesgo_previsto"
    elif nombre == "lluvia":
        assert r[0]["lluvia_mm"] == "1.0000"
        assert [i["lluvia6h_mm"] for i in r] == ["NA"] * 5 + ["1.0000", "0.0000"]
    elif nombre == "recuperacion":
        assert r[6]["motivo"] == "lectura_invalida"
        assert [int(i["validos"]) for i in r[6:]] == list(range(7))
        assert all(i["riesgo"] == "NA" for i in r[6:12]) and r[12]["riesgo"] != "NA"
    elif nombre == "termometro_ausente":
        assert r[0]["T_C"] == "NA" and r[0]["riesgo"] == "NA" and not cierres
    else:  # 0 °C, tanto con humedad válida como ausente.
        assert len(cierres) == 1 and cierres[0]["motivo"] == "frio_presente"
        assert log.index("CIERRE") < log.index("MUESTRA i=1 n=1")
        assert salidas[-1] == {"servo_deg": "90", "cierres": "1", "tonos": "1"}
    if carpeta:
        (carpeta / f"{nombre}.txt").write_text(
            "# Banco C++ en PC. Perifericos sustituidos. Reloj de prueba sin coste de calculo.\n"
            "# latencia_ms y orden_us no son mediciones del Arduino ni de Wokwi.\n" + log,
            encoding="utf-8")
    print(f"{nombre}: OK ({len(filas)} intervalos, {len(cierres)} cierres)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--guardar", type=Path, help="Carpeta opcional para los registros")
    carpeta = parser.parse_args().guardar
    if carpeta:
        carpeta.mkdir(parents=True, exist_ok=True)
    casos = {}
    with CASOS.open(encoding="utf-8-sig", newline="") as f:
        for fila in csv.DictReader(f):
            casos.setdefault(fila["caso"], []).append((fila["T_C"], fila["HR_pct"], fila["pulsos"]))
    tibio = (10, 60, 0)
    casos.update(lluvia=[(10, 60, 10)] + [tibio] * 6,
                 recuperacion=[tibio] * 6 + [(10, "nan", 0)] + [tibio] * 6,
                 termometro_ausente=[(-127, 80, 0)], cero=[(0, 80, 0)],
                 cero_sin_humedad=[(0, "nan", 0)])
    with tempfile.TemporaryDirectory() as tmp:
        exe = compilar(Path(tmp))
        for nombre, filas in casos.items():
            probar(exe, nombre, filas, carpeta)
        probar_contacto(exe, carpeta)
