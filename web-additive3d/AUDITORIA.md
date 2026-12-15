# Auditoría de calidad: web de Additive 3D Engineering

Fecha: 15/12/2026 · Versión revisada: `?v=14` · Entorno de prueba: Chromium (Playwright), escritorio 1440×900 y móvil 390×844, servidor PHP local con la misma CSP que `.htaccess`.

## Nota global: 8,6 / 10

| Área | Nota | Resumen |
|---|---|---|
| Accesibilidad (WCAG 2.1 AA) | 9,0 | 0 incumplimientos de axe-core en las 10 páginas; teclado, foco y movimiento reducido correctos |
| Rendimiento | 8,5 | Portada ≈ 0,5 MB y 14 peticiones; el 3D se descarga solo al abrir Tecnología o el Laboratorio |
| SEO técnico | 7,5 | Títulos, descripciones, datos estructurados y sitemap; las rutas con `#` limitan la indexación por página |
| Seguridad y privacidad | 9,0 | Sin terceros; aviso de cookies con consentimiento previo; CSP estricta; formulario con protecciones antispam y de inyección |
| Diseño, UI y movimiento | 9,0 | Estética original intacta; tokens de movimiento únicos; render real de MRAnalyzer con cerebro y tórax |
| Legal (RGPD/LSSI) | 7,5 | Aviso legal, privacidad, cookies y capa informativa del formulario completos, **pendientes de datos de la empresa** |

## 1. Accesibilidad (WCAG 2.1 AA)
Medido con axe-core 4 (reglas wcag2a, wcag2aa, wcag21a, wcag21aa y best-practice) en cada página:

- **0 incumplimientos** en inicio, tecnología, laboratorio, soluciones, nosotros, FAQ, contacto, aviso legal, privacidad y cookies.
- Contraste revisado a mano para los colores de texto sobre los fondos oscuros: gris `#8e9bb0` 7,1:1; texto secundario 10,1:1; cian 13:1; azul 6:1; violeta 5,4:1; botón rojo con texto blanco 5:1. El rojo del logo `#d62839` (4:1) no se usa como color de texto.
- Enlace "Saltar al contenido" como primer Tab; al cambiar de página el foco va al `h1`; un solo `h1` por página.
- Pestañas del laboratorio con roles ARIA y flechas del teclado; los lienzos 3D se giran con las flechas; interruptores con `aria-pressed`; selector Cerebro/Tórax como grupo de botones.
- Formulario: etiquetas visibles, errores junto a cada campo con `aria-invalid` y texto (no solo color), estado anunciado con `aria-live`.
- `prefers-reduced-motion`: el render de MRAnalyzer arranca en pausa, sin giro automático; las entradas pasan a fundidos suaves.

**Mejoras pendientes (menores):**
- El vídeo de bioimpresión no tiene audio, pero axe pide confirmar subtítulos: añadir una línea de descripción bajo el vídeo eliminaría la duda.
- Dos botones de Tecnología tienen nombre accesible distinto del texto visible (`label-content-name-mismatch`, revisión manual): no es un fallo AA, pero conviene que el nombre empiece por el texto visible.

## 2. Rendimiento
| Carga | Peticiones | Peso (sin comprimir) |
|---|---|---|
| Portada (`#inicio`) | 14 | ≈ 0,5 MB |
| Tecnología (con el render 3D) | 30 | ≈ 3,4 MB |

- Three.js (675 KB, ≈ 170 KB con gzip) y los visores **se cargan bajo demanda** (antes iban en todas las páginas: la portada pesaba 1,7 MB).
- Imágenes de páginas ocultas con `loading="lazy"`; el póster del vídeo solo se descarga al abrir Soluciones; el vídeo pasó de 11,6 MB a 2,65 MB y no se precarga.
- Modelos anatómicos: cerebro ≈ 1,1 MB, tórax ≈ 1,1 MB más sus cortes; se piden solo al ver ese caso y se comprimen con gzip (`.htaccess`).
- Tipografías propias en woff2 con `preload` de las principales; caché larga para CSS/JS/fuentes con versionado `?v=`.
- El render se detiene cuando sale de pantalla y no se dibuja en pestañas ocultas.

**Mejoras pendientes:** convertir los JPG grandes a AVIF/WebP con `<picture>` (≈ −30 %); medir con PageSpeed Insights una vez publicado (la nota de GPU en local no es representativa).

## 3. SEO técnico
- `lang="es"`, `canonical`, meta descripción, Open Graph/Twitter con imagen nueva (`img/compartir.jpg`), JSON-LD de `Organization` y `FAQPage`.
- Cada página cambia el `<title>` y la descripción al abrirse.
- Añadidos `robots.txt` y `sitemap.xml`.

**Limitación a conocer:** al ser una sola página con rutas `#`, Google indexa una URL (la portada). El contenido de las otras páginas está en el HTML y se rastrea, pero no posiciona como páginas separadas. Si el SEO por sección llega a ser prioritario, el paso siguiente sería generar un HTML por página (`/tecnologia/`, `/faq/`…) con el mismo diseño.

