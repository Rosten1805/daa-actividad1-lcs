# Subsecuencia común más larga (LCS): tres enfoques

**Profesor:** Bernardo Ronquillo Japón
**Fecha:** 26/11/2026

Código de la Actividad 1 de *Diseño Avanzado de Algoritmos*. Se comparan tres
implementaciones del cálculo de la LCS de dos cadenas:

| Versión | Fichero | Técnica | Tiempo | Memoria |
|---|---|---|---|---|
| A | `lcs/recursiva.py` | Recursión directa, sin memorización | O(2^(m+n)) en el peor caso | O(m+n) (pila) |
| B | `lcs/hirschberg.py` | Divide y vencerás de Hirschberg | O(m·n) | O(m+n) |
| C | `lcs/dinamica.py` | Programación dinámica tabular | O(m·n) | O(m·n) |

Solo se usa la biblioteca estándar de Python para los algoritmos; `matplotlib`
hace falta únicamente para dibujar las gráficas.

## Requisitos

- Python 3.10 o superior.
- `make` (en Windows vale con Git Bash, WSL, o ejecutar a mano los comandos del Makefile).
- Opcional: `pip install matplotlib` para generar las gráficas.

## Ejecución con un único comando

```bash
make
```

Esto lanza, por este orden:

1. `make test`: el juego de pruebas (`tests/test_lcs.py`), que compara las tres
   versiones con una búsqueda por fuerza bruta en 200 parejas aleatorias y con
   el ejemplo del Entrenamiento 3 del tema 3.
2. `make experimentos`: genera los datasets en `datos/` (semilla fija 2025) y
   mide tiempo de CPU y pico de memoria de cada versión. Cada medición se hace en
   un proceso nuevo. Escribe `resultados/resultados.csv`, `resultados/llamadas_A.csv`
   y `resultados/entorno.json`. Tarda unos minutos, casi todos dedicados a la versión A.
3. `make graficas`: genera `resultados/fig_grande.png` y `resultados/fig_pequena.png`.

Sin `make`:

```bash
python3 -m unittest -v tests.test_lcs
python3 experimentos.py
python3 graficas.py
```

## Uso directo

```python
from lcs import lcs_recursiva, lcs_hirschberg, lcs_dinamica
lcs_dinamica("ABCBDAB", "BDCABA")   # 'BCBA'
```

## Qué se mide

- **Tiempo de CPU**: `time.process_time()` alrededor de la llamada; mediana de 5 ejecuciones.
- **Memoria**: pico de memoria reservada por el algoritmo según `tracemalloc`, y
  pico de memoria residente del proceso (`ru_maxrss`). El segundo incluye los
  ~10 MiB que ocupa el propio intérprete, cuyo valor se guarda en `entorno.json`.
