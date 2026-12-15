// Comportamiento general de la web: páginas, menú, animaciones, comparador, laboratorio,
// pipeline MRAnalyzer y formulario de contacto. Script clásico: funciona también abriendo
// index.html con doble clic (lo único que necesita un servidor son los visores 3D).

const sinMovimiento = matchMedia('(prefers-reduced-motion: reduce)').matches;
const $ = id => document.getElementById(id);

// =========================================================
// 1. MENÚ MÓVIL Y CABECERA
// =========================================================
const btnMenu = $('menuAbrir');
const menu = $('menu');
function cerrarMenu() { menu.classList.remove('menu--abierto'); btnMenu.setAttribute('aria-expanded', false); btnMenu.setAttribute('aria-label', 'Abrir menú'); }
btnMenu.addEventListener('click', () => {
  const abierto = menu.classList.toggle('menu--abierto');
  btnMenu.setAttribute('aria-expanded', abierto);
  btnMenu.setAttribute('aria-label', abierto ? 'Cerrar menú' : 'Abrir menú');
});
menu.querySelectorAll('a').forEach(a => a.addEventListener('click', cerrarMenu));
addEventListener('keydown', e => { if (e.key === 'Escape' && menu.classList.contains('menu--abierto')) { cerrarMenu(); btnMenu.focus(); } });

const cabecera = $('cabecera');
addEventListener('scroll', () => cabecera.classList.toggle('cabecera--bajada', scrollY > 10), { passive: true });

// =========================================================
// 2. PÁGINAS: cada opción del menú abre su página, sin bajar por la web
// =========================================================
const paginas = [...document.querySelectorAll('.pagina')];
const metaDescripcion = document.querySelector('meta[name="description"]');
const descripcionInicio = metaDescripcion.content;
const progreso = $('progreso');
let paginaActual = null;

