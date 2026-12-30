<?php
// Public side of the panel: reads the content and turns it into HTML. Every generated page includes this file.
// $pre is the path back to the site root ("" or "../" or "/"), set by the page before including it.
declare(strict_types=1);
require_once __DIR__ . '/content.php';
header('Cache-Control: no-cache');
header('Expires: 0');
$content = content();
$pre ??= '';

function icon_arrow(): string
{
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M5 12h14M13 6l6 6-6 6"/></svg>';
}

/** Address typed in the panel: a full https link or a page of this site. */
function link_to(string $to): string
{
    global $pre;
    return h(preg_match('~^https?://~', $to) ? $to : $pre . $to);
}

function blank(string $to): string
{
    return preg_match('~^https?://~', $to) ? ' target="_blank" rel="noopener"' : '';
}

function clock(string $t): string
{
    [$hour, $min] = array_map('intval', explode(':', $t));
    return (($hour + 11) % 12 + 1) . ($min ? sprintf(':%02d', $min) : '') . ($hour < 12 ? ' am' : ' pm');
}

function span(string $a, string $b): string
{
    if ($b === '') return clock($a);  // the end time is optional
    [$a, $b] = [clock($a), clock($b)];
    return (substr($a, -2) === substr($b, -2) ? substr($a, 0, -3) : $a) . '–' . $b;
}

function nice_date(string $iso): string
{
    return (new DateTimeImmutable($iso))->format('F j, Y');
}

/** All classes are in the HTML. site.js adds the filters, the day tabs on phones and the mark on today. */
function timetable(string $only = ''): string
{
    global $content;
    $days = '';
    foreach ($content['schedule'] as $day => $classes) {
        $rows = '';
        foreach ($classes as $c) {
            if ($only && !in_array($only, $c['groups'], true)) continue;
            $rows .= '<li class="slot slot--' . h($c['groups'][0]) . '" data-groups="' . h(implode(' ', $c['groups'])) . '"><span class="slot-time">' . span($c['start'], $c['end']) . '</span><span class="slot-name">' . h($c['name']) . '</span></li>';
        }
        $rows = $rows ?: '<li class="slot slot--note">' . ($only ? 'No class in this program' : 'No classes') . '</li>';
        if (!$only && in_array($day, $content['private_days'], true)) $rows .= '<li class="slot slot--note">Private lessons available</li>';
        $days .= "<section class=\"day\" data-day=\"$day\" aria-label=\"$day\"><h3>$day</h3><ul>$rows</ul></section>";
    }
    $filters = '';
    if (!$only) {
        foreach (['all' => 'All'] + GROUPS as $k => $n) $filters .= "<button type=\"button\" data-filter=\"$k\" aria-pressed=\"" . ($k === 'all' ? 'true' : 'false') . "\">$n</button>";
        $filters = "<div class=\"filters\" role=\"group\" aria-label=\"Show classes for\" hidden>$filters</div>";
    }
    return "<div class=\"timetable\">$filters<div class=\"days\">$days</div></div>";
}

/** Read by site.js for the home page panel and the events calendar. */
function calendar_data(): string
{
    global $content;
    $week = array_map(fn($day) => array_map(fn($c) => [$c['start'], span($c['start'], $c['end']), $c['name']], $day), $content['schedule']);
    return '<script type="application/json" id="calendar-data">' . json_encode(['week' => $week, 'events' => $content['events']], JSON_HEX_TAG | JSON_UNESCAPED_UNICODE) . '</script>';
}

function upcoming(): array
{
    global $content;
    return array_values(array_filter($content['events'], fn($e) => ($e['end'] ?: $e['date']) >= today()));
}

function event_list(string $instagram): string
{
    $cards = '';
    foreach (upcoming() as $e) {
        $cards .= '<li class="event"><time datetime="' . $e['date'] . '">' . nice_date($e['date']) . ($e['end'] ? ' to ' . nice_date($e['end']) : '') . '</time><div><h3>' . h($e['title']) . '</h3><p>'
            . ($e['time'] ? h($e['time']) . '. ' : '') . h($e['text']) . '</p>' . ($e['link'] ? '<a class="text-link" href="' . link_to($e['link']) . '"' . blank($e['link']) . '>Details</a>' : '') . '</div></li>';
    }
    return $cards ? "<ul class=\"events\">$cards</ul>" : '<div class="empty"><h3>No dated events announced yet</h3><p>Seminars, belt promotions and competitions show up here as soon as the academy confirms them. Until then, news goes out first on <a href="'
        . h($instagram) . '" target="_blank" rel="noopener">Instagram</a>.</p></div>';
}

