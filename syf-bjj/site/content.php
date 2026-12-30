<?php
// The academy's content: one JSON file. Shared by the public pages and the panel.
declare(strict_types=1);
date_default_timezone_set('America/New_York');

const STORAGE = __DIR__ . '/../admin/storage';
const UPLOADS = __DIR__ . '/../admin/uploads';
const GROUPS = ['adults' => 'Adults', 'women' => 'Women', 'kids' => 'Kids', 'nogi' => 'No-Gi', 'strength' => 'Strength'];

function h(string $s): string
{
    return htmlspecialchars($s, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

function today(): string
{
    return date('Y-m-d');
}

/** content.json is created by the first save in the panel. Until then the site shows default.json. */
function content(): array
{
    $file = is_file(STORAGE . '/content.json') ? '/content.json' : '/default.json';
    return json_decode(file_get_contents(STORAGE . $file), true, 32, JSON_THROW_ON_ERROR);
}

/** Changes the content under a lock and swaps the file in one step, so a visitor never reads half of it. */
function update_content(callable $change): void
{
    $lock = fopen(STORAGE . '/lock', 'c');
    if (!$lock || !flock($lock, LOCK_EX)) throw new RuntimeException('Could not save: the storage folder is not writable.');
    $json = json_encode($change(content()), JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE | JSON_THROW_ON_ERROR);
    $file = STORAGE . '/content.json';
    if (is_file($file)) copy($file, STORAGE . '/content-previous.json');
    if (file_put_contents("$file.new", $json) !== strlen($json) || !rename("$file.new", $file)) throw new RuntimeException('Could not save. Is the disk full?');
    flock($lock, LOCK_UN);
}

/** A full web address or a page of this site, such as contact.html. */
function valid_link(string $s): bool
{
    return (bool)preg_match('~^(https?://[^\s"<>]+|(blog/)?[a-z0-9-]+\.html(#[\w-]+)?)$~i', $s);
}
