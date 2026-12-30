<?php
// Sign-in, form protection and uploads of the panel.
declare(strict_types=1);
require_once __DIR__ . '/../site/content.php';

// User name and password hash live one folder above the public site, never in Git. See SETUP.md.
define('ACCOUNT_FILE', getenv('SYF_ADMIN_FILE') ?: dirname(__DIR__, 2) . '/syf-admin.php');

header('Cache-Control: no-store, private');
header('X-Robots-Tag: noindex, nofollow');
header('X-Frame-Options: DENY');

$https = ($_SERVER['HTTPS'] ?? 'off') !== 'off' || ($_SERVER['HTTP_X_FORWARDED_PROTO'] ?? '') === 'https';
session_name('syf_admin');
session_set_cookie_params(['httponly' => true, 'secure' => $https, 'samesite' => 'Strict', 'path' => dirname($_SERVER['SCRIPT_NAME'])]);
ini_set('session.use_strict_mode', '1');
session_start();
$_SESSION['csrf'] ??= bin2hex(random_bytes(24));

function account(): ?array
{
    $a = is_file(ACCOUNT_FILE) ? require ACCOUNT_FILE : null;
    return is_array($a) && isset($a['user'], $a['hash']) ? $a : null;
}

/** Signed in, and the password has not changed since. */
function signed_in(): bool
{
    $a = account();
    return $a && hash_equals(md5($a['hash']), $_SESSION['admin'] ?? '');
}

function csrf_field(): string
{
    return '<input type="hidden" name="csrf" value="' . $_SESSION['csrf'] . '">';
}

function check_csrf(): void
{
    if (!hash_equals($_SESSION['csrf'], (string)($_POST['csrf'] ?? ''))) {
        http_response_code(403);
        exit('This page expired. <a href="index.php">Go back</a> and try again. If you were sending files, they may be larger than this server accepts.');
    }
}

/** Five wrong passwords from one address block it for 15 minutes. */
function attempts(?bool $ok = null): int
{
    $f = fopen(STORAGE . '/login.json', 'c+');
    if (!$f || !flock($f, LOCK_EX)) throw new RuntimeException('The storage folder is not writable.');
    $all = array_map(fn($times) => array_values(array_filter($times, fn($t) => $t > time() - 900)), json_decode(stream_get_contents($f) ?: '[]', true) ?: []);
    $ip = hash('sha256', $_SERVER['REMOTE_ADDR'] ?? '');
    if ($ok === false) $all[$ip][] = time();
    if ($ok === true) unset($all[$ip]);
    ftruncate($f, 0);
    rewind($f);
    fwrite($f, json_encode(array_filter($all)));
    fclose($f);
    return count($all[$ip] ?? []);
}

/** Saves one uploaded file under a random name. Photos are turned upright, reduced and lose their GPS data. */
function save_upload(array $file, bool $video = false): array
{
    $name = (string)$file['name'];
    if (in_array($file['error'], [UPLOAD_ERR_INI_SIZE, UPLOAD_ERR_FORM_SIZE], true)) throw new InvalidArgumentException("$name is larger than this server accepts (" . ini_get('upload_max_filesize') . ').');
    if ($file['error'] !== UPLOAD_ERR_OK || !is_uploaded_file($file['tmp_name'])) throw new InvalidArgumentException("$name did not arrive complete. Try again.");
    $mime = (new finfo(FILEINFO_MIME_TYPE))->file($file['tmp_name']);
    $id = bin2hex(random_bytes(12));
    // iPhones send H.264 video in a .mov container, which browsers play when it is served as mp4.
    $videos = ['video/mp4' => 'mp4', 'video/quicktime' => 'mp4', 'video/webm' => 'webm'];
    if ($video && isset($videos[$mime])) {
        $src = "$id.$videos[$mime]";
        if (!move_uploaded_file($file['tmp_name'], UPLOADS . "/$src")) throw new RuntimeException('The uploads folder is not writable.');
        return ['type' => 'video', 'src' => $src];
    }
    if (!in_array($mime, ['image/jpeg', 'image/png', 'image/webp'], true)) throw new InvalidArgumentException("$name: use JPG, PNG or WebP photos" . ($video ? ', or MP4 and WebM videos' : '') . '.');
    if (!function_exists('imagewebp')) throw new InvalidArgumentException('This server cannot process photos: turn on the PHP extension GD. See SETUP.md.');
    [$w, $h] = getimagesize($file['tmp_name']) ?: [0, 0];
    if (!$w || $w * $h > 50_000_000) throw new InvalidArgumentException("$name is damaged or too large. Use a photo up to 50 megapixels.");
    ini_set('memory_limit', '512M');
    $img = imagecreatefromstring(file_get_contents($file['tmp_name']));
    if (!$img) throw new InvalidArgumentException("$name could not be read.");
    if ($w > 1600 || $h > 1600) {
        $scale = 1600 / max($w, $h);
        $img = imagescale($img, max(1, (int)round($w * $scale)), max(1, (int)round($h * $scale)));
    }
    $turn = [3 => 180, 6 => -90, 8 => 90][$mime === 'image/jpeg' && function_exists('exif_read_data') ? (@exif_read_data($file['tmp_name'])['Orientation'] ?? 1) : 1] ?? 0;
    if ($turn) $img = imagerotate($img, $turn, 0);
    imagepalettetotruecolor($img);
    imagesavealpha($img, true);
    if (!imagewebp($img, UPLOADS . "/$id.webp", 82)) throw new RuntimeException('The uploads folder is not writable.');
    return ['type' => 'image', 'src' => "$id.webp", 'width' => imagesx($img), 'height' => imagesy($img)];
}

function delete_upload(string $src): void
{
    if (preg_match('/^[a-f0-9]{24}\.(webp|mp4|webm)$/', $src) && is_file(UPLOADS . "/$src")) unlink(UPLOADS . "/$src");
}

function page_top(string $title): void
{
    echo '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>' . h($title)
        . ' | SYF panel</title><link rel="icon" type="image/png" href="../assets/brand/icon-32.png"><link rel="stylesheet" href="admin.css?v=1"></head><body>';
}
