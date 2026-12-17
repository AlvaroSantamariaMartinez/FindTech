# Caja holográfica para MRAnalyzer · v3

Una caja con la forma de una pantalla espacial (estilo Sony ELF). La cara inclinada es un cristal semiespejo, y la pantalla va escondida en el techo. El órgano aparece **flotando detrás del cristal**, orientado como en el visor 3D de MRAnalyzer. Una webcam sigue tus ojos: al mover la cabeza, ves el órgano desde otro lado.

![Caja montada](caja/montaje.png)

- Medidas: **178 × 131 × 133 mm** (ancho × fondo × alto).
- Holograma: hasta **154 × 86 mm**.
- Esquema de funcionamiento: [esquema_holograma_v3.svg](esquema_holograma_v3.svg).

## 1. Materiales (≈ 98 €)

| Pieza | Producto (Amazon.es) | Precio |
|---|---|---|
| Pantalla 7" 1024×600 HDMI, no táctil | [CUQI 7" IPS](https://www.amazon.es/Pulgadas-Raspberry-Display-1024x600-Monitor/dp/B0D6YTVNCW) | 39,99 € |
| Metacrilato transparente 2 mm, 5× A4 | [JHDZ](https://www.amazon.es/Metraquilato-Transparente-Acrilico-transparente-decoraci%C3%B3n/dp/B0D98B1XPP) | 12,99 € |
| Vinilo espejo unidireccional | [JOLIHOME 44×200 cm](https://www.amazon.es/JOLIHOME-Unidireccional-Protector-Privacidad-Deorativos/dp/B09YTVDK2H) | 13,99 € |
| Webcam USB 1080p | [Webcam 1080p](https://www.amazon.es/-/en/Webcam-Camcorder-Resolution-Conferencing-Streaming/dp/B0CB2JQZLH) | ~15 € |
| Terciopelo negro adhesivo, A4 | [Láminas de terciopelo](https://www.amazon.es/Adhesivas-Posterior-Terciopelo-Resistentes-Manualidades/dp/B084ZFKJFR) | ~9 € |
| Imanes de neodimio 6×3 mm | [Magenesis](https://www.amazon.es/Magenesis-Im%C3%A1n-de-neodimio/dp/B076VNQCGL) | 6,99 € |
| Filamento PLA **negro mate** (unos 280 g) | [ELEGOO Matte](https://www.amazon.es/ELEGOO-Filamento-Impresora-Dimensional-Impresoras/dp/B0D4ZB6D5D) | 15,99 € (si no tienes) |

Además necesitas:
- **En el PC:** una salida HDMI libre (o un adaptador USB-C a HDMI) y dos puertos USB, uno para la alimentación de la pantalla y otro para la webcam.
- **Herramientas:** cúter con hoja nueva, regla metálica, pegamento de contacto o cinta de doble cara fina, y una tarjeta de plástico para alisar el vinilo.

## 2. Antes de imprimir: mide tu pantalla

Las medidas de la caja salen de la pantalla. Abre `caja/caja_holografica.scad` en [OpenSCAD](https://openscad.org) (gratis) y comprueba los valores del principio con un calibre o una regla:

| Variable | Qué medir | Valor por defecto |
|---|---|---|
| `pant_ancho`, `pant_fondo`, `pant_grosor` | El módulo de la pantalla: cristal y marco, **sin** la placa | 165 × 100 × 6 |
| `act_ancho`, `act_fondo` | La zona que se ilumina | 154,2 × 85,9 |
| `act_desp_y` | Del borde del módulo al principio de la zona iluminada, en el lado que irá **delante** | 7,05 |
| `placa_alto` | Lo que sobresale la controladora por detrás, con los conectores | 16 |

Si cambias algo, exporta de nuevo con **Diseño → Renderizar (F6) → Exportar STL**, poniendo antes `pieza = "cuerpo"`, `"techo"` o `"tapa"`. También puedes hacerlo desde la terminal:

```bash
openscad -D 'pieza="cuerpo"' -o cuerpo.stl caja/caja_holografica.scad
```

Al renderizar, la consola de OpenSCAD muestra las medidas finales de la caja y del cristal.

## 3. Imprimir

| Pieza | Archivo | Orientación | Tiempo aprox. |
|---|---|---|---|
| Cuerpo | `caja/cuerpo.stl` | Tal cual: la base en la cama | 7–9 h |
| Techo | `caja/techo.stl` | Tal cual: la ventana en la cama, abierto hacia arriba | 2–3 h |
| Tapa | `caja/tapa.stl` | Plana | 30 min |

- **Material:** PLA negro mate. Cuanto menos brille, mejor se ve el holograma.
- **Ajustes:** capa de 0,2 mm, 3 perímetros, relleno del 15 %, **sin soportes**.
- **Tamaño:** la cama tiene que ser de al menos 180 × 135 mm (sirve cualquier impresora de 220 × 220).
- **Antes de seguir:** prueba que una tira de metacrilato de 2 mm entra por las ranuras a 45° de los laterales. Si queda justa, sube `ranura` 0,2 mm y vuelve a imprimir.

## 4. Cortar el cristal

1. **Corta una pieza de metacrilato de 170 × 122 mm.** Deja puesto el plástico protector y marca la línea con 6–8 pasadas de cúter sobre la regla metálica. Luego parte la pieza apoyando la línea en el borde de la mesa.
2. **Pega el vinilo espejo en una cara, solo después de probar sin él.** Quita el protector de esa cara, moja el metacrilato con agua y una gota de jabón, coloca el vinilo y saca el agua con la tarjeta, del centro hacia fuera. Recorta lo que sobre.
   - El vinilo da un holograma más brillante y un fondo más oscuro.
   - Pruébalo primero sin vinilo para ver la diferencia: con poca luz en la habitación puede no hacer falta.
3. **El vinilo va en la cara de arriba**, la que mira a la pantalla.

## 5. Montaje

1. **Forra el interior de negro.** Corta terciopelo adhesivo para el suelo, la pared trasera y los laterales de la cámara (la zona que queda **detrás** del cristal). Es lo que hace que el órgano «flote»: cualquier brillo del fondo se ve.
2. **Pega los imanes** en los 4 agujeros, 2 en la pared trasera del cuerpo y 2 en la cara de abajo del techo, con una gota de pegamento. **Comprueba la polaridad antes de pegar:** deben atraerse con el techo puesto.
3. **Coloca la pantalla en el techo:**
   - Va **boca abajo** sobre la ventana, con la zona iluminada encajada en ella.
   - **El borde superior de la imagen va hacia el fondo**, hacia la pared trasera. Así el programa ya la espeja bien. Si la montas al revés, se arregla con las teclas M y V (ver el apartado 6).
   - La controladora queda encima. Saca los cables por la abertura trasera del techo y cierra con la tapa.
4. **Mete el cristal** deslizándolo por las ranuras a 45° desde arriba, hasta que el canto de abajo apoye en el zócalo.
5. **Pon el techo** encima: entra por los dos pivotes y lo sujetan los imanes.
6. **Pon la webcam** pinzada en el canto delantero del techo, centrada, mirando hacia donde estará el público. Pasa su cable por encima hacia la abertura trasera.
7. **Conecta los cables al PC:** el HDMI de la pantalla, su USB de alimentación y el USB de la webcam.

## 6. Software (MRAnalyzer)

Los cambios están en la rama **`holograma`** del repositorio de MRAnalyzer.

1. **Configura la pantalla en Windows:** ve a *Configuración → Pantalla*. La pantalla de la caja debe estar en **Extender** (no Duplicar), a 1024×600 y con orientación horizontal.
2. **Abre un resultado** en MRAnalyzer, pasa a la vista 3D y pulsa el botón nuevo **«Ver en la caja holográfica»**. Está junto a «Abrir en una ventana nueva». También lo tienes en la paleta de órdenes.
3. **Se abre una ventana de Chrome o Edge** a pantalla completa en la pantalla de la caja (es la pantalla secundaria más pequeña). La primera vez, el navegador pide permiso para la cámara: acéptalo.
4. **Sincronización:** al girar el modelo en el visor principal, el holograma gira igual. Si no tocas el visor durante 10 s, gira solo despacio (modo demo).
5. **Atajos en la ventana del holograma:**

| Tecla | Acción |
|---|---|
| **F** o doble clic | Pantalla completa |
| **H** | Ayuda |
| **P** | Panel de ajustes: medidas de la caja y estado del seguimiento |
| **S** | Seguimiento de ojos sí / no |
| **G** | Giro automático sí / no |
| **M** / **V** | Espejo horizontal / vertical |
| **+** / **−** | Tamaño del órgano |
| **↑** / **↓** | Profundidad: más hacia dentro o más hacia fuera del cristal |

Los ajustes se guardan en ese navegador.

### Calibración del seguimiento (panel P)

- **Webcam X / Y / Z:** dónde está la webcam respecto al centro del holograma. Por defecto son 0 / 80 / 101 mm, con la webcam centrada sobre el canto delantero del techo. Si la colocas en otro sitio, mide y corrígelo.
- **Campo de la webcam:** el ángulo de visión horizontal que dice su ficha, normalmente entre 60 y 78°. Si al acercarte el órgano «se escapa», ajústalo.
- **Distancia entre ojos:** 63 mm de media en adultos. Con niños, unos 55.
- **Cómo comprobarlo:** cierra un ojo y mueve la cabeza a los lados y hacia delante y atrás. El órgano debe quedarse quieto en su sitio, como un objeto real dentro de la caja. Si se desliza con tu cabeza o al revés, cambia poco a poco el campo de la webcam (afecta a la distancia calculada) y la Webcam Y / Z hasta que parezca fijo.

### Cómo funciona por dentro

- **`app/static/holograma.js`:**
  - Dibuja con una proyección «fuera de eje»: la imagen reflejada es una ventana, y el centro de proyección es tu ojo, medido con la webcam.
  - Detecta la cara con **MediaPipe Face Detector**, incluido en `vendor/mediapipe`, así que funciona sin internet.
  - Calcula la distancia a partir de lo separados que se ven los ojos.
- **Visor principal:** manda su orientación y qué modelo enseña a `POST /api/holograma`, como mucho 30 veces por segundo y solo después de abrir la caja.
- **Ventana de la caja:** recibe esos datos por `GET /api/holograma/flujo`. Va por el motor porque esta ventana va en el navegador del sistema, que es donde la webcam funciona en todos los equipos.

## 7. Si algo falla

| Problema | Solución |
|---|---|
| Se ve un rectángulo gris | Es el negro del LCD reflejado. Baja el brillo de la pantalla de la caja, baja la luz de la habitación y pon el vinilo espejo. |
| La imagen sale del revés | Teclas **M** o **V**. |
| Imagen doble (dos reflejos) | El metacrilato refleja por sus dos caras. El vinilo lo atenúa mucho; también puedes usar metacrilato más fino. |
| «Sin seguimiento de ojos» | El navegador no tiene permiso para la cámara (icono de la cámara en la barra de direcciones), u otra aplicación la está usando. |
| La ventana no sale en la pantalla de la caja | Arrástrala a esa pantalla y pulsa **F**. |
| El holograma no gira con el visor | Pulsa otra vez «Ver en la caja holográfica»: así el visor principal empieza a enviar. |
