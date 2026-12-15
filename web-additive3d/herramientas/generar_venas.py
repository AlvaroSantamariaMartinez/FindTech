"""Genera las venas corticales de la animación de realidad mixta (Soluciones) sobre la foto del biomodelo.

    python generar_venas.py            (desde la carpeta herramientas/, con numpy, scipy y pillow)

Crecimiento vascular por colonización del espacio sobre img/portada-modelo.jpg:
- Los puntos de atracción se reparten por la superficie del modelo con preferencia por los surcos
  (las venas corticales discurren por ellos), así el árbol queda registrado sobre el modelo real.
- Las raíces salen del seno sagital superior (línea media) y las ramas crecen hacia los lados.
- El grosor sigue el modelo de tuberías: crece con el número de ramas que drena.
- El seno sagital superior se ensancha de delante (arriba) hacia atrás (abajo), como en la anatomía real.
Escribe el resultado entre los comentarios <!-- venas:inicio --> y <!-- venas:fin --> de index.html.
"""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

RAIZ = Path(__file__).resolve().parent.parent
rng = np.random.default_rng(7)

# ---------- Máscara del modelo y mapa de surcos ----------
im = np.asarray(Image.open(RAIZ / 'img/portada-modelo.jpg').convert('RGB')).astype(float) / 255
mx, mn = im.max(2), im.min(2)
mascara = ndi.binary_opening((mx - mn) / (mx + 1e-6) > 0.16, iterations=2)
lab, n = ndi.label(mascara)
mascara = lab == 1 + np.argmax(ndi.sum(mascara, lab, range(1, n + 1)))
mascara = ndi.binary_fill_holes(ndi.binary_closing(ndi.binary_fill_holes(mascara), iterations=4))
dentro = ndi.binary_erosion(mascara, iterations=22)
lum = im.mean(2)
surco = np.clip(ndi.gaussian_filter(lum, 9) - ndi.gaussian_filter(lum, 1.5), 0, None)   # valles oscuros
surco = surco / np.percentile(surco[dentro], 99)

def x_media(y):                       # cisura interhemisférica en la foto
    return 632 - 0.0656 * (y - 70)

# ---------- Puntos de atracción ----------
ys, xs = np.nonzero(dentro)
peso = np.clip(surco[ys, xs], 0, 1) ** 1.6 + 0.02
lejos = np.abs(xs - x_media(ys)) > 26
ys, xs, peso = ys[lejos], xs[lejos], peso[lejos]
elegidos = rng.choice(len(xs), 1000, replace=False, p=peso / peso.sum())
atractores = np.stack([xs[elegidos], ys[elegidos]], 1).astype(float)

# ---------- Raíces en el seno sagital ----------
nodos, padre, lado, sesgo = [], [], [], []
for y in np.arange(160, 1000, 88):
    for s in (-1, 1):
        yy = y + (44 if s > 0 else 0) + rng.uniform(-14, 14)
        nodos.append([x_media(yy) + s * 8, yy]); padre.append(-1); lado.append(s)
        # las venas posteriores entran en el seno más oblicuas (contra la corriente): su extremo lateral queda más atrás
        sesgo.append(0.05 + 0.6 * (yy - 150) / 850 + rng.uniform(-0.12, 0.12))
nodos = [np.array(p, float) for p in nodos]

PASO, INFLUENCIA, MATA = 9.0, 95.0, 17.0
vivos = np.ones(len(atractores), bool)
for _ in range(220):
    if not vivos.any():
        break
    arbol = cKDTree(np.array(nodos))
    d, cercano = arbol.query(atractores[vivos])
    idx_vivos = np.nonzero(vivos)[0]
    dirs = {}
    for a, (dist, k) in zip(idx_vivos, zip(d, cercano)):
        if dist > INFLUENCIA:
            continue
        v = atractores[a] - nodos[k]
        dirs.setdefault(k, []).append(v / (np.linalg.norm(v) + 1e-9))
    if not dirs:
        break
    for k, vs in dirs.items():
        v = np.mean(vs, 0)
        v[1] += sesgo[k] * abs(v[0])
        v /= np.linalg.norm(v) + 1e-9
        nuevo = nodos[k] + v * PASO
        s = lado[k]
        if (nuevo[0] - x_media(nuevo[1])) * s < 6:   # no cruzar la línea media
            continue
        yi, xi = int(nuevo[1]), int(nuevo[0])
        if not mascara[yi, xi]:
            continue
        nodos.append(nuevo); padre.append(k); lado.append(s); sesgo.append(sesgo[k] * 0.97)
    arbol = cKDTree(np.array(nodos))
    cerca = arbol.query_ball_point(atractores, MATA)
    vivos &= np.array([len(c) == 0 for c in cerca])

nodos = np.array(nodos); padre = np.array(padre)
N = len(nodos)
hijos = [[] for _ in range(N)]
for i, p in enumerate(padre):
    if p >= 0:
        hijos[p].append(i)

