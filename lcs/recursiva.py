"""Versión A: LCS por recursión directa, sin memorización.

Se sigue literalmente la definición recursiva del problema:

    LCS(i, j) = ""                                   si i == 0 o j == 0
    LCS(i, j) = LCS(i-1, j-1) + a[i-1]               si a[i-1] == b[j-1]
    LCS(i, j) = la más larga de LCS(i-1, j), LCS(i, j-1)   en otro caso

No se guarda ningún resultado intermedio, así que los mismos subproblemas
se recalculan muchas veces. Es intencionado: es la versión de referencia
para ver el coste exponencial.
"""

import sys


class ContadorLlamadas:
    """Lleva la cuenta de las llamadas recursivas (útil para el análisis)."""

    def __init__(self):
        self.llamadas = 0


def lcs_recursiva(a: str, b: str, contador: ContadorLlamadas | None = None) -> str:
    # La profundidad máxima de la recursión es len(a) + len(b)
    limite = len(a) + len(b) + 100
    if sys.getrecursionlimit() < limite:
        sys.setrecursionlimit(limite)

    def resolver(i: int, j: int) -> str:
        if contador is not None:
            contador.llamadas += 1
        if i == 0 or j == 0:
            return ""
        if a[i - 1] == b[j - 1]:
            return resolver(i - 1, j - 1) + a[i - 1]
        izq = resolver(i - 1, j)
        arr = resolver(i, j - 1)
        return izq if len(izq) >= len(arr) else arr

    return resolver(len(a), len(b))