## 4. Seguridad y privacidad
- **Cero peticiones a terceros** (comprobado en las 10 páginas): sin Google Fonts, CDN ni analítica.
- **Cookies:** aviso en la primera visita con Aceptar y Rechazar al mismo nivel y panel Configurar por categorías (técnicas siempre activas, analítica opcional y desactivada por defecto). La elección se guarda 12 meses en una cookie técnica propia (`a3d_cookies`, `SameSite=Lax`, `Secure` en HTTPS) y se puede cambiar desde el pie y desde la Política de cookies. Probado: rechazar, recargar sin aviso, reabrir y aceptar. Ahora mismo no hay herramienta de analítica: la categoría está preparada para cuando se instale.
- `.htaccess`: HTTPS obligatorio, HSTS, `X-Content-Type-Options`, `Referrer-Policy`, `X-Frame-Options`, `Permissions-Policy` y **CSP** sin `unsafe-inline` en scripts (el `importmap` va autorizado por hash). Bloquea `CLAUDE.md`, `LEEME.txt`, `AUDITORIA.md` y `herramientas/`.
- `contacto.php` probado: solo POST (405), comprobación de origen (403 a otros dominios; corregido un fallo que bloqueaba envíos legítimos con puerto o `www.`), validación (422), campo trampa y tiempo mínimo (los robots reciben "ok" sin envío), límite de 5 envíos por hora y IP (429, guardando solo un hash), saltos de línea eliminados en cabeceras (inyección `Bcc:` neutralizada). El correo llega con `Reply-To` del usuario.
- Si el servidor falla, el formulario ofrece abrir el correo del usuario con el texto ya escrito.

## 5. Diseño, interfaz y movimiento
- Se mantienen la paleta, las tipografías, las tarjetas y el deslizador de la portada (intacto).
- Movimiento con curvas y duraciones únicas (`--ease-out`, `--dur-rapida/media`), sin `transition: all`, con estados de pulsación y hover solo en dispositivos con ratón.
- **Render de MRAnalyzer** con anatomía real: cerebro de RM (plantilla MNI ICBM152) y tórax de TAC (TotalSegmentator), en 5 etapas (cortes DICOM, segmentación, malla multimaterial, impresión capa a capa y ensayo del abordaje), sincronizado con los textos, las tarjetas y las barras de progreso.
- Visor del laboratorio con los mismos casos reales, corte axial, segmentación (ver a través del hueso o de la corteza) y modo realidad mixta.
- Móvil (390 px): sin desbordamiento horizontal en ninguna página; HUD del render compactado.

**Mejoras pendientes:** en móvil las pestañas del laboratorio se desplazan en horizontal (la cuarta queda cortada a la vista hasta deslizar); un degradado en el borde indicaría que hay más.

## 6. Legal (RGPD / LSSI-CE)
- Aviso legal (art. 10 LSSI), política de privacidad con tabla de tratamientos, base jurídica, plazos, derechos, encargado de tratamiento (hosting) y apartado específico para estudios de pacientes (la empresa como encargada, art. 28 RGPD); política de cookies con tabla de cookies y aviso de consentimiento; primera capa informativa y casilla de consentimiento en el formulario; aviso para no enviar datos de pacientes por el formulario.
- Créditos de los datos anatómicos (MNI y TotalSegmentator, CC BY 4.0) en el Aviso legal y en `herramientas/CREDITOS.txt`.

**Pendiente antes de publicar (bloqueante):** completar los campos marcados en amarillo (razón social, NIF, domicilio, datos registrales, confirmación de la ubicación de los servidores del hosting) y crear el buzón `web@3dd.es`. Conviene que un asesor revise los textos, sobre todo el tratamiento de datos de salud.

## 7. Supuestos sobre el contenido
- Las etapas y capacidades de MRAnalyzer se han descrito a partir de la web original; conviene que el equipo confirme que reflejan el software real.
- Los modelos de la web son de demostración (plantilla y TAC públicos con lesiones simuladas) y así se indica en el Aviso legal.

## 8. Cambios posteriores (v15)
- **Soluciones · Biomodelo + realidad mixta:** nueva animación con la foto real del biomodelo y una capa XR anclada que se balancea con el "movimiento de cabeza": anclaje del visor, barrido, venas corticales, tumor con margen de seguridad y etiquetas. Las venas se generan por crecimiento vascular sobre los surcos reales de la foto, con grosor jerárquico, entrada oblicua en el seno sagital superior y vena de Trolard de mayor calibre. La animación es solo CSS/SVG, sin WebGL; se pausa fuera de pantalla y queda estática con movimiento reducido.
- **Cookies:** aviso de consentimiento y política reescrita (apartado 4).
- axe-core: 0 incumplimientos en las 10 páginas y en el aviso de cookies.
