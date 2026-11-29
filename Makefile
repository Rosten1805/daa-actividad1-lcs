# Uso:  make          -> pruebas + experimentos + gráficas
#       make test     -> solo el juego de pruebas
#       make limpiar  -> borra datasets y resultados generados
PYTHON ?= python3

all: test experimentos graficas

test:
	$(PYTHON) -m unittest -v tests.test_lcs

experimentos:
	$(PYTHON) experimentos.py

graficas:
	$(PYTHON) graficas.py

limpiar:
	rm -rf datos resultados/*.csv resultados/*.png resultados/*.json

.PHONY: all test experimentos graficas limpiar
