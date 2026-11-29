"""Versión C: LCS por programación dinámica tabular.

Se rellena una tabla L de (m+1) x (n+1) de arriba abajo y de izquierda a
derecha, de forma que L[i][j] es la longitud de la LCS de a[:i] y b[:j].
Después se recorre la tabla desde L[m][n] hacia atrás para reconstruir la
subsecuencia. Tiempo O(m*n) y memoria O(m*n).

Cada fila es un array('i') (enteros de 4 bytes contiguos) en lugar de una
lista de objetos int: la tabla completa ocupa unos 4*m*n bytes, que es lo
que se esperaría de una implementación tabular "de verdad" en C o Java.
"""

from array import array


def tabla_lcs(a: str, b: str) -> list[array]:
    m, n = len(a), len(b)
    L = [array("i", bytes(4 * (n + 1))) for _ in range(m + 1)]
    for i in range(1, m + 1):
        ai = a[i - 1]
        fila_ant = L[i - 1]
        fila = L[i]
        for j in range(1, n + 1):
            if ai == b[j - 1]:
                fila[j] = fila_ant[j - 1] + 1
            else:
                # max() a mano: en CPython es apreciablemente más rápido
                x, y = fila_ant[j], fila[j - 1]
                fila[j] = x if x >= y else y
    return L


def lcs_dinamica(a: str, b: str) -> str:
    L = tabla_lcs(a, b)
    # Reconstrucción: se deshace el camino desde la esquina inferior derecha
    i, j = len(a), len(b)
    resultado = []
    while i > 0 and j > 0:
        if a[i - 1] == b[j - 1]:
            resultado.append(a[i - 1])
            i -= 1
            j -= 1
        elif L[i - 1][j] >= L[i][j - 1]:
            i -= 1
        else:
            j -= 1
    resultado.reverse()
    return "".join(resultado)
