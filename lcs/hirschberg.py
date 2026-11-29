"""Versión B: LCS con el algoritmo divide y vencerás de Hirschberg (1975).

Idea: partir a por la mitad (a1 = a[:mitad], a2 = a[mitad:]) y buscar el
punto k de b donde conviene cortar para que

    |LCS(a1, b[:k])| + |LCS(a2, b[k:])|

sea máximo. Para encontrar k basta con dos pasadas de programación dinámica
que solo guardan la última fila (una hacia delante con a1 y otra hacia atrás
con a2 invertida). Luego se resuelven los dos subproblemas por separado y se
concatenan los resultados.

Tiempo O(m*n) y memoria O(m + n), sin contar la pila de recursión, que tiene
profundidad O(log m).
"""


def ultima_fila(a: str, b: str) -> list[int]:
    """Devuelve la última fila de la tabla LCS de a y b usando O(len(b)) memoria."""
    n = len(b)
    anterior = [0] * (n + 1)
    actual = [0] * (n + 1)
    for ai in a:
        for j in range(1, n + 1):
            if ai == b[j - 1]:
                actual[j] = anterior[j - 1] + 1
            else:
                x, y = anterior[j], actual[j - 1]
                actual[j] = x if x >= y else y
        anterior, actual = actual, anterior
    return anterior


def lcs_hirschberg(a: str, b: str) -> str:
    m, n = len(a), len(b)

    # Casos base: problemas triviales que se resuelven directamente
    if m == 0 or n == 0:
        return ""
    if m == 1:
        return a if a in b else ""
    if n == 1:
        return b if b in a else ""

    # Dividir
    mitad = m // 2
    a1, a2 = a[:mitad], a[mitad:]
    izq = ultima_fila(a1, b)
    der = ultima_fila(a2[::-1], b[::-1])

    # Elegir el corte k que maximiza la suma
    mejor_k, mejor = 0, -1
    for k in range(n + 1):
        valor = izq[k] + der[n - k]
        if valor > mejor:
            mejor, mejor_k = valor, k

    # Vencer y combinar
    return lcs_hirschberg(a1, b[:mejor_k]) + lcs_hirschberg(a2, b[mejor_k:])
