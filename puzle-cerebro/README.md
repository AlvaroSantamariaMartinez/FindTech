# Cerebro puzle: prototipo

Parte un cerebro en 73 piezas imprimibles que se montan sobre un núcleo. El diseño y las cifras están en MRAnalyzer, rama
`agentes/puzle-cerebro`, `.claude/runs/2026-12-22-puzle-cerebro/01-plan.md`. Es código de prueba, no de la aplicación.

1. Compilar: `gcc -O3 -march=native -fopenmp -shared -fPIC barrido.c -o barrido.so -lm`, y `corte.c` igual con `-ffast-math`.
2. `redes.py`: la T1 pública, a `etiquetas.npz` (necesita los pesos de SynthSeg y de su parcelación).
3. `medir_ab.py 0 2 0.5` y `medir_ab.py 1 2 0.5`: opciones (a) y (b). Crea `a1.npy` y `a2.npy`, que usan los demás.
4. `bc.npy`, el reparto de partida de (c): `variante_b(a, 1.5, 2.5)` y `una_pieza` de `partes.py`, sobre `a1.npy`.
5. `todo.sh`: cortes, reparto a 0,5 mm y bases. Unos 6 minutos con 4 núcleos.
6. `mallas.py` (los STL), `choque_stl.py` (la comprobación), `control.py`, `cifras.py` y `dibujo.py`.

`bases.json` guarda la dirección de montaje, los imanes y el número de cada pieza. `lista()` da el orden de desmontaje.

## Núcleo de una pieza (el recomendado)
Los pasos de arriba dan el núcleo en dos mitades. Para el de una pieza:

1. En la carpeta principal, tras `todo.sh`: `grupos.py e` (unos 9 minutos). Deja `entero.pkl`.
2. En `nucleo_entero/`, copiar los `.so`, `a1.npy`, `a2.npy`, `bc.npy`, `etiquetas.npz` y los `.py` que no estén ya.
3. `preparar.py`; `fino.py 0`; `fino.py f`; `unir.py`; `despejar.py final2.npy final3.npy`; `bases.py`;
   `despejar.py final4.npy final5.npy`; `mallas.py`; `verificar.py final5.npy 0`; `choque_stl.py`; `dibujo.py`.
