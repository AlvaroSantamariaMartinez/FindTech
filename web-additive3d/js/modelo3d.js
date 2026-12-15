// Visor 3D interactivo del laboratorio: casos reales (cerebro de RM y tórax de TAC) con corte axial,
// segmentación y modo realidad mixta. Se crea la primera vez que se abre la pestaña "Modelo 3D"
// (web.js lanza el evento 'lab:3d') y cambia de caso con 'lab:caso' {id}.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { cargarCaso, montarCaso } from './anatomia.js?v=14';

let iniciado = false;

function iniciar() {
  if (iniciado) return;
  iniciado = true;

  const lienzo = $('lienzo3d'), visor = $('visor'), cargando = $('visorCargando');
  function $(id) { return document.getElementById(id); }

  const renderer = new THREE.WebGLRenderer({ canvas: lienzo, antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.localClippingEnabled = true;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.outputColorSpace = THREE.SRGBColorSpace;

  const escena = new THREE.Scene();
  const camara = new THREE.PerspectiveCamera(35, 1, 0.1, 60);
  camara.position.set(3.2, 1.6, 3.6);

  const sinMovimiento = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const controles = new OrbitControls(camara, lienzo);
  controles.enableDamping = true;
  controles.autoRotate = !sinMovimiento;
  controles.autoRotateSpeed = 1.2;
  controles.enablePan = false;
  controles.listenToKeyEvents(lienzo);   // flechas del teclado cuando el lienzo tiene el foco
  if (sinMovimiento) $('btnGiro').setAttribute('aria-pressed', 'false');

  escena.add(new THREE.HemisphereLight(0xfff4ee, 0x1b2a44, 1.1));
  const clave = new THREE.DirectionalLight(0xffffff, 2.2); clave.position.set(3, 5, 4); escena.add(clave);
  const contra = new THREE.DirectionalLight(0x7fb2ff, 1.4); contra.position.set(-4, 2, -4); escena.add(contra);

  const planoCorte = new THREE.Plane(new THREE.Vector3(0, -1, 0), 10);
  const rejilla = new THREE.PolarGridHelper(1.9, 12, 6, 64, 0x6f8cff, 0x34467a);
  rejilla.material.transparent = true; rejilla.material.opacity = 0.45;
  rejilla.visible = false;
  escena.add(rejilla);

  const estado = { seg: false, rm: false };
  let actual = null, casoPedido = null;

  // Venas de realidad mixta: trazos sobre la superficie de la pieza envolvente
  function crearVenas(geo, centro) {
    const pos = geo.attributes.position, muestra = [], v = new THREE.Vector3();
    for (let i = 0; i < pos.count; i += 7) muestra.push(v.fromBufferAttribute(pos, i).clone());
    const sobre = dir => {
      let mejor = null, max = -Infinity;
      for (const p of muestra) { const d = p.clone().sub(centro).normalize().dot(dir); if (d > max) { max = d; mejor = p; } }
      return mejor.clone().sub(centro).multiplyScalar(1.025).add(centro);
    };
    const mat = new THREE.LineDashedMaterial({ color: 0x8b6cff, dashSize: 0.05, gapSize: 0.035, transparent: true, opacity: 0.95 });
    const grupo = new THREE.Group();
    let semilla = 3;
    const azar = () => (semilla = (semilla * 16807) % 2147483647) / 2147483647;
    for (let r = 0; r < 14; r++) {
      let theta = (r % 2 ? 0 : Math.PI) + (azar() - 0.5) * 1.6, phi = 0.25 + azar() * 0.3;
      const pts = [];
      for (let s = 0; s < 16; s++) {
        pts.push(sobre(new THREE.Vector3(Math.sin(phi) * Math.cos(theta), Math.cos(phi), Math.sin(phi) * Math.sin(theta))));
        phi += 0.075; theta += (azar() - 0.5) * 0.18;
      }
      const linea = new THREE.Line(new THREE.BufferGeometry().setFromPoints(new THREE.CatmullRomCurve3(pts).getPoints(120)), mat);
      linea.computeLineDistances();
      grupo.add(linea);
    }
    grupo.userData.mat = mat;
    return grupo;
  }

  function aplicarEstado() {
    if (!actual) return;
    actual.piezas.forEach(p => {
      // Segmentación: la pieza envolvente (cerebro o pulmones) y el hueso se vuelven translúcidos para ver lo de dentro
      const fantasma = estado.seg && (p.envolvente || p.tipo === 'hueso' || p.tipo === 'cartilago');
      const base = p.material.userData.opacidad;
      const op = fantasma ? Math.min(base, p.tipo === 'pulmon' ? 0.08 : 0.2) : base;
      p.material.opacity = op;
      p.material.transparent = op < 1;
      p.material.depthWrite = op >= 1;
      p.material.needsUpdate = true;
    });
    if (actual.venas) actual.venas.visible = estado.rm;
    rejilla.visible = estado.rm;
    visor.classList.toggle('visor--rm', estado.rm);
  }

  async function elegirCaso(id) {
    casoPedido = id;
    cargando.hidden = false;
    const caso = await cargarCaso(id);
    if (casoPedido !== id) return;
    if (actual) escena.remove(actual.grupo);
    const montado = montarCaso(caso, [planoCorte]);
    const envolvente = montado.piezas.find(p => p.envolvente);
    const centro = caso.caja.getCenter(new THREE.Vector3());
    montado.venas = id === 'cerebro' ? crearVenas(envolvente.malla.geometry, centro) : null;
    if (montado.venas) montado.grupo.add(montado.venas);
    escena.add(montado.grupo);
    actual = { ...montado, caso };
    const tam = caso.caja.getSize(new THREE.Vector3());
    actual.y0 = caso.caja.min.y; actual.y1 = caso.caja.max.y;
    rejilla.position.y = caso.caja.min.y - 0.05;
    controles.target.copy(centro);
    const radio = tam.length() / 2;
    controles.minDistance = radio * 1.6; controles.maxDistance = radio * 5;
    camara.position.copy(centro).add(new THREE.Vector3(1, 0.5, 1.1).normalize().multiplyScalar(radio * 3.1));
    $('corte3d').dispatchEvent(new Event('input'));
    aplicarEstado();
    cargando.hidden = true;
  }

  // ---------- Controles de la página ----------
  const corte = $('corte3d'), corteValor = $('corteValor');
  corte.addEventListener('input', () => {
    const v = +corte.value;
    if (actual) planoCorte.constant = actual.y0 - 0.02 + (v / 100) * (actual.y1 - actual.y0 + 0.06);
    corteValor.textContent = v >= 100 ? 'sin cortar' : `capa ${100 - v}`;
  });
  function interruptor(id, alCambiar) {
    const b = $(id);
    b.addEventListener('click', () => {
      const on = b.getAttribute('aria-pressed') !== 'true';
      b.setAttribute('aria-pressed', on);
      alCambiar(on);
    });
  }
  interruptor('btnSeg', on => { estado.seg = on; aplicarEstado(); });
  interruptor('btnRM', on => { estado.rm = on; aplicarEstado(); });
  interruptor('btnGiro', on => { controles.autoRotate = on; });
  addEventListener('lab:caso', e => elegirCaso(e.detail.id));

  // ---------- Tamaño y bucle ----------
  function ajustar() {
    const w = visor.clientWidth, h = visor.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    camara.aspect = w / h; camara.updateProjectionMatrix();
  }
  new ResizeObserver(ajustar).observe(visor);
  ajustar();

  let enPantalla = true;
  new IntersectionObserver(e => { enPantalla = e[0].isIntersecting; }).observe(visor);

  const reloj = new THREE.Clock();
  renderer.setAnimationLoop(() => {
    if (!enPantalla || !visor.offsetParent) return;
    const t = reloj.getElapsedTime();
    if (actual) {
      if (!sinMovimiento) actual.lesion.scale.setScalar(1 + Math.sin(t * 2.2) * 0.04);
      if (actual.venas) actual.venas.userData.mat.dashOffset = -t * 0.08;
    }
    controles.update();
    renderer.render(escena, camara);
  });
  elegirCaso(window.__labCaso || 'cerebro');
}

addEventListener('lab:3d', iniciar);
if (window.__lab3dPedido) iniciar();
