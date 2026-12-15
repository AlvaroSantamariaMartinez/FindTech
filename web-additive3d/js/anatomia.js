// Casos anatómicos reales compartidos por el visor del laboratorio y el render de MRAnalyzer.
// Las mallas y los cortes se generan con herramientas/generar_anatomia.py a partir de:
//  · Cerebro: plantilla MNI ICBM152 2009a (McConnell Brain Imaging Centre, MNI, McGill University)
//  · Tórax: TAC real del dataset TotalSegmentator (Wasserthal et al., 2023, CC BY 4.0)
import * as THREE from 'three';

const BASE = new URL('../modelos/', import.meta.url);

export const CASOS = {
  cerebro: { nombre: 'Cerebro', modalidad: 'RM', serie: 'RM T1 axial', lesion: 'Tumor', estructuras: 5 },
  torax:   { nombre: 'Tórax', modalidad: 'TAC', serie: 'TAC tórax axial', lesion: 'Nódulo pulmonar', estructuras: 7 }
};

// ---------- Carga (una sola vez por caso) ----------
async function cargarMalla(url) {
  const buf = await (await fetch(url)).arrayBuffer();
  const dv = new DataView(buf);
  const n = dv.getUint32(0, true), ni = dv.getUint32(4, true), ancho = dv.getUint32(8, true), lim = dv.getFloat32(12, true);
  const q = new Int16Array(buf, 16, n * 3);
  const pos = new Float32Array(n * 3);
  const k = lim / 32767;
  for (let i = 0; i < pos.length; i++) pos[i] = q[i] * k;
  const inicio = 16 + n * 6 + ((4 - (n * 6) % 4) % 4);
  const indices = ancho === 2 ? new Uint16Array(buf, inicio, ni) : new Uint32Array(buf, inicio, ni);
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geo.setIndex(new THREE.BufferAttribute(indices, 1));
  geo.computeVertexNormals();
  geo.computeBoundingBox();
  return geo;
}

const cache = {};
export function cargarCaso(id) {
  return cache[id] ??= (async () => {
    const caso = await (await fetch(new URL(`${id}/caso.json`, BASE))).json();
    const geos = await Promise.all(caso.mallas.map(m => cargarMalla(new URL(`${id}/${m.archivo}`, BASE))));
    caso.mallas.forEach((m, i) => { m.geo = geos[i]; });
    caso.caja = new THREE.Box3();
    geos.forEach(g => caso.caja.union(g.boundingBox));
    caso.info = CASOS[id];
    return caso;
  })();
}

const cacheCortes = {};
export function cargarCortes(id) {
  return cacheCortes[id] ??= Promise.all(['cortes-img.jpg', 'cortes-seg.png'].map(f => new Promise((ok, mal) => {
    new THREE.TextureLoader().load(new URL(`${id}/${f}`, BASE).href, t => {
      t.flipY = false; t.colorSpace = THREE.NoColorSpace; t.minFilter = THREE.LinearFilter; t.generateMipmaps = false;
      ok(t);
    }, undefined, mal);
  })));
}

// ---------- Materiales de cada tejido ----------
export function crearMaterial(tipo, planos = []) {
  const comun = { clippingPlanes: planos, side: THREE.DoubleSide };
  let m;
  switch (tipo) {
    case 'cerebro':
      m = new THREE.MeshPhysicalMaterial({ color: 0xe8a596, roughness: 0.55, clearcoat: 0.25, clearcoatRoughness: 0.5, sheen: 0.4, sheenColor: new THREE.Color(0xffd2c4), ...comun }); break;
    case 'hueso':
      m = new THREE.MeshPhysicalMaterial({ color: 0xf1e7d6, roughness: 0.5, clearcoat: 0.3, clearcoatRoughness: 0.4, ...comun }); break;
    case 'cartilago':
      m = new THREE.MeshPhysicalMaterial({ color: 0xcfe2ef, roughness: 0.3, clearcoat: 0.6, ...comun }); break;
    case 'pulmon':
      m = new THREE.MeshPhysicalMaterial({ color: 0x9fd8ff, roughness: 0.25, transparent: true, opacity: 0.26, depthWrite: false, ...comun });
      m.userData.opacidad = 0.26; break;
    case 'corazon':
      m = new THREE.MeshStandardMaterial({ color: 0xc8323f, emissive: 0x3a0610, roughness: 0.45, ...comun }); break;
    case 'vaso':
      m = new THREE.MeshStandardMaterial({ color: 0x8b6cff, emissive: 0x1d1050, roughness: 0.4, ...comun }); break;
    case 'via':
      m = new THREE.MeshStandardMaterial({ color: 0x5ee1ff, emissive: 0x0b3a4a, roughness: 0.35, ...comun }); break;
    case 'ventriculo':
      m = new THREE.MeshStandardMaterial({ color: 0x3b82f6, emissive: 0x0b2a66, roughness: 0.35, ...comun }); break;
    case 'lesion':
      m = new THREE.MeshStandardMaterial({ color: 0xd62839, emissive: 0x5a0710, roughness: 0.4, ...comun }); break;
    case 'halo':
      m = new THREE.MeshStandardMaterial({ color: 0xf5a524, transparent: true, opacity: 0.28, depthWrite: false, roughness: 0.8, ...comun });
      m.userData.opacidad = 0.28; break;
  }
  m.userData.opacidad ??= 1;
  return m;
}