function paginaDe(hash) {
  const id = decodeURIComponent((hash || '').replace(/^#\/?/, ''));
  if (!id) return { pagina: $('inicio') };
  const el = document.getElementById(id);
  if (!el) return { pagina: $('inicio') };
  if (el.classList.contains('pagina')) return { pagina: el };
  const contenedora = el.closest('.pagina');            // ancla dentro de una página (p. ej. #fEmail)
  return contenedora ? { pagina: contenedora, ancla: el } : { pagina: $('inicio') };
}

function mostrarPagina(hash, primeraVez) {
  const { pagina, ancla } = paginaDe(hash);
  const cambia = pagina !== paginaActual;
  if (cambia) {
    paginas.forEach(p => { p.hidden = p !== pagina; p.classList.remove('pagina--entra'); });
    if (!primeraVez) {
      void pagina.offsetWidth;                           // reinicia la animación de entrada
      pagina.classList.add('pagina--entra');
      progreso.classList.remove('activo'); void progreso.offsetWidth; progreso.classList.add('activo');
    }
    paginaActual = pagina;
    document.title = pagina.dataset.titulo || document.title;
    metaDescripcion.content = pagina.dataset.descripcion || descripcionInicio;
    document.querySelectorAll('a[href^="#"]').forEach(a => {
      const destino = a.getAttribute('href').slice(1);
      if (destino === pagina.id) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
    });
    dispatchEvent(new CustomEvent('pagina', { detail: { id: pagina.id } }));
  }
  if (ancla) {
    ancla.scrollIntoView({ behavior: sinMovimiento ? 'auto' : 'smooth', block: 'start' });
    if (ancla.matches('input, textarea, select, button')) ancla.focus({ preventScroll: true });
  } else if (cambia) {
    scrollTo({ top: 0, behavior: 'instant' });
    if (!primeraVez) {
      // Lleva el foco al título de la nueva página para lectores de pantalla y teclado
      const titulo = pagina.querySelector('h1');
      if (titulo) titulo.focus({ preventScroll: true });
    }
  }
}

addEventListener('hashchange', () => mostrarPagina(location.hash, false));
mostrarPagina(location.hash, true);

// =========================================================
// 3. APARICIÓN SUAVE AL HACER SCROLL (con escalonado dentro de cada grupo)
// =========================================================
const io = new IntersectionObserver(es => es.forEach(e => {
  if (e.isIntersecting) { e.target.classList.add('visible'); io.unobserve(e.target); }
}), { threshold: .12 });
const grupos = ['.cifras', '.idea__fila > *', '.flujo__paso', '.lab', '.mra', '.bento .caja', '.nosotros__fila > *', '.contacto__caja', '.faq__grupo', '.siguiente', '.pistas li'];
grupos.forEach(sel => document.querySelectorAll(sel).forEach((el, i) => {
  el.classList.add('aparece');
  el.style.setProperty('--retraso', `${Math.min(i, 5) * 60}ms`);
  io.observe(el);
}));

// =========================================================
// 4. COMPARADOR DE LA PORTADA (aprobado: no cambiar)
// =========================================================
const corte = $('corte');
const corteRango = corte.querySelector('.corte__rango');
corteRango.addEventListener('input', () => corte.style.setProperty('--pos', corteRango.value + '%'));

// =========================================================
// 5. LABORATORIO: textos de cada estructura
// =========================================================
const INFO = {
  real: {
    codigo: 'BIOMODELO · VISTA SUPERIOR',
    titulo: 'Cerebro impreso',
    texto: 'Un biomodelo real fabricado en nuestro laboratorio. Pasa por encima para ver cómo lo dividimos en regiones antes de imprimirlo.',
    zonas: {
      frontal:   ['SEG · 01', 'Lóbulo frontal', 'Movimiento, lenguaje y toma de decisiones. Es la zona más grande del cerebro.'],
      parietal:  ['SEG · 02', 'Lóbulo parietal', 'Procesa el tacto, la posición del cuerpo y la orientación en el espacio.'],
      occipital: ['SEG · 03', 'Lóbulo occipital', 'El centro de la visión: interpreta lo que llega desde los ojos.'],
      cisura:    ['SEG · 04', 'Cisura interhemisférica', 'El surco que separa los dos hemisferios, izquierdo y derecho.']
    }
  },
  rm: {
    codigo: 'DICOM · RM AXIAL',
    titulo: 'Resonancia magnética',
    texto: 'Imagen simulada de un tumor cerebral. Así separamos la lesión de lo que hay que proteger.',
    zonas: {
      tumor:       ['SEG · 01', 'Tumor', 'La lesión que hay que extirpar. En el modelo se imprime en un material distinto para reconocerla al tacto.'],
      edema:       ['SEG · 02', 'Edema', 'Tejido inflamado alrededor del tumor. Marca hasta dónde llega la zona afectada.'],
      ventriculos: ['SEG · 03', 'Ventrículos', 'Cavidades llenas de líquido. Son una referencia clave para orientarse durante la cirugía.'],
      sano:        ['SEG · 04', 'Tejido sano', 'El cerebro que hay que preservar a toda costa.']
    }
  },
  '3d': {
    codigo: 'MODELO 3D · INTERACTIVO',
    titulo: 'Gíralo, córtalo, atraviésalo',
    texto: 'Un cerebro real reconstruido a partir de una resonancia. Arrastra para girar y usa la rueda para acercarte. Mueve el corte para ver el interior, activa la segmentación para ver el tumor y los ventrículos, o entra en modo realidad mixta.'
  },
  mra: {
    codigo: 'MRANALYZER · PIPELINE',
    titulo: 'Del DICOM al biomodelo',
    texto: 'El mismo paciente, de principio a fin: cortes de resonancia, segmentación, malla con materiales, impresión capa a capa y ensayo del corte. Mueve la línea de tiempo o salta a una etapa.'
  }
};
const INFO_CASO = {
  cerebro: { '3d': INFO['3d'].texto, mra: INFO.mra.texto },
  torax: {
    '3d': 'Un tórax real reconstruido a partir de un TAC. Arrastra para girar y usa la rueda para acercarte. Mueve el corte para recorrerlo de arriba abajo o activa la segmentación para ver a través del hueso y los pulmones el corazón, los vasos y el nódulo.',
    mra: 'El mismo paciente, de principio a fin: cortes del TAC, segmentación, malla con materiales, impresión capa a capa y ensayo de la resección del nódulo. Mueve la línea de tiempo o salta a una etapa.'
  }
};

const ficha = {
  codigo: $('fichaCodigo'), titulo: $('fichaTitulo'), texto: $('fichaTexto'), lista: $('fichaLista'),
  controles3D: $('controles3D'), controlesMRA: $('controlesMRA'), auto: $('btnAuto')
};

function pintarFicha(grupo, zona) {
  const g = INFO[grupo];
  if (zona && g.zonas && g.zonas[zona]) {
    const [c, t, x] = g.zonas[zona];
    ficha.codigo.textContent = c; ficha.titulo.textContent = t; ficha.texto.textContent = x;
  } else {
    ficha.codigo.textContent = g.codigo; ficha.titulo.textContent = g.titulo; ficha.texto.textContent = g.texto;
  }
  ficha.lista.querySelectorAll('li').forEach(li => li.classList.toggle('on', li.dataset.zona === zona));
}

function montarLista(grupo) {
  const g = INFO[grupo];
  ficha.lista.innerHTML = '';
  ficha.controles3D.hidden = grupo !== '3d';
  ficha.controlesMRA.hidden = grupo !== 'mra';
  ficha.auto.hidden = !g.zonas;
  if (!g.zonas) return;
  Object.entries(g.zonas).forEach(([zona, [c, t]]) => {
    const li = document.createElement('li');
    li.dataset.zona = zona;
    li.innerHTML = `<i></i>${t}<small>${c}</small>`;
    li.addEventListener('pointerenter', () => { pararDemo(); activar(grupo, zona); });
    li.addEventListener('pointerleave', () => activar(grupo, null));
    li.addEventListener('click', () => { pararDemo(); activar(grupo, zona); });
    ficha.lista.appendChild(li);
  });
}

function activar(grupo, zona) {
  const escena = document.querySelector(`.segmentable[data-grupo="${grupo}"]`);
  if (escena) {
    escena.classList.toggle('activo', !!zona);
    escena.querySelectorAll('[data-zona]').forEach(el => el.classList.toggle('zona--on', el.dataset.zona === zona));
  }
  pintarFicha(grupo, zona);
}

document.querySelectorAll('.segmentable').forEach(escena => {
  const grupo = escena.dataset.grupo;
  escena.querySelectorAll('[data-zona]').forEach(el => {
    el.addEventListener('pointerenter', () => { pararDemo(); activar(grupo, el.dataset.zona); });
    el.addEventListener('pointerdown', () => { pararDemo(); activar(grupo, el.dataset.zona); });
  });
  escena.addEventListener('pointerleave', () => activar(grupo, null));
});

// ---------- Autosegmentación de MRAnalyzer: recorre las estructuras una a una ----------
let demo = null;
const demosHechas = new Set();
function pararDemo() {
  if (!demo) return;
  clearTimeout(demo.temporizador);
  const escena = document.querySelector(`.segmentable[data-grupo="${demo.grupo}"]`);
  if (escena) escena.querySelector('[data-hud]').textContent = escena.dataset.hud;
  demo = null;
}
function autosegmentar(grupo) {
  pararDemo();
  const escena = document.querySelector(`.segmentable[data-grupo="${grupo}"]`);
  const hud = escena.querySelector('[data-hud]');
  escena.dataset.hud = escena.dataset.hud || hud.textContent;
  const zonas = Object.keys(INFO[grupo].zonas);
  let i = 0;
  demo = { grupo };
  const paso = () => {
    if (i < zonas.length) {
      hud.textContent = `AUTOSEGMENTACIÓN ${i + 1}/${zonas.length}`;
      activar(grupo, zonas[i++]);
      demo.temporizador = setTimeout(paso, sinMovimiento ? 1600 : 1100);
    } else {
      activar(grupo, null);
      hud.textContent = escena.dataset.hud;
      demo = null;
    }
  };
  demo.temporizador = setTimeout(paso, 500);
}
ficha.auto.addEventListener('click', () => autosegmentar(grupoActual));

// ---------- Pestañas (con flechas del teclado, patrón ARIA) ----------
const pestanas = { tabReal: ['vistaReal', 'real'], tabRM: ['vistaRM', 'rm'], tab3D: ['vista3D', '3d'], tabMRA: ['vistaMRA', 'mra'] };
const ordenPestanas = Object.keys(pestanas);
let grupoActual = 'real';

function elegirPestana(idTab, foco) {
  const [, grupo] = pestanas[idTab];
  pararDemo();
  Object.entries(pestanas).forEach(([t, [v]]) => {
    const sel = t === idTab;
    $(t).setAttribute('aria-selected', sel);
    $(t).tabIndex = sel ? 0 : -1;
    $(v).hidden = !sel;
  });
  if (foco) $(idTab).focus();
  grupoActual = grupo;
  montarLista(grupo);
  pintarFicha(grupo, null);
  if (grupo === '3d') { window.__lab3dPedido = true; cargar3D(); dispatchEvent(new Event('lab:3d')); }
  if (grupo === 'mra') montarMRA($('mraLab'));
  if (INFO[grupo].zonas && !demosHechas.has(grupo) && paginaActual && paginaActual.id === 'laboratorio') {
    demosHechas.add(grupo); autosegmentar(grupo);
  }
}
ordenPestanas.forEach((idTab, i) => {
  $(idTab).addEventListener('click', () => elegirPestana(idTab));
  $(idTab).addEventListener('keydown', e => {
    let j = null;
    if (e.key === 'ArrowRight') j = (i + 1) % ordenPestanas.length;
    if (e.key === 'ArrowLeft') j = (i - 1 + ordenPestanas.length) % ordenPestanas.length;
    if (e.key === 'Home') j = 0;
    if (e.key === 'End') j = ordenPestanas.length - 1;
    if (j !== null) { e.preventDefault(); elegirPestana(ordenPestanas[j], true); }
  });
});
montarLista('real');
pintarFicha('real', null);

// =========================================================
// 6. PIPELINE MRANALYZER (el render vive en js/mranalyzer.js)
// =========================================================
const ETAPAS_CASO = {
  cerebro: [
    ['Adquisición', 'Recibimos la resonancia del paciente en formato DICOM: una pila de cortes que MRAnalyzer coloca en su posición real para reconstruir el volumen.'],
    ['Segmentación', 'MRAnalyzer recorre cada corte y separa las estructuras: corteza, sustancia blanca, ventrículos, tumor y edema. Cada color será después un material distinto.'],
    ['Malla y materiales', 'Con los cortes segmentados se genera la malla 3D de cada estructura, con sus surcos y circunvoluciones, y se le asigna el material que reproduce su tacto.'],
    ['Fabricación', 'La impresora construye el cerebro capa a capa y en varios materiales a la vez, con los ventrículos y el tumor en su sitio.'],
    ['Ensayo', 'El equipo practica el abordaje sobre una copia exacta del paciente: corta hasta la lesión y comprueba márgenes. Si hace falta repetir, se imprime otro idéntico.']
  ],
  torax: [
    ['Adquisición', 'Recibimos el TAC de tórax en formato DICOM: cientos de cortes axiales que MRAnalyzer apila en su posición real para reconstruir el volumen.'],
    ['Segmentación', 'MRAnalyzer separa costillas, esternón y columna, los dos pulmones, el corazón, los grandes vasos, la vía aérea y el nódulo pulmonar.'],
    ['Malla y materiales', 'Cada estructura se convierte en malla 3D: hueso rígido, cartílago flexible, pulmón translúcido y vasos que se pueden seguir hasta el nódulo.'],
    ['Fabricación', 'El tórax se imprime capa a capa en varios materiales: la caja torácica rígida y, dentro, los órganos en la posición exacta del paciente.'],
    ['Ensayo', 'El cirujano planifica la vía de acceso entre costillas y ensaya la resección del nódulo respetando los vasos. Si hace falta, se imprime otra copia idéntica.']
  ]
};
let casoActual = 'cerebro';
let ETAPAS = ETAPAS_CASO.cerebro;
const CHIPS = ['DICOM', 'Segmentación', 'Malla', 'Impresión', 'Ensayo'];
let mraReproduciendo = !sinMovimiento;
let mraEtapa = 0, mraT = 0;

// Three.js y los visores (unos 200 KB comprimidos) solo se descargan cuando hacen falta
let carga3D = null;
function cargar3D() {
  return carga3D ??= Promise.all(['js/mranalyzer.js?v=15', 'js/modelo3d.js?v=15']
    .map(f => import(new URL(f, document.baseURI).href)))
    .catch(() => document.querySelectorAll('.mra__sinwebgl').forEach(el => { el.hidden = false; }));
}
function montarMRA(contenedor) {
  cargar3D();
  window.__mraPedido = contenedor;
  dispatchEvent(new CustomEvent('mra:montar', { detail: { contenedor } }));
}
const ordenMRA = (tipo, detalle) => dispatchEvent(new CustomEvent(tipo, { detail: detalle }));

function pintarPlay() {
  document.querySelectorAll('#mraPlay, #mraPlayLab').forEach(b => {
    b.setAttribute('aria-pressed', mraReproduciendo);
    b.querySelector('.mra__playtxt').textContent = mraReproduciendo ? 'Pausar' : 'Reproducir';
  });
}
pintarPlay();

addEventListener('mra:etapa', e => {
  const { etapa, t, reproduciendo } = e.detail;
  mraReproduciendo = reproduciendo; mraT = t;
  pintarPlay();
  if (etapa !== mraEtapa || !$('mraTitulo').dataset.listo) {
    mraEtapa = etapa;
    $('mraTitulo').dataset.listo = '1';
    $('mraCodigo').textContent = `ETAPA ${String(etapa + 1).padStart(2, '0')} / 05`;
    $('mraTitulo').textContent = ETAPAS[etapa][0];
    $('mraTexto').textContent = ETAPAS[etapa][1];
    [$('mraTitulo'), $('mraTexto')].forEach(el => { el.classList.remove('mra__texto-entra'); void el.offsetWidth; el.classList.add('mra__texto-entra'); });
    document.querySelectorAll('#flujo .flujo__paso').forEach((li, i) => li.classList.toggle('activa', i === etapa));
    document.querySelectorAll('#mraChips .chip').forEach((b, i) => b.setAttribute('aria-pressed', i === etapa));
    $('mraValor').textContent = `${String(etapa + 1).padStart(2, '0')} · ${CHIPS[etapa]}`;
    if (grupoActual === 'mra') {
      ficha.codigo.textContent = `MRANALYZER · ETAPA ${String(etapa + 1).padStart(2, '0')}`;
      ficha.titulo.textContent = ETAPAS[etapa][0];
      ficha.texto.textContent = ETAPAS[etapa][1];
    }
  }
});

// Barras de progreso (se leen del tiempo del visor, sin tocar el DOM en cada fotograma)
function pintarProgreso() {
  requestAnimationFrame(pintarProgreso);
  if (!paginaActual || (paginaActual.id !== 'tecnologia' && !(paginaActual.id === 'laboratorio' && grupoActual === 'mra'))) return;
  if (window.__mraT !== undefined) mraT = window.__mraT;
  const pasos = document.querySelectorAll('.mra__pasos i');
  pasos.forEach((i, k) => i.style.setProperty('--p', Math.max(0, Math.min(1, mraT - k))));
  const activa = document.querySelector('#flujo .flujo__paso.activa');
  if (activa) activa.style.setProperty('--p', mraT - mraEtapa);
  const rango = $('mraTiempo');
  if (document.activeElement !== rango) rango.value = Math.round(mraT * 100);
}
requestAnimationFrame(pintarProgreso);

// Mandos de la página Tecnología
document.querySelectorAll('.flujo__ver').forEach(b => b.addEventListener('click', () => {
  ordenMRA('mra:ir', { etapa: +b.dataset.etapa });
  if (innerWidth < 1040) $('mraTecnologia').scrollIntoView({ behavior: sinMovimiento ? 'auto' : 'smooth', block: 'center' });
}));
[$('mraPlay'), $('mraPlayLab')].forEach(b => b.addEventListener('click', () => ordenMRA('mra:play', { on: !mraReproduciendo })));
$('mraAnterior').addEventListener('click', () => ordenMRA('mra:ir', { etapa: (mraEtapa + 4) % 5 }));
$('mraSiguiente').addEventListener('click', () => ordenMRA('mra:ir', { etapa: (mraEtapa + 1) % 5 }));
// Mandos de la pestaña del laboratorio
document.querySelectorAll('#mraChips .chip').forEach(b => b.addEventListener('click', () => ordenMRA('mra:ir', { etapa: +b.dataset.etapa })));
$('mraTiempo').addEventListener('input', e => ordenMRA('mra:tiempo', { t: e.target.value / 100 }));

// Caso clínico (cerebro de RM o tórax de TAC): un solo estado para el render y el visor del laboratorio
function elegirCaso(id) {
  if (id === casoActual) return;
  casoActual = id;
  ETAPAS = ETAPAS_CASO[id];
  window.__mraCaso = window.__labCaso = id;
  document.querySelectorAll('.casos__op').forEach(b => b.setAttribute('aria-pressed', b.dataset.caso === id));
  INFO['3d'].texto = INFO_CASO[id]['3d'];
  INFO.mra.texto = INFO_CASO[id].mra;
  $('lienzo3d').setAttribute('aria-label', id === 'torax'
    ? 'Modelo 3D interactivo de un tórax real con un nódulo pulmonar. Arrastra o usa las flechas para girarlo.'
    : 'Modelo 3D interactivo de un cerebro real con un tumor. Arrastra o usa las flechas para girarlo.');
  $('mraTitulo').textContent = ETAPAS[mraEtapa][0];
  $('mraTexto').textContent = ETAPAS[mraEtapa][1];
  if (grupoActual === '3d') pintarFicha('3d', null);
  if (grupoActual === 'mra') { ficha.titulo.textContent = ETAPAS[mraEtapa][0]; ficha.texto.textContent = ETAPAS[mraEtapa][1]; }
  ordenMRA('mra:caso', { id });
  ordenMRA('lab:caso', { id });
}
document.querySelectorAll('.casos__op').forEach(b => b.addEventListener('click', () => elegirCaso(b.dataset.caso)));

// Montar el visor en la página que lo necesita
addEventListener('pagina', e => {
  const id = e.detail.id;
  // El póster del vídeo solo se descarga al abrir la página que lo muestra
  document.querySelectorAll(`#${id} video[data-poster]`).forEach(v => { v.poster = v.dataset.poster; v.removeAttribute('data-poster'); });
  if (id === 'tecnologia') montarMRA($('mraTecnologia'));
  if (id === 'laboratorio' && grupoActual === 'mra') montarMRA($('mraLab'));
  if (id === 'laboratorio' && !demosHechas.has(grupoActual) && INFO[grupoActual].zonas) {
    demosHechas.add(grupoActual); autosegmentar(grupoActual);
  }
  if (id !== 'laboratorio') pararDemo();
});
if (paginaActual) dispatchEvent(new CustomEvent('pagina', { detail: { id: paginaActual.id } }));

// =========================================================
// 7. VÍDEO DE BIOIMPRESIÓN: solo se reproduce cuando se ve, y se puede pausar
// =========================================================
// Animación de realidad mixta (Soluciones): solo corre mientras se ve
document.querySelectorAll('.xr').forEach(xr => new IntersectionObserver(([e]) => xr.classList.toggle('xr--activa', e.isIntersecting)).observe(xr));

document.querySelectorAll('video[data-auto]').forEach(video => {
  const boton = video.parentElement.querySelector('.caja__pausa');
  let pausadoPorUsuario = sinMovimiento;
  const pintar = () => { boton.setAttribute('aria-pressed', video.paused); boton.setAttribute('aria-label', video.paused ? 'Reproducir el vídeo' : 'Pausar el vídeo'); };
  new IntersectionObserver(([e]) => {
    if (e.isIntersecting && !pausadoPorUsuario) video.play().catch(() => {});
    else video.pause();
  }, { threshold: .25 }).observe(video);
  video.addEventListener('play', pintar); video.addEventListener('pause', pintar);
  boton.addEventListener('click', () => {
    if (video.paused) { pausadoPorUsuario = false; video.play().catch(() => {}); }
    else { pausadoPorUsuario = true; video.pause(); }
  });
  pintar();
});

// =========================================================
// 8. FORMULARIO DE CONTACTO → contacto.php → info@3dd.es
// =========================================================
const form = $('formContacto');
const campos = {
  email: { el: $('fEmail'), error: $('eEmail'), validar: v => !v ? 'Escribe tu correo para que podamos responderte.' : (/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v) ? '' : 'Este correo no parece válido. Revisa que tenga @ y un dominio, como nombre@hospital.es.') },
  asunto: { el: $('fAsunto'), error: $('eAsunto'), validar: v => v.length < 3 ? 'Escribe un asunto o elige uno de los de abajo.' : '' },
  mensaje: { el: $('fMensaje'), error: $('eMensaje'), validar: v => v.length < 10 ? 'Cuéntanos un poco más (al menos 10 caracteres).' : '' },
  acepto: { el: $('fAcepto'), error: $('eAcepto'), validar: (v, el) => el.checked ? '' : 'Necesitamos tu permiso para usar tus datos y responderte.' }
};
const estado = $('fEstado');
const enviar = $('fEnviar');
$('fTiempo').value = Date.now();

function comprobar(nombre) {
  const c = campos[nombre];
  const msg = c.validar(c.el.value.trim(), c.el);
  c.error.textContent = msg;
  c.error.hidden = !msg;
  c.el.setAttribute('aria-invalid', !!msg);
  return !msg;
}
Object.keys(campos).forEach(n => {
  const c = campos[n];
  c.el.addEventListener('blur', () => { if (c.el.value || c.tocado) comprobar(n); c.tocado = true; });
  c.el.addEventListener(c.el.type === 'checkbox' ? 'change' : 'input', () => { if (c.el.getAttribute('aria-invalid') === 'true') comprobar(n); });
});

// Contador del mensaje
const contador = $('cMensaje').querySelector('span');
campos.mensaje.el.addEventListener('input', () => { contador.textContent = campos.mensaje.el.value.length; });

// Asuntos frecuentes
$('aAsunto').querySelectorAll('button').forEach(b => b.addEventListener('click', () => {
  campos.asunto.el.value = b.textContent;
  comprobar('asunto');
  campos.mensaje.el.focus();
}));

function enlaceCorreo() {
  const datos = new FormData(form);
  const cuerpo = `${datos.get('mensaje')}\n\n— ${datos.get('nombre') || ''} <${datos.get('email')}>`;
  return `mailto:info@3dd.es?subject=${encodeURIComponent(datos.get('asunto') || 'Consulta desde la web')}&body=${encodeURIComponent(cuerpo)}`;
}

form.addEventListener('submit', async e => {
  e.preventDefault();
  const fallos = Object.keys(campos).filter(n => !comprobar(n));
  if (fallos.length) {
    estado.className = 'formulario__estado error';
    estado.textContent = fallos.length === 1 ? 'Revisa el campo marcado.' : `Revisa los ${fallos.length} campos marcados.`;
    campos[fallos[0]].el.focus();
    return;
  }
  enviar.disabled = true; enviar.classList.add('enviando'); enviar.textContent = 'Enviando…';
  estado.className = 'formulario__estado'; estado.textContent = '';
  try {
    const r = await fetch(form.action, { method: 'POST', body: new FormData(form), headers: { Accept: 'application/json' } });
    const json = await r.json().catch(() => ({}));
    if (r.ok && json.ok) {
      $('fExitoCorreo').textContent = campos.email.el.value.trim();
      form.hidden = true;
      $('fExito').hidden = false;
      $('fExito').focus();
      return;
    }
    throw new Error(json.error || 'servidor');
  } catch (err) {
    // El mensaje no se pierde: lo que escribió sigue en el formulario y puede enviarlo por su correo
    estado.className = 'formulario__estado error';
    const motivo = err.message && err.message !== 'servidor' && !/fetch|network|Failed/i.test(err.message) ? err.message + ' ' : 'No hemos podido enviar el mensaje desde la web. ';
    estado.innerHTML = '';
    estado.append(motivo, Object.assign(document.createElement('a'), { href: enlaceCorreo(), textContent: 'Envíalo desde tu correo' }), ' (se abrirá con tu texto ya escrito).');
  } finally {
    enviar.disabled = false; enviar.classList.remove('enviando'); enviar.textContent = 'Enviar mensaje';
  }
});

$('fOtro').addEventListener('click', () => {
  form.reset(); contador.textContent = '0';
  $('fTiempo').value = Date.now();
  Object.values(campos).forEach(c => { c.error.hidden = true; c.el.removeAttribute('aria-invalid'); c.tocado = false; });
  estado.textContent = '';
  $('fExito').hidden = true; form.hidden = false;
  campos.email.el.focus();
});

// =========================================================
// COOKIES: aviso, preferencias y consentimiento
// La elección se guarda 12 meses en la cookie técnica a3d_cookies ("analitica=1" o "analitica=0").
// Para añadir una herramienta de analítica, cárgala SOLO dentro de activarAnalitica():
// así nunca se ejecuta sin consentimiento y se puede retirar desde "Configurar cookies".
// =========================================================
(function () {
  const COOKIE = 'a3d_cookies', DURACION = 365 * 24 * 3600;
  const aviso = $('avisoCookies'), ajustes = $('cookiesAjustes'), casilla = $('cookiesAnalitica');
  const boton = accion => aviso.querySelector(`[data-cookies="${accion}"]`);

  function leer() {
    const m = document.cookie.match(new RegExp('(?:^|; )' + COOKIE + '=([^;]*)'));
    return m ? { analitica: decodeURIComponent(m[1]).includes('analitica=1') } : null;
  }
  function guardar(prefs) {
    const seguro = location.protocol === 'https:' ? '; Secure' : '';
    document.cookie = `${COOKIE}=${encodeURIComponent('v1|analitica=' + (prefs.analitica ? 1 : 0))}; Max-Age=${DURACION}; Path=/; SameSite=Lax${seguro}`;
    aplicar(prefs);
    cerrar();
  }
  function activarAnalitica() {
    // Aquí iría la carga de la herramienta de analítica (de momento no hay ninguna instalada).
  }
  function aplicar(prefs) {
    window.a3dCookies.consentimiento = prefs;
    if (prefs.analitica) activarAnalitica();
    dispatchEvent(new CustomEvent('cookies:consentimiento', { detail: prefs }));
  }
  function verAjustes(si) {
    ajustes.hidden = !si;
    boton('configurar').setAttribute('aria-expanded', si);
    boton('configurar').hidden = si;
    boton('guardar').hidden = !si;
    aviso.classList.toggle('cookies--ajustes', si);
  }
  function abrir(conAjustes) {
    const prefs = leer();
    casilla.checked = !!(prefs && prefs.analitica);
    aviso.hidden = false;
    requestAnimationFrame(() => aviso.classList.add('cookies--visible'));
    verAjustes(!!conAjustes);
    if (conAjustes) casilla.focus();
  }
  function cerrar() {
    aviso.classList.remove('cookies--visible');
    setTimeout(() => { if (!aviso.classList.contains('cookies--visible')) aviso.hidden = true; }, sinMovimiento ? 0 : 260);
  }

  aviso.addEventListener('click', e => {
    const accion = e.target.closest('[data-cookies]')?.dataset.cookies;
    if (accion === 'aceptar') guardar({ analitica: true });
    if (accion === 'rechazar') guardar({ analitica: false });
    if (accion === 'configurar') { verAjustes(true); casilla.focus(); }
    if (accion === 'guardar') guardar({ analitica: casilla.checked });
  });
  ajustes.addEventListener('submit', e => { e.preventDefault(); guardar({ analitica: casilla.checked }); });
  document.querySelectorAll('[data-cookies-abrir]').forEach(b => b.addEventListener('click', () => abrir(true)));

  window.a3dCookies = { consentimiento: null, abrir };
  const previas = leer();
  if (previas) aplicar(previas); else abrir(false);
})();
