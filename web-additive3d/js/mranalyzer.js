// MRAnalyzer · render en tiempo real del pipeline: DICOM → segmentación → malla y materiales → impresión → ensayo.
// Usa casos anatómicos reales (cerebro de RM y tórax de TAC, ver js/anatomia.js).
// Un único visor que se "muda" entre la página Tecnología y la pestaña Pipeline del laboratorio.
// web.js le habla con eventos: 'mra:montar' {contenedor}, 'mra:ir' {etapa}, 'mra:play' {on}, 'mra:tiempo' {t}, 'mra:caso' {id}.
// Él responde con 'mra:etapa' {etapa, t, reproduciendo, caso}.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { cargarCaso, cargarCortes, montarCaso } from './anatomia.js?v=15';

const CAPAS = 280;            // capas de impresión que se muestran en el contador
const DURACION = 6.5;         // segundos por etapa en reproducción automática
const CODIGOS = ['DICOM · SERIE AXIAL', 'SEG · ESTRUCTURAS', 'MALLA · MULTIMATERIAL', 'IMPRESIÓN · CAPA A CAPA', 'SIMULACIÓN QUIRÚRGICA'];

const sinMovimiento = matchMedia('(prefers-reduced-motion: reduce)').matches;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const suaviza = x => { x = clamp(x); return x * x * (3 - 2 * x); };
const fase = (t, a, b) => suaviza((t - a) / (b - a));

