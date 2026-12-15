"""
Genera los casos anatómicos reales que usan los visores 3D de la web (MRAnalyzer y laboratorio).

  python generar_anatomia.py cerebro <carpeta mni_icbm152_nlin_sym_09a>
  python generar_anatomia.py torax   <carpeta de un caso de TotalSegmentator, p. ej. s0582>

Fuentes (ver CREDITOS.txt):
  · Cerebro: plantilla MNI ICBM152 2009a, RM promedio de 152 adultos.
    Copyright (C) 1993-2004 Louis Collins, McConnell Brain Imaging Centre, MNI, McGill University.
  · Tórax: caso s0582 del "Small subset of TotalSegmentator Dataset" (Wasserthal et al., 2023),
    licencia CC BY 4.0, https://doi.org/10.5281/zenodo.10047263

Salida en ../modelos/<caso>/:
  *.bin         mallas (cabecera + posiciones Int16 + índices), una por material
  cortes-img.jpg 32 cortes axiales del estudio original en rejilla de 8 x 4
  cortes-seg.png los mismos cortes segmentados (relleno suave + contorno nítido)
  caso.json      escala, mallas, posiciones de los cortes y lesión, en coordenadas de la escena

Necesita: nibabel, numpy, scipy, scikit-image, pyfqmr, pillow
"""
import json, struct, sys
from pathlib import Path
import numpy as np
import nibabel as nib
from scipy import ndimage
from skimage import measure
import pyfqmr
from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent / 'modelos'
N, RES, COLS = 32, 160, 8
FILAS = N // COLS
rng = np.random.default_rng(7)


def decimar(v, f, objetivo):
    if len(f) <= objetivo:
        return v.astype(np.float32), f.astype(np.uint32)
    s = pyfqmr.Simplify()
    s.setMesh(v, f)
    s.simplify_mesh(target_count=objetivo, aggressiveness=5, preserve_border=True, verbose=False)
    v2, f2, _ = s.getMesh()
    return v2.astype(np.float32), f2.astype(np.uint32)


def superficie(vol, afin, umbral=0.5, suavizado=0.8, objetivo=20000, paso=1):
    """Marching cubes sobre un volumen (máscara o probabilidad) → malla en mm."""
    vol = ndimage.gaussian_filter(vol.astype(np.float32), suavizado) if suavizado else vol.astype(np.float32)
    v, f, _, _ = measure.marching_cubes(vol, umbral, step_size=paso)
    v = v @ afin[:3, :3].T + afin[:3, 3]
    return decimar(v, f, objetivo)


class Escena:
    """Pasa de mm (RAS) a la escena: x derecha, y arriba, z delante, centrado y escalado."""
    def __init__(self, minimo, maximo, ancho):
        self.centro = (np.asarray(minimo) + np.asarray(maximo)) / 2
        self.escala = ancho / (maximo[0] - minimo[0])

    def __call__(self, p):
        p = (np.asarray(p, dtype=np.float32) - self.centro) * self.escala
        return np.stack([p[..., 0], p[..., 2], p[..., 1]], -1)


def guardar_malla(carpeta, nombre, v, f, escena):
    ve = escena(v)
    lim = float(np.abs(ve).max() * 1.0001)
    q = np.round(ve / lim * 32767).astype(np.int16)
    ancho = 2 if len(v) < 65536 else 4
    indices = f.astype(np.uint16 if ancho == 2 else np.uint32)
    with open(carpeta / nombre, 'wb') as fh:
        fh.write(struct.pack('<IIIf', len(v), indices.size, ancho, lim))
        datos = q.tobytes()
        fh.write(datos + b'\0' * ((-len(datos)) % 4))
        fh.write(indices.tobytes())
    print(f'  {nombre}: {len(v)} vértices, {len(f)} triángulos, {(carpeta / nombre).stat().st_size // 1024} KB')