// Color del "interior" cuando la pieza se corta (para que parezca maciza al imprimir o seccionar)
export const COLOR_INTERIOR = { cerebro: 0xb9705f, hueso: 0xd8c7a8, cartilago: 0xa9c4d6, corazon: 0x8e1f2b, vaso: 0x5a45b8, via: 0x2f9bb8, ventriculo: 0x2456a8 };

// ---------- Lesión (forma irregular) ----------
function hash(x, y, z) { const s = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453; return s - Math.floor(s); }
function suave(t) { return t * t * t * (t * (t * 6 - 15) + 10); }
function ruido(x, y, z) {
  const xi = Math.floor(x), yi = Math.floor(y), zi = Math.floor(z);
  const xf = suave(x - xi), yf = suave(y - yi), zf = suave(z - zi);
  const l = (a, b, t) => a + (b - a) * t, v = (i, j, k) => hash(xi + i, yi + j, zi + k);
  return l(l(l(v(0,0,0), v(1,0,0), xf), l(v(0,1,0), v(1,1,0), xf), yf), l(l(v(0,0,1), v(1,0,1), xf), l(v(0,1,1), v(1,1,1), xf), yf), zf) * 2 - 1;
}
export function geometriaLesion(radio, rugosidad = 0.22) {
  const geo = new THREE.IcosahedronGeometry(radio, 5);
  const pos = geo.attributes.position, v = new THREE.Vector3();
  for (let i = 0; i < pos.count; i++) {
    v.fromBufferAttribute(pos, i);
    const k = 1 + ruido(v.x / radio * 1.8, v.y / radio * 1.8, v.z / radio * 1.8) * rugosidad;
    v.multiplyScalar(k); pos.setXYZ(i, v.x, v.y, v.z);
  }
  geo.computeVertexNormals();
  return geo;
}

// Monta todas las piezas de un caso en un grupo. Devuelve { grupo, piezas: [{malla, interior, material, tipo, envolvente}], lesion, halo }
export function montarCaso(caso, planos = [], { interior = false, planosLesion = planos } = {}) {
  const grupo = new THREE.Group();
  const piezas = caso.mallas.map(m => {
    const material = crearMaterial(m.material, planos);
    const malla = new THREE.Mesh(m.geo, material);
    malla.renderOrder = m.envolvente ? 2 : 1;
    grupo.add(malla);
    let mInterior = null;
    if (interior && COLOR_INTERIOR[m.material]) {
      mInterior = new THREE.MeshBasicMaterial({ color: COLOR_INTERIOR[m.material], side: THREE.BackSide, clippingPlanes: planos, transparent: true });
      grupo.add(new THREE.Mesh(m.geo, mInterior));
    }
    return { malla, material, interior: mInterior, tipo: m.material, envolvente: !!m.envolvente };
  });
  const L = caso.lesion;
  const lesion = new THREE.Mesh(geometriaLesion(L.radio), crearMaterial('lesion', planosLesion));
  lesion.position.fromArray(L.centro);
  grupo.add(lesion);
  let halo = null;
  if (L.halo) {
    halo = new THREE.Mesh(new THREE.SphereGeometry(1, 40, 28), crearMaterial('halo', planosLesion));
    halo.position.fromArray(L.halo.centro); halo.scale.fromArray(L.halo.radios);
    grupo.add(halo);
  }
  return { grupo, piezas, lesion, halo };
}
