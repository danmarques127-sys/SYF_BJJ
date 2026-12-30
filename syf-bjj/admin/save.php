<?php
// One function per tab: takes the form, checks it and returns the changed content.
declare(strict_types=1);

function text(array $row, string $key, int $max, string $required = ''): string
{
    $v = trim(str_replace("\r\n", "\n", is_string($row[$key] ?? '') ? $row[$key] ?? '' : ''));
    if ($required && $v === '') throw new InvalidArgumentException($required);
    if (!mb_check_encoding($v, 'UTF-8') || mb_strlen($v) > $max) throw new InvalidArgumentException("One of the texts is too long. The limit for that field is $max characters.");
    return $v;
}

function day(array $row, string $key, string $required = ''): string
{
    $v = text($row, $key, 10, $required);
    $d = $v ? DateTimeImmutable::createFromFormat('!Y-m-d', $v) : null;
    if ($v && (!$d || $d->format('Y-m-d') !== $v)) throw new InvalidArgumentException("$v is not a valid date.");
    return $v;
}

function web_link(array $row, string $key): string
{
    $v = text($row, $key, 500);
    if ($v && !valid_link($v)) throw new InvalidArgumentException("\"$v\" is not a link. Use an address that starts with https:// or a page of the site, like contact.html.");
    return $v;
}

/** Rows of a list, without the ones marked to remove and the ones left empty. */
function rows(string $name, string $main): array
{
    $rows = is_array($_POST[$name] ?? null) ? $_POST[$name] : [];
    return array_values(array_filter($rows, fn($r) => is_array($r) && empty($r['remove']) && array_filter($r, fn($v, $k) => !in_array($k, ['group', 'active', 'i'], true) && is_string($v) && trim($v) !== '', ARRAY_FILTER_USE_BOTH)));
}

/** The form carries a last field. If the server dropped part of a long form, nothing is saved. */
function check_whole_form(): void
{
    if (!isset($_POST['whole'])) throw new InvalidArgumentException('The form did not arrive complete, so nothing was saved.');
}

function save_notices(array $c): array
{
    $c['notices'] = array_map(function ($r) {
        $n = ['title' => text($r, 'title', 100, 'Every notice needs a title.'), 'text' => text($r, 'text', 1000, 'Every notice needs a text.'), 'link' => web_link($r, 'link'), 'button' => text($r, 'button', 40),
            'from' => day($r, 'from'), 'to' => day($r, 'to'), 'active' => !empty($r['active'])];
        if ($n['from'] && $n['to'] && $n['to'] < $n['from']) throw new InvalidArgumentException("\"{$n['title']}\": the last day comes before the first.");
        return $n;
    }, rows('notices', 'title'));
    return $c;
}

function save_schedule(array $c): array
{
    foreach (array_keys($c['schedule']) as $day) {
        $classes = array_map(function ($r) use ($day) {
            $k = ['start' => text($r, 'start', 5), 'end' => text($r, 'end', 5), 'name' => text($r, 'name', 80, "$day: every class needs a name."), 'groups' => array_values(array_intersect(array_keys(GROUPS), (array)($r['groups'] ?? [])))];
            foreach (['start', 'end'] as $t) if (!preg_match($t === 'end' ? '/^(([01]\d|2[0-3]):[0-5]\d)?$/' : '/^([01]\d|2[0-3]):[0-5]\d$/', $k[$t])) throw new InvalidArgumentException("$day, {$k['name']}: check the $t time.");
            if ($k['end'] && $k['end'] <= $k['start']) throw new InvalidArgumentException("$day, {$k['name']}: the class ends before it starts.");
            if (!$k['groups']) throw new InvalidArgumentException("$day, {$k['name']}: mark at least one group.");
            return $k;
        }, rows("schedule_$day", 'name'));
        usort($classes, fn($a, $b) => $a['start'] <=> $b['start']);
        $c['schedule'][$day] = $classes;
    }
    $c['private_days'] = array_values(array_intersect(array_keys($c['schedule']), (array)($_POST['private_days'] ?? [])));
    $c['schedule_updated'] = date('F Y');
    return $c;
}