def atlas_cortes(carpeta, zs, centro_xy, lado_mm, muestrear, colores, fuerzas):
    """muestrear(X, Y, z) -> (gris 0-255, clase uint8) para una rejilla de puntos en mm."""
    xs = np.linspace(centro_xy[0] - lado_mm / 2, centro_xy[0] + lado_mm / 2, RES)
    ys = np.linspace(centro_xy[1] - lado_mm / 2, centro_xy[1] + lado_mm / 2, RES)[::-1]   # fila 0 = delante (la web carga la textura sin voltear)
    X, Y = np.meshgrid(xs, ys)
    atlas_g = np.zeros((RES * FILAS, RES * COLS), np.uint8)
    atlas_s = np.zeros((RES * FILAS, RES * COLS, 3), np.uint8)
    for k, z in enumerate(zs):
        g, clase = muestrear(X, Y, z)
        fila, col = divmod(k, COLS)
        atlas_g[fila * RES:(fila + 1) * RES, col * RES:(col + 1) * RES] = np.clip(g, 0, 255).astype(np.uint8)
        borde = np.zeros_like(clase, bool)
        for eje in (0, 1):
            for d in (1, -1):
                borde |= clase != np.roll(clase, d, eje)
        seg = np.zeros((RES, RES, 3), np.float32)
        for c, rgb in colores.items():
            sel = clase == c
            seg[sel] = np.array(rgb) * np.where(borde[sel], 1.0, fuerzas[c])[:, None]
        atlas_s[fila * RES:(fila + 1) * RES, col * RES:(col + 1) * RES] = seg.astype(np.uint8)
    p = np.percentile(atlas_g[atlas_g > 10], 99.5)                         # contraste homogéneo entre casos
    atlas_g = np.clip(atlas_g.astype(np.float32) * (235 / p), 0, 255).astype(np.uint8)
    Image.fromarray(atlas_g).save(carpeta / 'cortes-img.jpg', quality=86, optimize=True, progressive=True)
    Image.fromarray(atlas_s).save(carpeta / 'cortes-seg.png', optimize=True)


def muestreador(afin):
    inv = np.linalg.inv(afin)
    def m(vol, X, Y, z, orden=1):
        pts = np.stack([X, Y, np.full_like(X, z), np.ones_like(X)], -1) @ inv.T
        return ndimage.map_coordinates(vol, [pts[..., 0], pts[..., 1], pts[..., 2]], order=orden, mode='constant')
    return m