function plans(): string
{
    global $content;
    $groups = [];
    foreach ($content['plans'] as $p) {
        $groups[$p['group']] = ($groups[$p['group']] ?? '') . '<div class="plan' . ($p['top'] ? ' plan--top' : '') . '"><h4>' . h($p['name']) . '</h4><p class="price">$' . number_format((float)$p['price'], fmod((float)$p['price'], 1) ? 2 : 0) . '<small> / month</small></p><p>' . h($p['text']) . '</p></div>';
    }
    $out = '';
    foreach ($groups as $name => $cards) $out .= '<div class="plan-group"><h3>' . h((string)$name) . "</h3>$cards</div>";
    return "<div class=\"plans\">$out</div>";
}

function family_note(): string
{
    global $content;
    return $content['family_discount'] ? "Families save \${$content['family_discount']} per member each month." : '';
}

function other_prices(): string
{
    global $content;
    return implode('', array_map(fn($p) => '<tr><th scope="row">' . h($p['name']) . '</th><td>' . h($p['price'] ?: 'Ask us') . '</td><td>' . h($p['text']) . '</td></tr>', $content['other_prices']));
}

function camp_facts(): string
{
    global $content;
    return implode('', array_map(fn($r) => '<div><dt>' . h($r['label']) . '</dt><dd' . ($r['value'] ? '>' . h($r['value']) : ' class="tba">To be announced') . '</dd></div>', $content['camp']));
}

function camp_waiting(): string
{
    global $content;
    return in_array('', array_column($content['camp'], 'value'), true) ? '<p>Some details of the next camp are not confirmed yet. Leave your contact and we will tell you when they are out.</p>' : '';
}

function gallery(int $limit = 0): string
{
    global $content, $pre;
    $out = '';
    foreach ($limit ? array_slice($content['gallery'], 0, $limit) : $content['gallery'] as $g) {
        $src = h($pre . 'admin/uploads/' . $g['src']);
        $media = match ($g['type']) {
            'image' => "<a href=\"$src\"><img src=\"$src\" width=\"{$g['width']}\" height=\"{$g['height']}\" alt=\"" . h($g['caption'] ?: 'Photo from the academy') . '" loading="lazy" decoding="async"></a>',
            'video' => "<video src=\"$src\" controls preload=\"metadata\" playsinline aria-label=\"" . h($g['caption'] ?: 'Video from the academy') . '"></video>',
            'youtube' => '<iframe src="https://www.youtube-nocookie.com/embed/' . h($g['src']) . '" title="' . h($g['caption'] ?: 'Video from the academy') . '" loading="lazy" allow="encrypted-media; picture-in-picture; fullscreen"></iframe>',
        };
        $out .= "<figure>$media" . ($g['caption'] ? '<figcaption>' . h($g['caption']) . '</figcaption>' : '') . '</figure>';
    }
    return $out ? "<div class=\"gallery\">$out</div>" : '';
}

function posts(): array
{
    global $content;
    $posts = array_filter($content['posts'], fn($p) => $p['status'] === 'published' && $p['date'] <= today());
    usort($posts, fn($a, $b) => $b['date'] <=> $a['date']);
    return $posts;
}

function post_cards(int $limit = 0, string $skip = ''): string
{
    global $pre;
    $posts = array_values(array_filter(posts(), fn($p) => $p['slug'] !== $skip));
    $out = '';
    foreach ($limit ? array_slice($posts, 0, $limit) : $posts as $p) {
        $out .= '<article class="post-card">' . ($p['image'] ? '<img src="' . h($pre . 'admin/uploads/' . $p['image']) . '" alt="" loading="lazy" decoding="async">' : '')
            . "<time datetime=\"{$p['date']}\">" . nice_date($p['date']) . "</time><h3><a href=\"{$pre}blog/{$p['slug']}.html\">" . h($p['title']) . '</a></h3><p>' . h($p['summary']) . '</p></article>';
    }
    return $out ? "<div class=\"posts\">$out</div>" : '<p>No posts yet.</p>';
}

