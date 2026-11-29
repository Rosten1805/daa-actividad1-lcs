"""Genera los datasets, lanza todas las mediciones y guarda los CSV.

Tres series de experimentos:

  * "grande":    parejas aleatorias sobre {A,C,G,T} de 250 a 8000 símbolos.
                 Se ejecutan B y C. A solo se intenta con la pareja más
                 pequeña y un tiempo límite, para dejar constancia de que no
                 termina.
  * "pequena":   parejas aleatorias de 6 a 20 símbolos, donde las tres
                 versiones son ejecutables y se pueden comparar.
  * "peor_caso": parejas sin ningún símbolo en común (a sobre {A,C}, b sobre
                 {G,T}); es el peor caso de la versión A.

Todas las cadenas salen de un generador con semilla fija, así que los
resultados son reproducibles.
"""

import csv
import json
import os
import random
import statistics
import subprocess
import sys
from math import comb

from lcs.recursiva import ContadorLlamadas, lcs_recursiva

RAIZ = os.path.dirname(os.path.abspath(__file__))
DATOS = os.path.join(RAIZ, "datos")
RESULTADOS = os.path.join(RAIZ, "resultados")

SEMILLA = 2025
REPETICIONES = 5          # mediciones de tiempo por caso (se toma la mediana)
LIMITE_A_S = 60           # tiempo máximo que se le deja a la versión A

SERIES = {
    "grande": [250, 500, 1000, 2000, 4000, 8000],
    "pequena": [6, 8, 10, 12, 14, 16, 18, 20],
    "peor_caso": [4, 6, 8, 10, 12, 14],
}


def generar_datasets():
    os.makedirs(DATOS, exist_ok=True)
    rng = random.Random(SEMILLA)
    ficheros = {}
    for serie, tamanos in SERIES.items():
        for n in tamanos:
            if serie == "peor_caso":
                a = "".join(rng.choice("AC") for _ in range(n))
                b = "".join(rng.choice("GT") for _ in range(n))
            else:
                a = "".join(rng.choice("ACGT") for _ in range(n))
                b = "".join(rng.choice("ACGT") for _ in range(n))
            ruta = os.path.join(DATOS, f"{serie}_{n:05d}.txt")
            with open(ruta, "w", encoding="ascii") as f:
                f.write(a + "\n" + b + "\n")
            ficheros[(serie, n)] = ruta
    return ficheros


def lanzar(algoritmo, fichero, modo, limite=None):
    """Ejecuta medir.py en un proceso nuevo. Devuelve el dict o None si se agota el tiempo."""
    try:
        proc = subprocess.run(
            [sys.executable, os.path.join(RAIZ, "medir.py"), algoritmo, fichero, modo],
            capture_output=True, text=True, timeout=limite, check=True, cwd=RAIZ,
        )
    except subprocess.TimeoutExpired:
        return None
    return json.loads(proc.stdout)


def medir_caso(algoritmo, fichero, limite=None):
    tiempos = []
    for _ in range(REPETICIONES):
        r = lanzar(algoritmo, fichero, "tiempo", limite)
        if r is None:
            return None
        tiempos.append(r["cpu_s"])
        # Si una ejecución ya tarda mucho no merece la pena repetirla 5 veces
        if r["cpu_s"] > 10:
            break
    mem = lanzar(algoritmo, fichero, "memoria", None if limite is None else limite * 3)
    if mem is None:
        return None
    return {
        "cpu_s": statistics.median(tiempos),
        "cpu_min_s": min(tiempos),
        "cpu_max_s": max(tiempos),
        "pico_tracemalloc_kib": mem["pico_tracemalloc_kib"],
        "pico_rss_kib": mem["pico_rss_kib"],
        "longitud_lcs": mem["longitud_lcs"],
    }


def memoria_base_interprete():
    """RSS de un proceso que solo arranca Python e importa el paquete."""
    codigo = "import resource, lcs; print(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)"
    proc = subprocess.run([sys.executable, "-c", codigo], capture_output=True,
                          text=True, check=True, cwd=RAIZ)
    return int(proc.stdout)


def main():
    os.makedirs(RESULTADOS, exist_ok=True)
    ficheros = generar_datasets()
    filas = []

    plan = []
    for n in SERIES["grande"]:
        plan += [("grande", n, "B_hirschberg"), ("grande", n, "C_dinamica")]
    plan.append(("grande", SERIES["grande"][0], "A_recursiva"))
    for serie in ("pequena", "peor_caso"):
        for n in SERIES[serie]:
            plan += [(serie, n, alg) for alg in ("A_recursiva", "B_hirschberg", "C_dinamica")]

    for serie, n, alg in plan:
        limite = LIMITE_A_S if alg == "A_recursiva" else None
        print(f"[{serie:9s}] n={n:5d}  {alg:13s} ... ", end="", flush=True)
        r = medir_caso(alg, ficheros[(serie, n)], limite)
        fila = {"serie": serie, "n": n, "algoritmo": alg}
        if r is None:
            fila["estado"] = f"no termina en {LIMITE_A_S} s"
            print(fila["estado"])
        else:
            fila["estado"] = "ok"
            fila.update(r)
            print(f"{r['cpu_s']:.4f} s  pico {r['pico_tracemalloc_kib']:.1f} KiB  |LCS|={r['longitud_lcs']}")
        filas.append(fila)

    campos = ["serie", "n", "algoritmo", "estado", "cpu_s", "cpu_min_s", "cpu_max_s",
              "pico_tracemalloc_kib", "pico_rss_kib", "longitud_lcs"]
    with open(os.path.join(RESULTADOS, "resultados.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(filas)

    # Número de llamadas de la versión A (se cuenta en este mismo proceso)
    with open(os.path.join(RESULTADOS, "llamadas_A.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["serie", "n", "llamadas", "cota_2C(2n,n)-1"])
        terminados = {(x["serie"], x["n"]) for x in filas
                      if x["algoritmo"] == "A_recursiva" and x["estado"] == "ok"}
        for serie in ("pequena", "peor_caso"):
            for n in SERIES[serie]:
                if (serie, n) not in terminados:
                    continue
                with open(ficheros[(serie, n)], encoding="ascii") as g:
                    a, b = g.read().split()
                c = ContadorLlamadas()
                lcs_recursiva(a, b, c)
                w.writerow([serie, n, c.llamadas, 2 * comb(2 * n, n) - 1])

    with open(os.path.join(RESULTADOS, "entorno.json"), "w") as f:
        json.dump({
            "python": sys.version,
            "plataforma": sys.platform,
            "rss_base_interprete_kib": memoria_base_interprete(),
            "semilla": SEMILLA,
            "repeticiones": REPETICIONES,
        }, f, indent=2)

    print("\nResultados guardados en", RESULTADOS)


if __name__ == "__main__":
    main()