function save_events(array $c): array
{
    $c['events'] = array_map(function ($r) {
        $e = ['title' => text($r, 'title', 100, 'Every event needs a title.'), 'date' => day($r, 'date', 'Every event needs a date.'), 'end' => day($r, 'end'), 'time' => text($r, 'time', 60), 'text' => text($r, 'text', 600), 'link' => web_link($r, 'link'), 'closed' => !empty($r['closed'])];
        if ($e['end'] && $e['end'] < $e['date']) throw new InvalidArgumentException("\"{$e['title']}\": the last day comes before the first.");
        return $e;
    }, rows('events', 'title'));
    usort($c['events'], fn($a, $b) => $a['date'] <=> $b['date']);
    return $c;
}

function save_prices(array $c): array
{
    $c['plans'] = array_map(function ($r) {
        $p = ['group' => text($r, 'group', 40) === 'Kids' ? 'Kids' : 'Adults', 'name' => text($r, 'name', 60, 'Every plan needs a name.'), 'price' => text($r, 'price', 8), 'text' => text($r, 'text', 200), 'top' => !empty($r['top'])];
        if (!preg_match('/^\d{1,5}(\.\d{1,2})?$/', $p['price'])) throw new InvalidArgumentException("\"{$p['name']}\": write the price as a number, like 150.");
        $p['price'] += 0;
        return $p;
    }, rows('plans', 'name'));
    usort($c['plans'], fn($a, $b) => $a['group'] <=> $b['group']);
    $c['other_prices'] = array_map(fn($r) => ['name' => text($r, 'name', 80, 'Every price needs a name.'), 'price' => text($r, 'price', 40), 'text' => text($r, 'text', 200)], rows('other_prices', 'name'));
    $discount = text($_POST, 'family_discount', 4);
    if (!preg_match('/^\d{0,4}$/', $discount)) throw new InvalidArgumentException('Write the family discount as a whole number.');
    $c['family_discount'] = (int)$discount;
    return $c;
}

function save_camp(array $c): array
{
    $c['camp'] = array_map(fn($r) => ['label' => text($r, 'label', 40, 'Every line needs a name.'), 'value' => text($r, 'value', 300)], rows('camp', 'label'));
    return $c;
}

function save_coaches(array $c): array
{
    $photos = $_FILES['coach_photo'] ?? null;
    $c['coaches'] = array_map(function ($r) use ($c, $photos) {
        $i = (string)($r['i'] ?? '');
        $old = in_array($r['photo'] ?? '', array_column($c['coaches'], 'photo'), true) && empty($r['no_photo']) ? $r['photo'] : '';
        $coach = ['name' => text($r, 'name', 80, 'Every coach needs a name.'), 'role' => text($r, 'role', 80), 'badge' => text($r, 'badge', 60), 'text' => text($r, 'text', 800), 'photo' => $old];
        if (($photos['error'][$i] ?? UPLOAD_ERR_NO_FILE) !== UPLOAD_ERR_NO_FILE) {
            $coach['photo'] = save_upload(['name' => $photos['name'][$i], 'error' => $photos['error'][$i], 'tmp_name' => $photos['tmp_name'][$i]])['src'];
        }
        return $coach;
    }, rows('coaches', 'name'));
    return $c;
}