/** The pop-up. site.js opens it once per visitor, and again only after the academy edits it. */
function notices(): string
{
    global $content;
    $on = array_filter($content['notices'], fn($n) => $n['active'] && (!$n['from'] || $n['from'] <= today()) && (!$n['to'] || $n['to'] >= today()));
    if (!$on) return '';
    $body = '';
    foreach ($on as $n) {
        $body .= '<h2>' . h($n['title']) . '</h2><p>' . nl2br(h($n['text']), false) . '</p>'
            . ($n['link'] ? '<p><a class="btn" href="' . link_to($n['link']) . '"' . blank($n['link']) . '>' . h($n['button'] ?: 'Learn more') . '</a></p>' : '');
    }
    return '<dialog class="notice" id="notice" aria-label="Notice from the academy" data-key="' . substr(md5($body), 0, 12) . "\">$body<form method=\"dialog\"><button class=\"notice-close\">Close</button></form></dialog>";
}

/** Bold, italic and links. Everything else in an article is shown as plain text, never as HTML. */
function inline_md(string $s): string
{
    $s = preg_replace('/\*\*(.+?)\*\*/u', '<strong>$1</strong>', h($s));
    $s = preg_replace('/(?<![\w*])\*([^*]+)\*(?![\w*])/u', '<em>$1</em>', $s);
    return preg_replace_callback('/\[([^\]]+)\]\(([^)\s]+)\)/u', fn($m) => valid_link(html_entity_decode($m[2], ENT_QUOTES)) ? '<a href="' . link_to(html_entity_decode($m[2], ENT_QUOTES)) . '"' . blank($m[2]) . ">$m[1]</a>" : $m[1], $s);
}

/** The part of Markdown an article needs: headings, paragraphs, lists and tables. */
function markdown(string $text): string
{
    $out = '';
    $kind = '';
    $buf = [];
    $flush = function () use (&$out, &$kind, &$buf) {
        if ($kind === 'p') $out .= '<p>' . inline_md(implode(' ', $buf)) . '</p>';
        elseif ($kind === 'ul' || $kind === 'ol') $out .= "<$kind>" . implode('', array_map(fn($x) => '<li>' . inline_md($x) . '</li>', $buf)) . "</$kind>";
        elseif ($kind === 'table') {
            $rows = array_values(array_filter($buf, fn($r) => !preg_match('/^[|:\s-]*-[|:\s-]*$/', $r)));
            $cells = fn($r, $tag) => '<tr>' . implode('', array_map(fn($c) => "<$tag>" . inline_md(trim($c)) . "</$tag>", explode('|', preg_replace('/^\||\|$/', '', $r)))) . '</tr>';
            if ($rows) $out .= '<div class="table-wrap"><table><thead>' . $cells($rows[0], 'th') . '</thead><tbody>' . implode('', array_map(fn($r) => $cells($r, 'td'), array_slice($rows, 1))) . '</tbody></table></div>';
        }
        $kind = '';
        $buf = [];
    };
    $add = function (string $new, string $value) use (&$kind, &$buf, $flush) {
        if ($kind !== $new) $flush();
        $kind = $new;
        $buf[] = $value;
    };
    foreach (preg_split('/\R/u', $text) as $line) {
        $line = trim($line);
        if (preg_match('/^(#{1,4})\s+(.+)$/u', $line, $m)) {
            $flush();
            $l = max(2, strlen($m[1]));
            $out .= "<h$l>" . inline_md($m[2]) . "</h$l>";
        } elseif (preg_match('/^(?:[-*+]|(\d+)[.)])\s+(.+)$/u', $line, $m)) $add($m[1] !== '' ? 'ol' : 'ul', $m[2]);
        elseif (str_starts_with($line, '|')) $add('table', $line);
        elseif ($line !== '') $add('p', $line);
        elseif ($kind !== 'ul' && $kind !== 'ol') $flush();  // a blank line between items does not end a list
    }
    $flush();
    return $out;
}

function json_ld(array $data): string
{
    return '<script type="application/ld+json">' . json_encode(['@context' => 'https://schema.org'] + $data, JSON_HEX_TAG | JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE) . '</script>';
}

