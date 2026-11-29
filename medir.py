"""Mide una ejecución aislada de un algoritmo sobre una pareja de cadenas.

Se lanza siempre como proceso nuevo (lo invoca experimentos.py) para que la
memoria de una medición no contamine la siguiente. Imprime una línea JSON.

    python3 medir.py <algoritmo> <fichero_pareja> <modo>

modo = "tiempo"  -> tiempo de CPU (time.process_time) de la llamada
modo = "memoria" -> pico de memoria reservada por Python (tracemalloc) y
                    pico de memoria residente del proceso (ru_maxrss)
"""

import json
import resource
import sys
import time
import tracemalloc

from lcs import ALGORITMOS


def main():
    nombre, fichero, modo = sys.argv[1], sys.argv[2], sys.argv[3]
    with open(fichero, encoding="ascii") as f:
        a, b = f.read().split()
    funcion = ALGORITMOS[nombre]
    salida = {"algoritmo": nombre, "m": len(a), "n": len(b)}

    if modo == "tiempo":
        t0 = time.process_time()
        r = funcion(a, b)
        salida["cpu_s"] = time.process_time() - t0
    else:
        tracemalloc.start()
        r = funcion(a, b)
        _, pico = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        salida["pico_tracemalloc_kib"] = pico / 1024
        # En Linux ru_maxrss viene en KiB
        salida["pico_rss_kib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss

    salida["longitud_lcs"] = len(r)
    print(json.dumps(salida))


if __name__ == "__main__":
    main()