# Grosor: modelo de tuberías (r^2.5 = suma de los hijos)
hojas = np.zeros(N)
for i in range(N - 1, -1, -1):
    hojas[i] = 1 + sum(hojas[c] for c in hijos[i]) if hijos[i] else 1
ancho = np.clip(1.0 + 1.6 * hojas ** 0.5, 1.4, 17)

# ---------- Cadenas (rama principal = hijo con más ramas) ----------
cadenas = []
def recorrer(inicio, previo):
    pts = [previo] if previo is not None else []
    i = inicio
    while True:
        pts.append(i)
        if not hijos[i]:
            break
        orden = sorted(hijos[i], key=lambda c: -hojas[c])
        for c in orden[1:]:
            recorrer(c, i)
        i = orden[0]
    cadenas.append(pts)
for r in np.nonzero(padre == -1)[0]:
    recorrer(r, None)

def suaviza(p, w, veces=2):
    for _ in range(veces):
        q = [p[0]]; qw = [w[0]]
        for a, b, wa, wb in zip(p[:-1], p[1:], w[:-1], w[1:]):
            q += [a * .75 + b * .25, a * .25 + b * .75]; qw += [wa * .75 + wb * .25, wa * .25 + wb * .75]
        q.append(p[-1]); qw.append(w[-1])
        p, w = np.array(q), np.array(qw)
    return p, w

def contorno(p, w, tol=0.7):
    """Polígono de una vena que se estrecha: borde izquierdo de ida y derecho de vuelta."""
    t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    nrm = np.stack([-t[:, 1], t[:, 0]], 1)
    izq = p + nrm * (w / 2)[:, None]; der = p - nrm * (w / 2)[:, None]
    return np.vstack([simplifica(izq, tol), simplifica(der, tol)[::-1]])

def simplifica(p, tol):
    if len(p) < 3:
        return p
    a, b = p[0], p[-1]
    ab = b - a; L = np.linalg.norm(ab) + 1e-9
    d = np.abs(ab[0] * (p[:, 1] - a[1]) - ab[1] * (p[:, 0] - a[0])) / L
    k = int(np.argmax(d))
    if d[k] > tol:
        return np.vstack([simplifica(p[:k + 1], tol)[:-1], simplifica(p[k:], tol)])
    return np.array([a, b])

def num(v):
    return f'{v:.0f}'

# Etiqueta "V. de Trolard": la vena lateral derecha de mayor calibre, anclada a mitad de su recorrido
raices_der = [r for r in np.nonzero(padre == -1)[0] if lado[r] > 0 and 380 < nodos[r][1] < 640]
mayor = max(raices_der, key=lambda r: hojas[r])
principal = next(c for c in cadenas if c[0] == mayor)
ancla = nodos[principal[int(len(principal) * 0.72)]]

poligonos, centros = [], []
# Seno sagital superior: más ancho hacia atrás
ys_s = np.linspace(78, 1040, 60)
p_s = np.stack([x_media(ys_s), ys_s], 1)
w_s = np.linspace(7, 24, 60)
for cadena in [list(range(len(p_s)))]:
    pol = contorno(p_s, w_s, 0.8)
    poligonos.append(pol)
    centros.append((p_s, 6))
for c in cadenas:
    if len(c) < 4:
        continue
    p, w = suaviza(nodos[c], ancho[c])
    largo = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()
    if largo < 34:
        continue
    w = w * np.linspace(1, 0.45, len(w))            # cada rama se afina hacia su extremo
    if c is principal:
        w = w * 1.7                                 # la vena de Trolard es la anastomótica de mayor calibre
    poligonos.append(contorno(p, w))
    if w.max() > 4.2 and largo > 60:
        centros.append((simplifica(p, 0.8), round(float(w.max()) * 0.32, 1)))

def d_poligono(pol):
    return 'M' + ' '.join(f'{num(x)} {num(y)}' for x, y in pol) + 'Z'

def d_linea(p):
    return 'M' + ' '.join(f'{num(x)} {num(y)}' for x, y in p)

svg = ['<!-- venas:inicio (generado con herramientas/generar_venas.py) -->',
       '<g id="xrVenas">' + ''.join(f'<path d="{d_poligono(p)}"/>' for p in poligonos) + '</g>',
       '<g id="xrCentros">' + ''.join(f'<path d="{d_linea(p)}" stroke-width="{w}"/>' for p, w in centros) + '</g>',
       '<!-- venas:fin -->']
fragmento = '\n'.join(svg)

html = (RAIZ / 'index.html').read_text(encoding='utf-8')
import re
html = re.sub(r'(xr__etiqueta--3[^"]*" style=")[^"]*"', lambda m: m.group(1) + f'--x:{ancla[0] / 11:.1f}%;--y:{ancla[1] / 11:.1f}%"', html)
a, b = html.index('<!-- venas:inicio'), html.index('<!-- venas:fin -->') + len('<!-- venas:fin -->')
(RAIZ / 'index.html').write_text(html[:a] + fragmento + html[b:], encoding='utf-8')
print(f'{N} nodos, {len(poligonos)} venas, {len(centros)} con flujo, {len(fragmento) / 1024:.1f} KB')
