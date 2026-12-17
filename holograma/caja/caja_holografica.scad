// Caja holográfica para MRAnalyzer · v3 (holograma con forma de ELF)
// -------------------------------------------------------------------
// Pantalla de 7" boca abajo en el techo, cristal semiespejo a 45° (la cara inclinada) y cámara oscura detrás.
// Tres piezas para imprimir (sin soportes):
//   pieza = "cuerpo"  base + zócalo + laterales con la ranura del cristal + pared trasera   (de pie, base en la cama)
//   pieza = "techo"   marco del techo con la ventana de la pantalla                         (ventana en la cama)
//   pieza = "tapa"    tapa superior del techo (acceso a la controladora)                     (plana)
//   pieza = "todo"    las tres montadas, con la pantalla y el cristal (solo para ver)
// Exportar:  openscad -D 'pieza="cuerpo"' -o cuerpo.stl caja_holografica.scad
//
// Ejes: X ancho (izquierda-derecha), Y fondo (0 = frente), Z alto. Medidas en mm.
// ¡MIDE TU PANTALLA ANTES DE IMPRIMIR! Las de abajo son las típicas de una 7" 1024×600 HDMI (CUQI y similares).

pieza = "todo";

/* [Pantalla] */
pant_ancho  = 165.0;   // módulo (cristal + marco) de la pantalla
pant_fondo  = 100.0;
pant_grosor = 6.0;
act_ancho   = 154.2;   // zona que se ve (activa)
act_fondo   = 85.9;
act_desp_y  = (pant_fondo - act_fondo) / 2;  // de su borde delantero a la zona activa (mídelo: a veces no es centrada)
placa_alto  = 16;      // hueco para la controladora encima de la pantalla

/* [Caja] */
holgura     = 0.6;     // juego alrededor de la pantalla
lat         = 6;       // grosor de los laterales
pared_tras  = 9;       // grosor de la pared trasera (lleva los imanes)
base_gr     = 2.4;     // grosor de la base
zocalo_alto = 20;      // altura del canto inferior del cristal
fondo_tras  = 25;      // cámara oscura detrás de la imagen
banda       = 8;       // anchura del marco que sigue al cristal (estética ELF)
techo_suelo = 1.6;     // suelo del techo (bajo la pantalla)
techo_pared = 3;
tapa_gr     = 2;

/* [Cristal] */
cristal_gr  = 2.0;     // metacrilato de 2 mm (+ vinilo)
ranura      = cristal_gr + 0.6;
ranura_prof = 2.5;     // lo que entra el cristal en cada lateral

/* [Imanes 6×3] */
iman_d = 6.3;
iman_h = 3.2;

$fn = 48;
eps = 0.01;

// --- medidas derivadas
in_ancho = pant_ancho + 2 * holgura;            // hueco interior
ancho    = in_ancho + 2 * lat;
y_c0     = techo_pared + holgura + act_desp_y;  // canto inferior del cristal (= borde delantero de la zona activa)
y_c1     = y_c0 + act_fondo;                    // canto superior (= borde trasero de la zona activa: plano de la imagen)
fondo    = max(y_c1 + fondo_tras + pared_tras, techo_pared + pant_fondo + 2 * holgura + techo_pared + 6);
z_c0     = zocalo_alto;
z_c1     = z_c0 + act_fondo;
alto_cuerpo = z_c1 + 1;                         // el techo empieza aquí
techo_alto  = techo_suelo + pant_grosor + placa_alto;  // sin la tapa
cristal_ancho = in_ancho + 2 * (ranura_prof - 0.5);
cristal_largo = (alto_cuerpo - z_c0) * sqrt(2) - 1;
imanes = [[lat + 8, fondo - pared_tras / 2], [ancho - lat - 8, fondo - pared_tras / 2]];
pivotes = [[lat / 2, fondo - pared_tras - 12], [ancho - lat / 2, fondo - pared_tras - 12]];

echo(str("Caja: ", ancho, " x ", fondo, " x ", alto_cuerpo + techo_alto + tapa_gr, " mm (ancho x fondo x alto)"));
echo(str("Cristal: ", cristal_ancho, " x ", cristal_largo, " mm"));