# =====================================================================
# CEREBRO (RM)
# =====================================================================
def cerebro(origen):
    carpeta = RAIZ / 'cerebro'; carpeta.mkdir(parents=True, exist_ok=True)
    cargar = lambda n: nib.load(origen / f'mni_icbm152_{n}.nii')
    im = cargar('t1_tal_nlin_sym_09a'); afin = im.affine
    t1 = im.get_fdata(dtype=np.float32)
    gm, wm, csf = (cargar(f'{n}_tal_nlin_sym_09a').get_fdata(dtype=np.float32) for n in ('gm', 'wm', 'csf'))
    mascara = cargar('t1_tal_nlin_sym_09a_mask').get_fdata(dtype=np.float32) > 0.5

    tumor_mm, tumor_r = np.array([34.0, -8.0, 22.0]), 15.0
    edema_mm, edema_r = tumor_mm + [3, 0, 1], np.array([25.0, 29.0, 22.0])

    print('cerebro')
    tejido = (gm + wm) * mascara
    etiq, _ = ndimage.label(ndimage.gaussian_filter(tejido, 0.7) > 0.5)
    mayor = np.argmax(np.bincount(etiq.ravel())[1:]) + 1
    tejido = np.where(etiq == mayor, tejido, 0)
    v, f = superficie(tejido, afin, 0.5, 0.7, 110000)
    escena = Escena(v.min(0), v.max(0), 2.4)
    guardar_malla(carpeta, 'cerebro.bin', v, f, escena)

    ijk = np.indices(csf.shape).reshape(3, -1).T
    mm = (ijk @ afin[:3, :3].T + afin[:3, 3]).reshape(*csf.shape, 3)
    caja = (np.abs(mm[..., 0]) < 32) & (mm[..., 1] > -48) & (mm[..., 1] < 38) & (mm[..., 2] > -8) & (mm[..., 2] < 38)
    vent = ndimage.gaussian_filter(csf * caja, 0.8)
    etiq, _ = ndimage.label(vent > 0.55)
    tam = np.bincount(etiq.ravel()); tam[0] = 0
    vent = np.where(np.isin(etiq, np.argsort(tam)[::-1][:2]), vent, 0)
    v2, f2 = superficie(vent, afin, 0.55, 0, 9000)
    guardar_malla(carpeta, 'ventriculos.bin', v2, f2, escena)

    m = muestreador(afin)
    def muestrear(X, Y, z):
        g = m(t1, X, Y, z); pg, pw, pc = m(gm, X, Y, z), m(wm, X, Y, z), m(csf, X, Y, z)
        dentro = m(mascara.astype(np.float32), X, Y, z, 0) > 0.5
        P = np.stack([X, Y, np.full_like(X, z)], -1)
        dt = np.linalg.norm(P - tumor_mm, axis=-1) + rng.normal(0, 0.8, X.shape)
        de = np.linalg.norm((P - edema_mm) / edema_r, axis=-1)
        clase = np.zeros(X.shape, np.uint8)
        clase[(g > 40) & ~dentro] = 6
        tej = np.argmax(np.stack([pg, pw, pc], -1), -1) + 1
        hay = dentro & ((pg + pw + pc) > 0.3)
        clase[hay] = tej[hay]
        clase[clase == 2] = 1                                 # gris y blanca: un mismo color "cerebro"
        edema = dentro & (de < 1) & (clase != 3); tumor = dentro & (dt < tumor_r)
        clase[edema] = 5; clase[tumor] = 4
        g = np.where(edema, g * 0.72, g)
        anillo = np.clip(1 - np.abs(dt - tumor_r * 0.82) / (tumor_r * 0.22), 0, 1)
        g = np.where(tumor, np.where(dt < tumor_r * 0.6, 55 + rng.normal(0, 10, X.shape), g * 0.6 + anillo * 140), g)
        return g + rng.normal(0, 3, X.shape), clase
    zs = np.linspace(v[:, 2].min() + 5, v[:, 2].max() - 3, N)
    lado = 200.0
    atlas_cortes(carpeta, zs, escena.centro[:2], lado, muestrear,
                 {1: (236, 170, 152), 3: (61, 139, 255), 4: (255, 59, 78), 5: (245, 165, 36), 6: (94, 225, 255)},
                 {1: 0.24, 3: 0.55, 4: 0.7, 5: 0.5, 6: 0.0})

    caso = {
        'id': 'cerebro', 'fuente': 'MNI ICBM152 2009a · McConnell Brain Imaging Centre (MNI, McGill University)',
        'mallas': [
            {'archivo': 'cerebro.bin', 'material': 'cerebro', 'envolvente': True},
            {'archivo': 'ventriculos.bin', 'material': 'ventriculo'}],
        'cortes': {'n': N, 'columnas': COLS, 'filas': FILAS, 'lado': lado * escena.escala,
                   'y': [float((z - escena.centro[2]) * escena.escala) for z in zs]},
        'lesion': {'tipo': 'tumor', 'centro': escena(tumor_mm).tolist(), 'radio': tumor_r * escena.escala,
                   'halo': {'centro': escena(edema_mm).tolist(), 'radios': (edema_r[[0, 2, 1]] * escena.escala).tolist()}},
    }
    (carpeta / 'caso.json').write_text(json.dumps(caso, indent=1, default=float))


# =====================================================================
# TÓRAX (TAC)
# =====================================================================
GRUPOS_TORAX = {
    'hueso': ['rib_left_%d' % i for i in range(1, 13)] + ['rib_right_%d' % i for i in range(1, 13)] +
             ['sternum', 'clavicula_left', 'clavicula_right', 'vertebrae_C7', 'vertebrae_L1'] + ['vertebrae_T%d' % i for i in range(1, 13)],
    'cartilago': ['costal_cartilages'],
    'pulmon': ['lung_upper_lobe_left', 'lung_lower_lobe_left', 'lung_upper_lobe_right', 'lung_middle_lobe_right', 'lung_lower_lobe_right'],
    'corazon': ['heart'],
    'vaso': ['aorta', 'pulmonary_vein'],
    'via': ['trachea'],
}
OBJETIVOS = {'hueso': 70000, 'cartilago': 9000, 'pulmon': 22000, 'corazon': 10000, 'vaso': 9000, 'via': 3000}


