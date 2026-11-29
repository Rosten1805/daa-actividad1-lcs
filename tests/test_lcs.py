"""Juego de pruebas de las tres versiones.

Una LCS no es única, así que no se compara la cadena devuelta sino que se
comprueba que (1) es subsecuencia de ambas entradas y (2) tiene la longitud
óptima, calculada por fuerza bruta en los casos pequeños.
"""

import itertools
import random
import unittest

from lcs import lcs_dinamica, lcs_hirschberg, lcs_recursiva
from lcs.dinamica import tabla_lcs


def es_subsecuencia(s: str, t: str) -> bool:
    it = iter(t)
    return all(c in it for c in s)


def longitud_fuerza_bruta(a: str, b: str) -> int:
    """Prueba todas las subsecuencias de a, de más larga a más corta."""
    for k in range(len(a), -1, -1):
        for idx in itertools.combinations(range(len(a)), k):
            if es_subsecuencia("".join(a[i] for i in idx), b):
                return k
    return 0


TODAS = [lcs_recursiva, lcs_hirschberg, lcs_dinamica]
RAPIDAS = [lcs_hirschberg, lcs_dinamica]


class CasosLimite(unittest.TestCase):
    def comprobar(self, a, b, esperado, funciones=TODAS):
        for f in funciones:
            with self.subTest(f=f.__name__, a=a, b=b):
                r = f(a, b)
                self.assertEqual(len(r), esperado)
                self.assertTrue(es_subsecuencia(r, a) and es_subsecuencia(r, b))

    def test_cadenas_vacias(self):
        self.comprobar("", "", 0)
        self.comprobar("ABC", "", 0)
        self.comprobar("", "ABC", 0)

    def test_sin_simbolos_comunes(self):
        self.comprobar("AAAA", "TTTT", 0)

    def test_cadenas_iguales(self):
        self.comprobar("GATTACA", "GATTACA", 7)

    def test_una_contenida_en_otra(self):
        self.comprobar("ACE", "ABCDE", 3)

    def test_un_solo_simbolo(self):
        self.comprobar("A", "TTAT", 1)
        self.comprobar("CGTG", "G", 1)

    def test_ejemplo_clasico(self):
        # Ejemplo de Cormen et al.: LCS("ABCBDAB", "BDCABA") tiene longitud 4
        self.comprobar("ABCBDAB", "BDCABA", 4)

    def test_ejemplo_del_temario(self):
        # Entrenamiento 3 del tema 3; la LCS indicada tiene 20 símbolos
        a = "ACCGGTCGAGTGCGCGGAAGCCGGCCGAA"
        b = "GTCGTTCGGAATGCCGTTGCTCTGTAAA"
        self.comprobar(a, b, 20, funciones=RAPIDAS)
        self.assertTrue(es_subsecuencia("GTCGTCGGAAGCCGGCCGAA", a))
        self.assertEqual(tabla_lcs(a, b)[-1][-1], 20)


class Aleatorios(unittest.TestCase):
    def test_contra_fuerza_bruta(self):
        rng = random.Random(1234)
        for _ in range(200):
            a = "".join(rng.choice("ACGT") for _ in range(rng.randint(0, 9)))
            b = "".join(rng.choice("ACGT") for _ in range(rng.randint(0, 9)))
            optimo = longitud_fuerza_bruta(a, b)
            for f in TODAS:
                r = f(a, b)
                self.assertEqual(len(r), optimo, (f.__name__, a, b))
                self.assertTrue(es_subsecuencia(r, a) and es_subsecuencia(r, b))

    def test_hirschberg_igual_que_dinamica_en_cadenas_largas(self):
        rng = random.Random(99)
        for n in (50, 137, 400):
            a = "".join(rng.choice("ACGT") for _ in range(n))
            b = "".join(rng.choice("ACGT") for _ in range(n + 13))
            r_b, r_c = lcs_hirschberg(a, b), lcs_dinamica(a, b)
            self.assertEqual(len(r_b), len(r_c))
            self.assertTrue(es_subsecuencia(r_b, a) and es_subsecuencia(r_b, b))


if __name__ == "__main__":
    unittest.main()