function events_ld(string $base): string
{
    $events = array_map(fn($e) => ['@type' => 'SportsEvent', 'name' => $e['title'], 'description' => $e['text'], 'startDate' => $e['date'], 'endDate' => $e['end'] ?: $e['date'], 'location' => ['@id' => "$base#academy"], 'organizer' => ['@id' => "$base#academy"]], array_values(array_filter(upcoming(), fn($e) => !$e['closed'])));
    return $events ? json_ld(['@graph' => $events]) : '';
}

function post_ld(array $p, string $base): string
{
    return json_ld(['@type' => 'BlogPosting', 'headline' => $p['title'], 'description' => $p['summary'], 'datePublished' => $p['date'], 'image' => $base . ($p['image'] ? 'admin/uploads/' . $p['image'] : 'assets/brand/og.jpg'),
        'author' => ['@type' => 'Organization', 'name' => 'Submit Your Friend Academy', 'url' => $base], 'mainEntityOfPage' => "{$base}blog/{$p['slug']}.html"]);
}

function coaches(): string
{
    global $content, $pre;
    return '<div class="coaches">' . implode('', array_map(fn($c) => '<article class="coach">' . ($c['photo'] ? '<img src="' . h($pre . 'admin/uploads/' . $c['photo']) . '" alt="' . h($c['name']) . '" loading="lazy" decoding="async">' : '')
        . ($c['badge'] ? '<p class="belt">' . h($c['badge']) . '</p>' : '') . '<h3>' . h($c['name']) . '</h3><p class="role">' . h($c['role']) . '</p><p>' . nl2br(h($c['text']), false) . '</p></article>', $content['coaches'])) . '</div>';
}

function program_cards(): string
{
    global $content, $pre;
    return '<div class="programs">' . implode('', array_map(fn($p) => "<a class=\"program\" href=\"$pre{$p['slug']}.html\"><h3>" . h($p['name']) . '</h3><p>' . h($p['card']) . '</p><span>See the program ' . icon_arrow() . '</span></a>', $content['programs'])) . '</div>';
}

/** Program links of the menu and the footer. */
function program_links(): string
{
    global $content, $pre;
    $here = $GLOBALS['program']['slug'] ?? '';
    return implode('', array_map(fn($p) => "<li><a href=\"$pre{$p['slug']}.html\"" . ($p['slug'] === $here ? ' aria-current="page"' : '') . '>' . h($p['name']) . '</a></li>', $content['programs']));
}

function program_options(): string
{
    global $content;
    return implode('', array_map(fn($p) => '<option>' . h($p['name']) . '</option>', $content['programs']));
}

function bullets(string $lines): string
{
    $check = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="m5 12.5 4.5 4.5L19 7.5"/></svg>';
    return '<ul class="check-list">' . implode('', array_map(fn($t) => "<li>$check<span>" . h(trim($t)) . '</span></li>', array_filter(explode("\n", $lines), 'trim'))) . '</ul>';
}

/** "Question", then the answer on the next lines, with an empty line between questions. */
function read_faq(string $text): array
{
    $items = [];
    foreach (preg_split('/\n\s*\n/', trim($text)) as $block) {
        [$q, $a] = explode("\n", trim($block), 2) + ['', ''];
        if ($q && $a) $items[] = ['q' => trim($q), 'a' => trim($a)];
    }
    return $items;
}

function faq(array $items): string
{
    $plus = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true" focusable="false"><path d="M12 5v14M5 12h14"/></svg>';
    if (!$items) return '';
    return '<div class="faq">' . implode('', array_map(fn($i) => '<details><summary>' . h($i['q']) . $plus . '</summary><p>' . h($i['a']) . '</p></details>', $items)) . '</div>'
        . json_ld(['@type' => 'FAQPage', 'mainEntity' => array_map(fn($i) => ['@type' => 'Question', 'name' => $i['q'], 'acceptedAnswer' => ['@type' => 'Answer', 'text' => $i['a']]], $items)]);
}

/** The program or post whose address was asked for. Anything else is a 404. */
function find_or_404(array $list): array
{
    foreach ($list as $item) if ($item['slug'] === ($_GET['slug'] ?? '')) return $item;
    http_response_code(404);
    $GLOBALS['pre'] = '/';
    require __DIR__ . '/../404.php';
    exit;
}