// ------------------------------------------------------------------ cuerpo
module perfil_lateral() {  // en el plano Y-Z
    yt = (alto_cuerpo - z_c0) + y_c0 - banda;
    polygon([[0, 0], [fondo, 0], [fondo, alto_cuerpo], [yt, alto_cuerpo], [y_c0 - banda, z_c0], [0, z_c0]]);
}
module ranura_cristal() {  // canal a 45° en la cara interior de un lateral (abierto por arriba para meter el cristal)
    L = (alto_cuerpo - z_c0 + 6) * sqrt(2);
    translate([0, y_c0, z_c0]) rotate([-45, 0, 0]) translate([0, -ranura / 2 - 0.3, 0]) cube([ranura_prof, ranura, L]);
}
module cuerpo() {
    difference() {
        union() {
            cube([ancho, fondo, base_gr]);                                       // base
            cube([ancho, y_c0 + 0.5, z_c0]);                                     // zócalo
            for (x = [0, ancho - lat]) translate([x, 0, 0]) rotate([90, 0, 90]) linear_extrude(lat) perfil_lateral();
            translate([0, fondo - pared_tras, 0]) cube([ancho, pared_tras, alto_cuerpo]);  // pared trasera
            for (p = pivotes) translate([p[0], p[1], alto_cuerpo - eps]) cylinder(d = 3, h = 3);  // pivotes para el techo
        }
        translate([lat - ranura_prof + eps, 0, 0]) ranura_cristal();
        translate([ancho - lat - eps, 0, 0]) ranura_cristal();
        for (p = imanes) translate([p[0], p[1], alto_cuerpo - iman_h]) cylinder(d = iman_d, h = iman_h + eps);
        // rebaje en la base para los pies de goma
        for (x = [12, ancho - 12], y = [12, fondo - 12]) translate([x, y, -eps]) cylinder(d = 12, h = 0.8);
        // nombre en el zócalo
        translate([ancho / 2, -eps + 0.6, z_c0 / 2]) rotate([90, 0, 0])
            linear_extrude(0.8) text("MRANALYZER", size = 6, halign = "center", valign = "center", font = "Liberation Sans:style=Bold", spacing = 1.25);
    }
}

// ------------------------------------------------------------------ techo
module techo() {
    y_p0 = techo_pared;                     // la pantalla, contra el frente
    y_p1 = y_p0 + pant_fondo + 2 * holgura;
    difference() {
        cube([ancho, fondo, techo_alto]);
        // hueco interior (pantalla + controladora), abierto por arriba (lo cierra la tapa)
        translate([lat, techo_pared, techo_suelo]) cube([in_ancho, fondo - techo_pared - pared_tras + 2, techo_alto]);
        // ventana: la zona activa de la pantalla (+0,5 mm por lado)
        translate([(ancho - act_ancho) / 2 - 0.5, y_c0 - 0.5, -eps]) cube([act_ancho + 1, act_fondo + 1, techo_suelo + 2 * eps]);
        // salida de cables por detrás (HDMI, USB y la webcam)
        translate([ancho / 2 - 40, fondo - pared_tras - 1, techo_suelo + 2]) cube([80, pared_tras + 2, techo_alto]);
        // imanes y agujeros de los pivotes (cara de abajo)
        for (p = imanes) translate([p[0], p[1], -eps]) cylinder(d = iman_d, h = iman_h + eps);
        for (p = pivotes) translate([p[0], p[1], -eps]) cylinder(d = 3.5, h = 3.6);
        // rebaje de la tapa
        translate([lat - 1.5, techo_pared - 1.5, techo_alto - tapa_gr]) cube([in_ancho + 3, fondo - techo_pared - pared_tras + 3, tapa_gr + eps]);
    }
    // tope trasero de la pantalla
    translate([lat, y_p1, techo_suelo]) cube([in_ancho, 2, 3]);
}
module tapa() {
    difference() {
        cube([in_ancho + 2.6, fondo - techo_pared - pared_tras + 2.6, tapa_gr]);
        // ranuras de ventilación de la controladora
        for (i = [0:7]) translate([in_ancho / 2 - 42 + i * 12, 30, -eps]) cube([4, 50, tapa_gr + 2 * eps]);
    }
}

// ------------------------------------------------------------------ montaje
module cristal() {
    color([0.55, 0.85, 1, 0.35])
        translate([(ancho - cristal_ancho) / 2, y_c0, z_c0]) rotate([-45, 0, 0]) translate([0, -cristal_gr / 2, 0]) cube([cristal_ancho, cristal_gr, cristal_largo]);
}
module pantalla() {
    translate([lat + holgura, techo_pared + holgura, alto_cuerpo + techo_suelo]) {
        color("black") cube([pant_ancho, pant_fondo, pant_grosor]);
        color([0.3, 0.7, 1]) translate([(pant_ancho - act_ancho) / 2, act_desp_y, -0.2]) cube([act_ancho, act_fondo, 0.3]);
    }
}

if (pieza == "cuerpo") cuerpo();
else if (pieza == "techo") techo();  // (tal cual: la ventana en la cama, abierto por arriba)
else if (pieza == "tapa") tapa();
else {
    color([0.15, 0.15, 0.16]) cuerpo();
    color([0.12, 0.12, 0.13]) translate([0, 0, alto_cuerpo]) techo();
    color([0.18, 0.18, 0.19]) translate([lat - 1.3, techo_pared - 1.3, alto_cuerpo + techo_alto - tapa_gr]) tapa();
    pantalla();
    cristal();
}
