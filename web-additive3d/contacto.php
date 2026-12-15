<?php
/**
 * Formulario de contacto de la web → correo a info@3dd.es
 *
 * Funciona en Hostinger con la función mail() de PHP. Para que los correos no acaben en spam,
 * el remitente (REMITENTE) debe ser un buzón que exista en el dominio 3dd.es (créalo en hPanel →
 * Correos si no existe). La respuesta irá a quien escribió gracias a la cabecera Reply-To.
 *
 * Protecciones: solo POST, campo trampa para robots, tiempo mínimo de relleno, límite de envíos
 * por IP, validación de todos los campos y bloqueo de inyección de cabeceras.
 */

const DESTINO      = 'info@3dd.es';
const REMITENTE    = 'web@3dd.es';           // buzón del dominio que envía el aviso
const MAX_POR_HORA = 5;                      // envíos por IP y hora
const MIN_SEGUNDOS = 3;                      // un humano tarda más que esto en rellenar el formulario

header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');
header('Cache-Control: no-store');

function responder(int $codigo, array $datos): void {
    http_response_code($codigo);
    echo json_encode($datos, JSON_UNESCAPED_UNICODE);
    exit;
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
    header('Allow: POST');
    responder(405, ['ok' => false, 'error' => 'Método no permitido.']);
}

// Solo aceptamos envíos desde la propia web
// (se compara solo el nombre de dominio, sin puerto ni "www.")
$soloHost = fn(string $h): string => preg_replace('/^www\./', '', strtolower(explode(':', $h)[0]));
$origen = $_SERVER['HTTP_ORIGIN'] ?? '';
$host   = $_SERVER['HTTP_HOST'] ?? '';
if ($origen !== '' && $soloHost((string)parse_url($origen, PHP_URL_HOST)) !== $soloHost($host)) {
    responder(403, ['ok' => false, 'error' => 'Origen no permitido.']);
}

$campo = fn(string $n): string => trim((string)($_POST[$n] ?? ''));
$limpia = fn(string $s): string => trim(preg_replace('/[\r\n\t]+/', ' ', $s));   // evita inyección de cabeceras

// Robots: el campo trampa debe llegar vacío y el formulario no puede rellenarse en un instante.
// Se responde "ok" para no darles pistas, pero no se envía nada.
$tiempo = (int)$campo('t');
if ($campo('web') !== '' || ($tiempo > 0 && (time() * 1000 - $tiempo) < MIN_SEGUNDOS * 1000)) {
    responder(200, ['ok' => true]);
}

$nombre  = mb_substr($limpia($campo('nombre')), 0, 120);
$email   = mb_substr($limpia($campo('email')), 0, 190);
$asunto  = mb_substr($limpia($campo('asunto')), 0, 150);
$mensaje = mb_substr(str_replace("\r\n", "\n", $campo('mensaje')), 0, 5000);
$acepto  = $campo('acepto') === '1';

if (!filter_var($email, FILTER_VALIDATE_EMAIL)) responder(422, ['ok' => false, 'error' => 'El correo electrónico no es válido.']);
if (mb_strlen($asunto) < 3)                    responder(422, ['ok' => false, 'error' => 'Falta el asunto.']);
if (mb_strlen($mensaje) < 10)                  responder(422, ['ok' => false, 'error' => 'El mensaje es demasiado corto.']);
if (!$acepto)                                  responder(422, ['ok' => false, 'error' => 'Debes aceptar la política de privacidad.']);

// Límite de envíos por IP (se guarda solo un resumen cifrado de la IP, no la IP)
$ip = $_SERVER['REMOTE_ADDR'] ?? '0';
$registro = sys_get_temp_dir() . '/contacto3dd_' . hash('sha256', $ip . __FILE__) . '.json';
$envios = is_file($registro) ? (json_decode((string)file_get_contents($registro), true) ?: []) : [];
$envios = array_values(array_filter($envios, fn($t) => $t > time() - 3600));
if (count($envios) >= MAX_POR_HORA) {
    responder(429, ['ok' => false, 'error' => 'Has enviado varios mensajes seguidos. Espera un rato o escríbenos a info@3dd.es.']);
}

$cuerpo = "Nuevo mensaje desde el formulario de 3dd.es\n"
        . str_repeat('-', 48) . "\n"
        . "Nombre:  " . ($nombre !== '' ? $nombre : '(no indicado)') . "\n"
        . "Correo:  $email\n"
        . "Asunto:  $asunto\n"
        . "Fecha:   " . date('d/m/Y H:i') . "\n"
        . "Consentimiento de privacidad: sí\n"
        . str_repeat('-', 48) . "\n\n"
        . $mensaje . "\n";

$cabeceras = implode("\r\n", [
    'From: ' . mb_encode_mimeheader('Web Additive 3D', 'UTF-8') . ' <' . REMITENTE . '>',
    'Reply-To: ' . ($nombre !== '' ? mb_encode_mimeheader($nombre, 'UTF-8') . ' ' : '') . "<$email>",
    'MIME-Version: 1.0',
    'Content-Type: text/plain; charset=UTF-8',
    'Content-Transfer-Encoding: 8bit',
    'X-Mailer: 3dd.es',
]);

$ok = mail(DESTINO, mb_encode_mimeheader("[Web] $asunto", 'UTF-8'), $cuerpo, $cabeceras, '-f' . REMITENTE);

if (!$ok) {
    responder(500, ['ok' => false, 'error' => 'El servidor de correo no ha aceptado el mensaje.']);
}

$envios[] = time();
@file_put_contents($registro, json_encode($envios), LOCK_EX);
responder(200, ['ok' => true]);