// Cortes: cada uno lee su celda del atlas de 8 x 4
const vertCorte = /* glsl */`
  varying vec2 vUv;
  void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
const fragCorte = /* glsl */`
  uniform sampler2D mapImg, mapSeg;
  uniform vec2 celda, rejilla;
  uniform float barrido, mezcla, opacidad, linea, gamma;
  varying vec2 vUv;
  void main() {
    vec2 uv = (celda + vec2(vUv.x, 1.0 - vUv.y)) / rejilla;
    vec3 g = pow(texture2D(mapImg, uv).rgb, vec3(gamma));
    vec3 s = texture2D(mapSeg, uv).rgb;
    float m = (1.0 - smoothstep(barrido - 0.01, barrido + 0.01, vUv.x)) * mezcla;
    vec3 col = mix(g * vec3(0.9, 0.97, 1.0), s, m);
    float brillo = exp(-abs(vUv.x - barrido) * 140.0) * linea * step(0.04, g.r + s.r + s.g + s.b);
    col += vec3(0.37, 0.88, 1.0) * brillo * 1.4;
    float a = max(max(col.r, max(col.g, col.b)), brillo) * opacidad;
    gl_FragColor = vec4(col * opacidad, a);
  }`;

class Visor {
  constructor() {
    this.t = sinMovimiento ? 0.97 : 0;
    this.reproduciendo = !sinMovimiento;
    this.limite = null;
    this.etapa = -1;
    this.listo = false;
    this.casoId = null;

    this.raiz = document.createElement('div');
    this.raiz.className = 'mra__escena hud';
    this.raiz.innerHTML = `
      <canvas class="mra__lienzo" aria-label="Render 3D del pipeline MRAnalyzer" tabindex="0"></canvas>
      <div class="mra__hud" aria-hidden="true">
        <p class="mra__marca"><b>MRAnalyzer</b><span class="mra__codigo"></span></p>
        <div class="mra__pie">
          <p class="mra__aviso"></p>
          <dl class="mra__datos"></dl>
        </div>
      </div>
      <p class="mra__cargando">Cargando el estudio…</p>
      <span class="hud__esquina hud__esquina--1"></span><span class="hud__esquina hud__esquina--2"></span>
      <span class="hud__esquina hud__esquina--3"></span><span class="hud__esquina hud__esquina--4"></span>`;
    this.lienzo = this.raiz.querySelector('canvas');
    this.codigo = this.raiz.querySelector('.mra__codigo');
    this.datos = this.raiz.querySelector('.mra__datos');
    this.aviso = this.raiz.querySelector('.mra__aviso');
    this.cargando = this.raiz.querySelector('.mra__cargando');

    const r = this.renderer = new THREE.WebGLRenderer({ canvas: this.lienzo, antialias: true, alpha: true });
    r.setPixelRatio(Math.min(devicePixelRatio, 2));
    r.localClippingEnabled = true;
    r.toneMapping = THREE.ACESFilmicToneMapping;
    r.outputColorSpace = THREE.SRGBColorSpace;

    this.escena = new THREE.Scene();
    this.camara = new THREE.PerspectiveCamera(32, 1, 0.1, 80);
    this.camara.position.set(4.4, 2.6, 4.2);
    const c = this.controles = new OrbitControls(this.camara, this.lienzo);
    c.enableDamping = true; c.enablePan = false; c.enableZoom = false;
    c.autoRotate = !sinMovimiento; c.autoRotateSpeed = 0.8;
    c.listenToKeyEvents(this.lienzo);
    this.arrastrando = false;
    c.addEventListener('start', () => { this.arrastrando = true; });
    c.addEventListener('end', () => { this.arrastrando = false; });
    this._esf = new THREE.Spherical(); this._off = new THREE.Vector3();

    this.escena.add(new THREE.HemisphereLight(0xfff4ee, 0x1b2a44, 1.1));
    const clave = new THREE.DirectionalLight(0xffffff, 2.1); clave.position.set(3, 5, 4); this.escena.add(clave);
    const contra = new THREE.DirectionalLight(0x7fb2ff, 1.5); contra.position.set(-4, 2, -4); this.escena.add(contra);

    this.planoAltura = new THREE.Plane(new THREE.Vector3(0, -1, 0), 5);
    this.planoBisturi = new THREE.Plane(new THREE.Vector3(-1, 0, 0), 5);
    this.construirImpresora();

    new ResizeObserver(() => this.ajustar()).observe(this.raiz);
    this.enPantalla = true;
    new IntersectionObserver(e => { this.enPantalla = e[0].isIntersecting; }).observe(this.raiz);
    this.reloj = new THREE.Clock();
    r.setAnimationLoop(() => this.fotograma());
  }

  construirImpresora() {
    this.impresora = new THREE.Group(); this.escena.add(this.impresora);
    this.cama = new THREE.GridHelper(3.4, 34, 0x5ee1ff, 0x22406a);
    this.cama.material.transparent = true;
    this.impresora.add(this.cama);
    const geoCapa = new THREE.PlaneGeometry(1, 1); geoCapa.rotateX(-Math.PI / 2);
    this.capa = new THREE.Mesh(geoCapa, new THREE.MeshBasicMaterial({ color: 0x5ee1ff, transparent: true, opacity: 0.1, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
    this.capa.add(new THREE.LineSegments(new THREE.EdgesGeometry(geoCapa), new THREE.LineBasicMaterial({ color: 0x5ee1ff, transparent: true, opacity: 0.6 })));
    this.impresora.add(this.capa);
    this.boquilla = new THREE.Group();
    const metal = new THREE.MeshStandardMaterial({ color: 0xc9d3e0, metalness: 0.85, roughness: 0.3 });
    const cuerpo = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.32, 24), metal); cuerpo.position.y = 0.3;
    const punta = new THREE.Mesh(new THREE.ConeGeometry(0.07, 0.14, 24), metal); punta.rotation.x = Math.PI; punta.position.y = 0.07;
    const chispa = new THREE.Mesh(new THREE.SphereGeometry(0.025, 12, 8), new THREE.MeshBasicMaterial({ color: 0xff8a8a }));
    this.luzBoquilla = new THREE.PointLight(0xff5a6a, 1.5, 1.2);
    this.boquilla.add(cuerpo, punta, chispa, this.luzBoquilla);
    this.impresora.add(this.boquilla);
  }

  // ---------- Cambio de caso ----------
  async elegirCaso(id) {
    if (id === this.casoId) return;
    this.casoId = id;
    this.listo = false;
    this.cargando.hidden = false;
    let caso, img, seg;
    try { [caso, [img, seg]] = await Promise.all([cargarCaso(id), cargarCortes(id)]); }
    catch (err) { this.cargando.textContent = 'No se ha podido cargar el estudio.'; throw err; }
    if (this.casoId !== id) return;                       // otro clic mientras cargaba
    if (this.actual) this.escena.remove(this.actual.grupo, this.actual.cortes, this.actual.escaner);

    const montado = montarCaso(caso, [this.planoAltura, this.planoBisturi], { interior: true, planosLesion: [this.planoAltura] });
    montado.piezas.forEach(p => {
      p.alambre = new THREE.Mesh(p.malla.geometry, new THREE.MeshBasicMaterial({ color: 0x5ee1ff, wireframe: true, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, clippingPlanes: [this.planoAltura] }));
      montado.grupo.add(p.alambre);
    });

    // Cortes del estudio original
    const K = caso.cortes;
    const geoCorte = new THREE.PlaneGeometry(K.lado, K.lado); geoCorte.rotateX(-Math.PI / 2);
    const cortes = new THREE.Group();
    const mats = K.y.map((y, i) => {
      const mat = new THREE.ShaderMaterial({
        uniforms: { mapImg: { value: img }, mapSeg: { value: seg }, celda: { value: new THREE.Vector2(i % K.columnas, Math.floor(i / K.columnas)) },
          rejilla: { value: new THREE.Vector2(K.columnas, K.filas) }, barrido: { value: 0 }, mezcla: { value: 0 }, opacidad: { value: 0 }, linea: { value: 0 }, gamma: { value: id === 'cerebro' ? 1.7 : 0.7 } },
        vertexShader: vertCorte, fragmentShader: fragCorte,
        transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending
      });
      const m = new THREE.Mesh(geoCorte, mat); m.userData.y = y; cortes.add(m);
      return mat;
    });
    const escaner = new THREE.Mesh(geoCorte, new THREE.MeshBasicMaterial({ color: 0x5ee1ff, transparent: true, opacity: 0.16, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
    const borde = new THREE.LineSegments(new THREE.EdgesGeometry(geoCorte), new THREE.LineBasicMaterial({ color: 0x5ee1ff, transparent: true }));
    escaner.add(borde);
    this.escena.add(montado.grupo, cortes, escaner);

    const caja = caso.caja, tam = caja.getSize(new THREE.Vector3());
    this.actual = { caso, ganancia: id === 'torax' ? 1.9 : 1, ...montado, cortes, mats, escaner, borde,
      y0: caja.min.y, y1: caja.max.y, cy: (caja.min.y + caja.max.y) / 2,
      xMax: caja.max.x + 0.05, radio: tam.length() / 2,
      triangulos: caso.mallas.reduce((n, m) => n + m.geo.index.count / 3, 0) };
    this.cama.position.y = caja.min.y - 0.02;
    this.capa.scale.set(tam.x * 1.15, 1, tam.z * 1.15);
    this.controles.target.set(0, this.actual.cy, 0);
    this.aviso.textContent = `Caso real · ${caso.info.serie}`;
    this.ajustar();
    this.listo = true;
    this.cargando.hidden = true;
    this.reloj.getDelta();
    this.avisar(true);
  }

  montar(contenedor) {
    if (this.raiz.parentNode !== contenedor) contenedor.appendChild(this.raiz);
    if (!this.casoId) this.elegirCaso(window.__mraCaso || 'cerebro');
    this.ajustar();
    this.avisar(true);
  }

  ajustar() {
    const w = this.raiz.clientWidth, h = this.raiz.clientHeight;
    if (!w || !h) return;
    this.renderer.setSize(w, h, false);
    this.camara.aspect = w / h;
    const radio = this.actual ? this.actual.radio : 1.8;
    this._off.copy(this.camara.position).sub(this.controles.target).setLength(radio * (w / h < 1 ? 4.6 : 3.7));
    this.camara.position.copy(this.controles.target).add(this._off);
    this.camara.updateProjectionMatrix();
  }

  irA(etapa) {
    this.t = sinMovimiento ? etapa + 0.97 : etapa;
    if (!this.reproduciendo) this.limite = sinMovimiento ? null : etapa + 0.97;
    this.avisar(true);
  }
  reproducir(on) { this.reproduciendo = on; this.limite = null; this.avisar(true); }
  fijarTiempo(t) { this.t = clamp(t, 0, 4.999); this.reproduciendo = false; this.limite = null; this.avisar(true); }

  avisar(forzar) {
    const e = Math.floor(this.t);
    if (e === this.etapa && !forzar) return;
    this.etapa = e;
    dispatchEvent(new CustomEvent('mra:etapa', { detail: { etapa: e, t: this.t, reproduciendo: this.reproduciendo, caso: this.casoId } }));
  }

  fotograma() {
    if (!this.enPantalla || !this.raiz.isConnected || !this.raiz.offsetParent) return;
    const dt = Math.min(this.reloj.getDelta(), 0.1);
    if (this.listo) {
      if (this.reproduciendo) this.t = (this.t + dt / DURACION) % 5;
      else if (this.limite !== null) {
        this.t = Math.min(this.limite, this.t + dt / DURACION * 1.6);
        if (this.t >= this.limite) this.limite = null;
      }
      this.aplicar(this.t, this.reloj.elapsedTime);
      window.__mraT = this.t;
      this.avisar(false);
    }
    // La cámara busca sola el mejor ángulo de cada etapa: desde arriba para ver los cortes, más baja para el modelo
    if (!this.arrastrando) {
      const c = this.controles;
      this._off.copy(this.camara.position).sub(c.target);
      this._esf.setFromVector3(this._off);
      const objetivo = this.t < 1.95 ? 0.72 : 1.12;
      this._esf.phi += (objetivo - this._esf.phi) * (sinMovimiento ? 1 : Math.min(1, dt * 1.5));
      this.camara.position.setFromSpherical(this._esf).add(c.target);
    }
    this.controles.update();
    this.renderer.render(this.escena, this.camara);
  }

  // Todo el estado de la escena es una función del tiempo t ∈ [0, 5): se puede saltar a cualquier punto.
  aplicar(t, reloj) {
    const A = this.actual, { y0, y1 } = A;
    const alto = y1 - y0;

    // --- 1. Cortes del estudio ---
    const visibleCortes = t < 2.4 ? 1 - fase(t, 2.0, 2.4) : 0;
    const entrada = t < 1 ? fase(t, 0, 0.05) : 1;
    const yEscaner = y0 - 0.05 + fase(t, 0.04, 0.82) * (alto + 0.1);
    const extra = A.ganancia > 1 ? 0.1 : 0.45;   // el tórax es alto: se separa menos para no salirse del encuadre
    const separacion = (A.ganancia > 1 ? 1.04 : 1.12) + fase(t, 1.0, 1.2) * extra - fase(t, 2.0, 2.35) * (extra + (A.ganancia > 1 ? 0.04 : 0.12));
    const barrido = fase(t, 1.15, 1.85);
    const lineaSeg = t >= 1.1 && t < 1.95 ? 1 : 0;
    let adquiridos = 0;
    A.cortes.children.forEach((m, i) => {
      const yReal = m.userData.y;
      m.position.y = A.cy + (yReal - A.cy) * separacion;
      const u = A.mats[i].uniforms;
      const adq = t >= 1 ? 1 : clamp((yEscaner - yReal) * 14);
      if (adq > 0.5) adquiridos++;
      u.opacidad.value = adq * visibleCortes * entrada * (t >= 1 ? 0.36 * (A.ganancia > 1 ? 1.15 : 1) : 0.22 * A.ganancia);
      u.barrido.value = barrido; u.mezcla.value = t >= 1 ? 1 : 0; u.linea.value = lineaSeg;
      m.visible = u.opacidad.value > 0.002;
    });
    const escanerOn = t < 0.88 ? fase(t, 0.02, 0.08) * (1 - fase(t, 0.82, 0.88)) : 0;
    A.escaner.visible = escanerOn > 0.01;
    A.escaner.position.y = A.cy + (yEscaner - A.cy) * separacion;
    A.escaner.material.opacity = 0.14 * escanerOn;
    A.borde.material.opacity = 0.9 * escanerOn;

    // --- 2. Malla y materiales ---
    const alambre = fase(t, 2.05, 2.2) * (1 - fase(t, 2.55, 2.85));
    let solido = fase(t, 2.5, 2.8);
    let transparencia = 1 - 0.65 * fase(t, 2.5, 2.7) + 0.65 * fase(t, 2.9, 3.0);
    let alturaCorte = y0 - 0.1 + (t < 3 ? fase(t, 2.05, 2.55) : 1) * (alto + 0.25);
    let interior = 0;

    // --- 3. Fabricación ---
    let impresion = 0;
    if (t >= 3 && t < 4) {
      impresion = fase(t, 3.05, 3.9);
      alturaCorte = y0 - 0.02 + impresion * (alto + 0.12);
      solido = 1; transparencia = 1; interior = 1;
    }
    const impresoraOn = t >= 3 && t < 4 ? fase(t, 3.0, 3.06) * (1 - fase(t, 3.92, 4.0)) : 0;
    this.impresora.visible = impresoraOn > 0.01;
    this.cama.material.opacity = 0.5 * impresoraOn;
    this.capa.visible = t > 3.05 && t < 3.9;
    this.capa.position.y = alturaCorte;
    this.boquilla.visible = this.capa.visible;
    const zig = (impresion * CAPAS) % 1;
    this.boquilla.position.set(Math.sin(zig * Math.PI * 2) * this.capa.scale.x * 0.4, alturaCorte, Math.cos(reloj * 5) * this.capa.scale.z * 0.25);
    this.luzBoquilla.intensity = 1.2 + Math.sin(reloj * 30) * 0.3;

    // --- 4. Ensayo: un corte lateral llega hasta la lesión ---
    let bisturi = 5;
    if (t >= 4) {
      solido = 1 - fase(t, 4.88, 4.99); transparencia = 1; interior = solido;
      alturaCorte = 5;
      const objetivo = A.lesion.position.x - A.caso.lesion.radio * 0.2;
      bisturi = A.xMax - fase(t, 4.15, 4.55) * (A.xMax - objetivo) + fase(t, 4.72, 4.88) * (A.xMax - objetivo);
    }
    this.planoAltura.constant = alturaCorte;
    this.planoBisturi.constant = bisturi;

    A.piezas.forEach(p => {
      const op = p.material.userData.opacidad * solido * (p.envolvente ? transparencia : 1);
      p.material.opacity = op;
      const transp = op < 0.995;
      if (p.material.transparent !== transp) { p.material.transparent = transp; p.material.depthWrite = !transp; p.material.needsUpdate = true; }
      p.malla.visible = op > 0.01;
      if (p.interior) { p.interior.opacity = interior; p.interior.visible = interior > 0.01; }
      p.alambre.material.opacity = alambre * (p.envolvente ? 0.16 : 0.1);
      p.alambre.visible = alambre > 0.01;
    });
    const lm = A.lesion.material;
    lm.opacity = solido;
    const tr = solido < 0.995;
    if (lm.transparent !== tr) { lm.transparent = tr; lm.needsUpdate = true; }
    A.lesion.visible = solido > 0.01;
    A.lesion.scale.setScalar(sinMovimiento ? 1 : 1 + Math.sin(reloj * 2.2) * 0.03);
    if (A.halo) { A.halo.material.opacity = 0.28 * solido; A.halo.visible = solido > 0.01; }

    // --- HUD ---
    const info = A.caso.info;
    const e = Math.floor(t), f = t - e;
    const filas = [
      () => [['Serie', info.serie], ['Cortes', `${String(adquiridos).padStart(2, '0')} / ${A.cortes.children.length}`], ['Origen', 'DICOM']],
      () => [['Segmentado', `${Math.round(barrido * 100)} %`], ['Estructuras', String(info.estructuras)], [info.lesion, barrido > 0.62 ? 'detectado' : '—']],
      () => [['Malla', `${Math.round(A.triangulos / 1000)} k triáng.`], ['Materiales', solido > 0.5 ? `${A.piezas.length + 1} asignados` : '—'], ['Estado', alambre > 0.3 ? 'reconstruyendo' : 'listo']],
      () => [['Capa', `${String(Math.round(impresion * CAPAS)).padStart(3, '0')} / ${CAPAS}`], ['Proceso', 'multimaterial'], ['Avance', `${Math.round(impresion * 100)} %`]],
      () => [['Modelo', 'paciente 1:1'], ['Corte', f > 0.15 ? 'abordaje lateral' : 'preparado'], ['Repetible', 'sí']]
    ][e]();
    const html = filas.map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join('');
    if (html !== this._hud) { this.datos.innerHTML = html; this._hud = html; }
    const cod = `${String(e + 1).padStart(2, '0')}/05 · ${CODIGOS[e]}`;
    if (cod !== this.codigo.textContent) this.codigo.textContent = cod;
  }
}

// ---------- Arranque bajo demanda ----------
let visor = null;
function obtener() {
  if (!visor) {
    try { visor = new Visor(); }
    catch (err) { document.querySelectorAll('.mra__sinwebgl').forEach(el => el.hidden = false); throw err; }
  }
  return visor;
}
addEventListener('mra:montar', e => obtener().montar(e.detail.contenedor));
addEventListener('mra:ir', e => visor && visor.irA(e.detail.etapa));
addEventListener('mra:play', e => visor && visor.reproducir(e.detail.on));
addEventListener('mra:tiempo', e => visor && visor.fijarTiempo(e.detail.t));
addEventListener('mra:caso', e => obtener().elegirCaso(e.detail.id));
if (window.__mraPedido) obtener().montar(window.__mraPedido);
window.__mraListo = true;