def torax(origen):
    carpeta = RAIZ / 'torax'; carpeta.mkdir(parents=True, exist_ok=True)
    im = nib.load(origen / 'ct.nii.gz'); afin = im.affine
    ct = im.get_fdata(dtype=np.float32)
    seg = lambda n: np.asarray(nib.load(origen / 'segmentations' / f'{n}.nii.gz').dataobj) > 0
    mascaras = {g: np.any([seg(n) for n in nombres], axis=0) for g, nombres in GRUPOS_TORAX.items()}

    # Nódulo pulmonar simulado en el lóbulo superior derecho
    lsd = seg('lung_upper_lobe_right')
    dist = ndimage.distance_transform_edt(lsd)
    ijk = np.array(np.unravel_index(np.argmax(dist), dist.shape), dtype=np.float32)
    nodulo_mm = ijk @ afin[:3, :3].T + afin[:3, 3]
    nodulo_r = 11.0

    print('tórax')
    hueso_mm = None
    mallas = {}
    for g, masc in mascaras.items():
        v, f = superficie(masc, afin, 0.5, 0.9 if g != 'hueso' else 0.6, OBJETIVOS[g])
        mallas[g] = (v, f)
    v_todo = np.concatenate([mallas['hueso'][0], mallas['pulmon'][0]])
    escena = Escena(v_todo.min(0), v_todo.max(0), 2.5)
    for g, (v, f) in mallas.items():
        guardar_malla(carpeta, f'{g}.bin', v, f, escena)

    m = muestreador(afin)
    clases = {'hueso': 1, 'cartilago': 2, 'pulmon': 3, 'corazon': 4, 'vaso': 5, 'via': 6}
    vols = {g: masc.astype(np.float32) for g, masc in mascaras.items()}
    def muestrear(X, Y, z):
        hu = m(ct, X, Y, z)
        P = np.stack([X, Y, np.full_like(X, z)], -1)
        dn = np.linalg.norm(P - nodulo_mm, axis=-1) + rng.normal(0, 1.2, X.shape)
        nodulo = dn < nodulo_r
        hu = np.where(nodulo, 30 + rng.normal(0, 25, X.shape), hu)
        # Ventana ósea suave: el hueso brilla, el tejido blando queda tenue, el pulmón negro
        g = np.clip((hu + 250) / 950, 0, 1) ** 1.7 * 255
        clase = np.zeros(X.shape, np.uint8)
        for nombre, c in clases.items():
            clase[m(vols[nombre], X, Y, z, 0) > 0.5] = c
        clase[nodulo] = 7
        return g, clase
    zs = np.linspace(mallas['hueso'][0][:, 2].min() + 25, mallas['hueso'][0][:, 2].max() - 4, N)
    centro_xy = escena.centro[:2]
    lado = 1.12 * float((v_todo.max(0) - v_todo.min(0))[:2].max())
    atlas_cortes(carpeta, zs, centro_xy, lado, muestrear,
                 {1: (233, 223, 204), 2: (223, 233, 243), 3: (94, 225, 255), 4: (255, 59, 78), 5: (139, 108, 255), 6: (61, 139, 255), 7: (245, 165, 36)},
                 {1: 0.6, 2: 0.4, 3: 0.12, 4: 0.5, 5: 0.6, 6: 0.5, 7: 0.85})

    caso = {
        'id': 'torax', 'fuente': 'TotalSegmentator dataset (Wasserthal et al., 2023), caso s0582, CC BY 4.0',
        'mallas': [
            {'archivo': 'hueso.bin', 'material': 'hueso'},
            {'archivo': 'cartilago.bin', 'material': 'cartilago'},
            {'archivo': 'pulmon.bin', 'material': 'pulmon', 'envolvente': True},
            {'archivo': 'corazon.bin', 'material': 'corazon'},
            {'archivo': 'vaso.bin', 'material': 'vaso'},
            {'archivo': 'via.bin', 'material': 'via'}],
        'cortes': {'n': N, 'columnas': COLS, 'filas': FILAS, 'lado': lado * escena.escala,
                   'y': [float((z - escena.centro[2]) * escena.escala) for z in zs]},
        'lesion': {'tipo': 'nodulo', 'centro': escena(nodulo_mm).tolist(), 'radio': nodulo_r * escena.escala},
    }
    (carpeta / 'caso.json').write_text(json.dumps(caso, indent=1, default=float))


if __name__ == '__main__':
    {'cerebro': cerebro, 'torax': torax}[sys.argv[1]](Path(sys.argv[2]))
