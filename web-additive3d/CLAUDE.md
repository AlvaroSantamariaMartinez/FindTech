# Web de Additive 3D Engineering: notas para Claude

Web estática (HTML, CSS y JavaScript sin frameworks ni build) más un único PHP para el formulario. Se publica tal cual en un hosting (Hostinger, dominio 3dd.es).
Responde al usuario en español.

## Qué cuenta la web
Additive 3D Engineering convierte la resonancia (RM) o el TAC (AC) de un paciente en una copia exacta impresa en 3D, con materiales que imitan el tejido humano. El resultado es un producto real, único y repetible, que sirve para planificar cirugías, entrenar y formar. Su software propio es **MRAnalyzer** (DICOM → segmentación → malla y materiales → impresión → ensayo).
Estilo: tecnológico e innovador, colores oscuros, detalles en cian y azul eléctrico y el rojo del logo. No hay tienda.

## Cómo está organizada
Es una sola página (`index.html`) dividida en "páginas" (`<div class="pagina" id="…">`). Solo se ve una a la vez; el menú cambia de página con el `#` de la dirección (`#tecnologia`, `#contacto`…) sin hacer scroll. Cada página tiene `data-titulo` y `data-descripcion` (título y descripción para buscadores y pestaña).

Páginas: `#inicio` (portada, cifras, idea "Ningún cirujano…" y bloque de contacto), `#tecnologia` (render de MRAnalyzer + 5 pasos), `#laboratorio` (4 pestañas: cerebro real, resonancia, modelo 3D y pipeline MRAnalyzer), `#soluciones`, `#nosotros`, `#faq`, `#contacto` (formulario), `#aviso-legal`, `#privacidad`, `#cookies`.

## Archivos
- `index.html`: todo el contenido, con comentarios en español que separan las páginas.
- `css/estilos.css`: todo el diseño. Colores y tiempos de animación son variables al principio (`--fondo`, `--cian`, `--azul`, `--rojo`, `--ease-out`, `--dur-rapida`…).
- `js/web.js`: router de páginas, menú, animaciones de entrada, deslizador de la portada, pestañas y textos del laboratorio (`INFO`, `INFO_CASO`), textos de las etapas de MRAnalyzer (`ETAPAS_CASO`), selector de caso Cerebro/Tórax y formulario. Carga los visores 3D solo cuando hacen falta (`cargar3D()`).
- `js/anatomia.js`: carga los casos anatómicos reales de `modelos/` (mallas y cortes) y sus materiales.
- `js/mranalyzer.js`: el render animado del pipeline (un solo visor Three.js que se mueve entre Tecnología y el laboratorio). Se le habla con eventos `mra:montar`, `mra:ir`, `mra:play`, `mra:tiempo`, `mra:caso`.
- `js/modelo3d.js`: el visor interactivo del laboratorio (pestaña C), con corte, segmentación, realidad mixta y caso (`lab:caso`).
- `js/vendor/`: Three.js 0.170 servido desde la propia web (sin CDN). Lo enlaza el `importmap` de `index.html`.
- `modelos/cerebro/`, `modelos/torax/`: mallas (`.bin`) y cortes (`cortes-img.jpg`, `cortes-seg.png`) generados con `herramientas/generar_anatomia.py`. Créditos y licencias en `herramientas/CREDITOS.txt` (y en el Aviso legal, que debe mantenerlos).
- `fonts/`: tipografías servidas desde la propia web (sin Google Fonts).
- `contacto.php`: envía el formulario a info@3dd.es.
- Aviso de cookies: HTML `#avisoCookies` al final de `index.html`, lógica en el apartado COOKIES de `js/web.js`. La elección se guarda 12 meses en la cookie técnica `a3d_cookies`. No hay ninguna herramienta de analítica instalada: si se añade, se carga **solo** dentro de `activarAnalitica()` y hay que añadirla a la tabla de `#cookies`.
- Animación de realidad mixta (Soluciones, `.xr`): foto recortada `img/biomodelo-recorte.webp` + capa SVG. Las venas se generan con `herramientas/generar_venas.py` (crecimiento vascular sobre los surcos reales de la foto) y se escriben entre `<!-- venas:inicio -->` y `<!-- venas:fin -->`; no se editan a mano.
- `.htaccess`: HTTPS, cabeceras de seguridad (CSP), caché y compresión.
- `img/render-mra-*.jpg` y `img/compartir.jpg`: capturas del render (Soluciones, pósters y vista previa al compartir).

## Reglas importantes
- **No cambiar el deslizador de la portada** (`<figure class="corte" id="corte">` y las reglas `.corte*` del CSS). Al dueño le gusta tal cual.
- Las zonas interactivas del laboratorio son trazados SVG dibujados encima de las fotos `portada-modelo.jpg` (viewBox 1100) y `resonancia-cerebral.jpg` (viewBox 1254). Si se cambia una de esas fotos, hay que volver a dibujar sus zonas.
- El control del corte 3D es `#corte3d` (no `#corte`, que es el de la portada).
- Los enlaces a CSS y JS llevan `?v=15` para evitar la caché del navegador (también dentro de `web.js` y en los `import` de `anatomia.js`). Súbelo en todos a la vez (`?v=16`…) cuando cambies esos archivos.
- Si cambias el texto del `<script type="importmap">`, recalcula su hash sha256 y cámbialo en la CSP de `.htaccess`, o el 3D dejará de funcionar en el servidor.
- El contacto es `info@3dd.es`. `contacto.php` envía desde `web@3dd.es`: ese buzón debe existir en hPanel → Correos.
- Los datos legales pendientes están marcados con `<span class="pendiente">[…]</span>` en Aviso legal y Privacidad (razón social, NIF, domicilio, registro). Hay que rellenarlos antes de publicar.

## Ver la web en local
Hay que servir la carpeta (el 3D usa módulos y el formulario usa PHP):
`php -S localhost:8765` desde esta carpeta, y abrir http://localhost:8765
(Con `python -m http.server 8765` se ve todo menos el envío del formulario, que pasará a abrir el correo del usuario.)

## Publicar
Sube el contenido de esta carpeta (no la carpeta en sí; `herramientas/` no hace falta) a `public_html` del sitio en Hostinger, con el Administrador de archivos de hPanel o con la CLI: `hostinger up . --domain <dominio> --format json`.
Cuidado: publicar sustituye la web que haya en ese dominio. Pregunta antes de hacerlo.