function save_programs(array $c): array
{
    $old = array_column($c['programs'], 'slug');
    $pages = array_map(fn($f) => ['slug' => basename($f, '.php')], glob(__DIR__ . '/../*.php'));
    $list = [];
    foreach (rows('programs', 'name') as $r) {
        $p = ['slug' => in_array($r['slug'] ?? '', $old, true) ? $r['slug'] : '', 'name' => text($r, 'name', 40, 'Every program needs a name.'), 'card' => text($r, 'card', 160), 'title' => text($r, 'title', 100, 'Every program needs a page title.'),
            'lead' => text($r, 'lead', 250), 'desc' => text($r, 'desc', 200), 'text' => text($r, 'text', 5000), 'points' => text($r, 'points', 1000), 'link' => web_link($r, 'link'), 'group' => isset(GROUPS[$r['group'] ?? '']) ? $r['group'] : 'adults', 'faq' => text($r, 'faq', 5000)];
        $p['slug'] = $p['slug'] ?: new_slug($p['name'], [...$c['programs'], ...$list, ...$pages]);
        $list[] = $p;
    }
    $c['programs'] = $list;
    return $c;
}

function save_questions(array $c): array
{
    $c['questions'] = array_map(fn($r) => ['q' => text($r, 'q', 200, 'Every answer needs a question.'), 'a' => text($r, 'a', 1000, 'Every question needs an answer.')], rows('questions', 'q'));
    return $c;
}

function save_gallery(array $c): array
{
    $keep = [];
    foreach ($c['gallery'] as $g) {
        $r = $_POST['gallery'][$g['src']] ?? null;
        if (is_array($r) && !empty($r['remove'])) continue;
        if (is_array($r)) $g['caption'] = text($r, 'caption', 160);
        $keep[] = $g;
    }
    $c['gallery'] = $keep;
    return $c;
}

/** New photos, videos and YouTube links. Files that fail are reported and the others are kept. */
function add_media(array &$problems): array
{
    $new = [];
    $caption = text($_POST, 'caption', 160);
    $url = text($_POST, 'youtube', 300);
    if ($url && !preg_match('~^https?://(?:www\.|m\.)?(?:youtube\.com/(?:watch\?(?:.*&)?v=|shorts/|embed/|live/)|youtu\.be/)([\w-]{11})(?![\w-])~', $url, $m)) throw new InvalidArgumentException('That is not a YouTube video link.');
    if ($url) $new[] = ['type' => 'youtube', 'src' => $m[1], 'caption' => $caption];
    foreach ((array)($_FILES['files']['name'] ?? []) as $i => $name) {
        if ($_FILES['files']['error'][$i] === UPLOAD_ERR_NO_FILE) continue;
        try {
            $new[] = save_upload(['name' => $name, 'error' => $_FILES['files']['error'][$i], 'tmp_name' => $_FILES['files']['tmp_name'][$i]], true) + ['caption' => $caption];
        } catch (InvalidArgumentException $e) {
            $problems[] = $e->getMessage();
        }
    }
    if (!$new && !$problems) throw new InvalidArgumentException('Choose a file or paste a YouTube link.');
    return $new;
}

function read_post(): array
{
    $p = ['title' => text($_POST, 'title', 120, 'The post needs a title.'), 'summary' => text($_POST, 'summary', 200, 'The post needs a summary.'), 'date' => day($_POST, 'date', 'The post needs a date.'),
        'body' => text($_POST, 'body', 50000, 'The post needs a text.'), 'status' => ($_POST['status'] ?? '') === 'published' ? 'published' : 'draft'];
    return $p;
}

/** Web address of a new post, from its title. It never changes afterwards, so shared links keep working. */
function new_slug(string $title, array $posts): string
{
    $plain = function_exists('iconv') ? (iconv('UTF-8', 'ASCII//TRANSLIT//IGNORE', $title) ?: $title) : $title;
    $slug = trim(substr(trim(preg_replace('/[^a-z0-9]+/', '-', preg_replace("/['`^~\"]/", '', strtolower($plain))), '-'), 0, 70), '-') ?: 'post';
    $taken = [...array_column($posts, 'slug'), 'index', 'post'];
    for ($n = 1, $try = $slug; in_array($try, $taken, true); $try = $slug . '-' . ++$n);
    return $try;
}
