"""Lee resultados/resultados.csv y dibuja las gráficas de la memoria.

Requiere matplotlib (pip install matplotlib). Si no está instalado, avisa y
termina sin error: los CSV siguen siendo el resultado principal.
"""

import csv
import os

RAIZ = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(RAIZ, "resultados")

ESTILO = {
    "A_recursiva": ("A · recursiva", "#c0392b", "o"),
    "B_hirschberg": ("B · Hirschberg", "#2471a3", "s"),
    "C_dinamica": ("C · PD tabular", "#1e8449", "^"),
}


def cargar():
    with open(os.path.join(RES, "resultados.csv"), newline="") as f:
        return [r for r in csv.DictReader(f) if r["estado"] == "ok"]


def serie(filas, nombre, alg, campo):
    xs, ys = [], []
    for r in filas:
        if r["serie"] == nombre and r["algoritmo"] == alg:
            xs.append(int(r["n"]))
            ys.append(float(r[campo]))
    return xs, ys


def main():
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib no está instalado; se omiten las gráficas.")
        return

    filas = cargar()
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False})

    # Figura 1: tiempo y memoria de B y C en la serie grande
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 2.9))
    for alg in ("B_hirschberg", "C_dinamica"):
        etiqueta, color, marca = ESTILO[alg]
        x, y = serie(filas, "grande", alg, "cpu_s")
        ax1.loglog(x, y, marker=marca, color=color, label=etiqueta)
        x, y = serie(filas, "grande", alg, "pico_tracemalloc_kib")
        ax2.loglog(x, [v / 1024 for v in y], marker=marca, color=color, label=etiqueta)
    ax1.set(xlabel="longitud n de cada cadena", ylabel="tiempo de CPU (s)", title="Tiempo")
    ax2.set(xlabel="longitud n de cada cadena", ylabel="pico de memoria (MiB)", title="Memoria")
    tamanos = sorted({int(r["n"]) for r in filas if r["serie"] == "grande"})
    for ax in (ax1, ax2):
        ax.set_xticks(tamanos, [str(t) for t in tamanos], minor=False)
        ax.set_xticks([], minor=True)
        ax.grid(True, which="major", alpha=0.3)
        ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(RES, "fig_grande.png"), dpi=200)

    # Figura 2: las tres versiones en cadenas pequeñas (eje y logarítmico)
    fig, ax = plt.subplots(figsize=(7.2, 2.7))
    for alg in ESTILO:
        etiqueta, color, marca = ESTILO[alg]
        x, y = serie(filas, "pequena", alg, "cpu_s")
        ax.semilogy(x, [max(v, 1e-6) for v in y], marker=marca, color=color, label=etiqueta + " (aleatorio)")
        if alg == "A_recursiva":
            x, y = serie(filas, "peor_caso", alg, "cpu_s")
            ax.semilogy(x, [max(v, 1e-6) for v in y], marker=marca, color=color,
                        linestyle="--", label=etiqueta + " (peor caso)")
    ax.set(xlabel="longitud n de cada cadena", ylabel="tiempo de CPU (s)")
    ax.grid(True, which="major", alpha=0.3)
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(RES, "fig_pequena.png"), dpi=200)
    print("Gráficas guardadas en", RES)


if __name__ == "__main__":
    main()
