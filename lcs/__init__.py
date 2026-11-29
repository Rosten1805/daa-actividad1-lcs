from .recursiva import lcs_recursiva
from .hirschberg import lcs_hirschberg
from .dinamica import lcs_dinamica

ALGORITMOS = {
    "A_recursiva": lcs_recursiva,
    "B_hirschberg": lcs_hirschberg,
    "C_dinamica": lcs_dinamica,
}
