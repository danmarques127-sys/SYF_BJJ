<?php
declare(strict_types=1);
require __DIR__ . '/bootstrap.php';
require __DIR__ . '/save.php';
if (!signed_in()) {
    header('Location: login.php', true, 303);
    exit;
}

const TABS = ['notices' => 'Notices', 'schedule' => 'Schedule', 'events' => 'Events', 'prices' => 'Prices', 'gallery' => 'Gallery', 'blog' => 'Blog', 'coaches' => 'Coaches', 'programs' => 'Programs', 'questions' => 'Questions', 'camp' => 'Summer camp', 'password' => 'Password'];
const VIEW = ['notices' => 'index.html', 'schedule' => 'schedule.html', 'events' => 'events.html', 'prices' => 'pricing.html', 'gallery' => 'gallery.html', 'blog' => 'blog/index.html', 'coaches' => 'about.html', 'programs' => 'programs.html', 'questions' => 'contact.html', 'camp' => 'summer-camp.html', 'password' => 'index.html'];
$tab = isset(TABS[$_GET['tab'] ?? '']) ? $_GET['tab'] : 'notices';
$error = '';
$draft = null;  // what was typed, shown again when it could not be saved

/** Files that the content no longer uses are deleted. */
function files_in(array $c): array
{
    preg_match_all('/"([a-f0-9]{24}\.(?:webp|mp4|webm))"/', json_encode($c), $m);
    return $m[1];
}

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    // A request larger than post_max_size arrives empty.
    if (!$_POST && (int)($_SERVER['CONTENT_LENGTH'] ?? 0) > 0) $error = 'The files are larger than this server accepts in one go (' . ini_get('post_max_size') . '). Send fewer files, or put the video on YouTube and paste its link.';
    else {
        check_csrf();
        $action = (string)($_POST['action'] ?? '');
        $problems = [];
        $new = [];
        try {
            if ($tab === 'password') {
                $a = account();
                $next = (string)($_POST['new'] ?? '');
                if (attempts() >= 5) throw new InvalidArgumentException('Too many attempts. Wait 15 minutes.');
                if (!password_verify((string)($_POST['current'] ?? ''), $a['hash'])) {
                    attempts(false);
                    throw new InvalidArgumentException('The current password is not right.');
                }
                if (mb_strlen($next) < 12) throw new InvalidArgumentException('Use at least 12 characters.');
                if ($next !== ($_POST['again'] ?? '')) throw new InvalidArgumentException('The two new passwords are different.');
                $a['hash'] = password_hash($next, PASSWORD_DEFAULT);
                if (!@file_put_contents(ACCOUNT_FILE, "<?php\nreturn " . var_export($a, true) . ";\n", LOCK_EX)) throw new RuntimeException('The account file is not writable. See SETUP.md.');
                if (function_exists('opcache_invalidate')) opcache_invalidate(ACCOUNT_FILE, true);
                $_SESSION['admin'] = md5($a['hash']);
            } else {
                if ($tab === 'gallery' && $action === 'add') $new = add_media($problems);
                else check_whole_form();
                update_content(function (array $c) use ($tab, $action, &$new) {
                    $before = files_in($c);
                    if ($tab === 'gallery' && $action === 'add') $c['gallery'] = [...$new, ...$c['gallery']];
                    elseif ($tab === 'blog') {
                        $slug = (string)($_POST['slug'] ?? '');
                        $at = array_search($slug, array_column($c['posts'], 'slug'), true);
                        if ($slug !== '' && $at === false) throw new InvalidArgumentException('This post no longer exists.');
                        if ($action === 'delete' && $at === false) throw new InvalidArgumentException('This post no longer exists.');
                        if ($action === 'delete') array_splice($c['posts'], $at, 1);
                        else {
                            $p = read_post() + ['slug' => $slug, 'image' => $at !== false && empty($_POST['no_image']) ? $c['posts'][$at]['image'] : ''];
                            if (($_FILES['image']['error'] ?? UPLOAD_ERR_NO_FILE) !== UPLOAD_ERR_NO_FILE) $p['image'] = save_upload($_FILES['image'])['src'];
                            if ($at === false) $c['posts'][] = ['slug' => new_slug($p['title'], $c['posts'])] + $p;
                            else $c['posts'][$at] = $p;
                        }
                    } else $c = ('save_' . $tab)($c);
                    $GLOBALS['unused'] = array_diff($before, files_in($c));
                    return $c;
                });
                array_map('delete_upload', $unused);
            }
            if ($problems) $_SESSION['problems'] = $problems;
            header("Location: index.php?tab=$tab&saved=1", true, 303);
            exit;
        } catch (InvalidArgumentException | RuntimeException $e) {
            foreach ($new as $g) delete_upload($g['src']);
            $error = $e->getMessage() . ' Nothing was saved.';
            $draft = $_POST;
        }
    }
}
$c = content();
$problems = $_SESSION['problems'] ?? [];
unset($_SESSION['problems']);

// ---------- form pieces ----------
function v(array $r, string $k): string
{
    return is_scalar($r[$k] ?? '') ? (string)($r[$k] ?? '') : '';
}

function input(string $name, string $label, string $value, string $type = 'text', string $more = ''): string
{
    return "<label class=\"f f--$type\">$label<input type=\"$type\" name=\"$name\" value=\"" . h($value) . "\" $more></label>";
}

function area(string $name, string $label, string $value, int $rows, string $hint = ''): string
{
    return "<label class=\"f f--wide\">$label" . ($hint ? "<small>$hint</small>" : '') . "<textarea name=\"$name\" rows=\"$rows\">" . h($value) . '</textarea></label>';
}

function tick(string $name, string $label, bool $on, string $value = '1'): string
{
    return "<label class=\"tick\"><input type=\"checkbox\" name=\"$name\" value=\"" . h($value) . '"' . ($on ? ' checked' : '') . ">$label</label>";
}

function pick(string $name, string $label, array $options, string $value): string
{
    return "<label class=\"f\">$label<select name=\"$name\">" . implode('', array_map(fn($k, $n) => "<option value=\"$k\"" . ($k === $value ? ' selected' : '') . ">$n</option>", array_keys($options), $options)) . '</select></label>';
}

/** A list with "Add" and "Remove". $row draws one line; admin.js copies the <template> to add another. */
function listing(string $name, array $rows, callable $row, string $add, array $blank = []): string
{
    $draw = fn($r, $i) => '<fieldset class="row">' . $row($r, "{$name}[$i]", (string)$i) . "<label class=\"tick remove\"><input type=\"checkbox\" name=\"{$name}[$i][remove]\" value=\"1\">Remove</label></fieldset>";
    $out = '';
    foreach (array_values($rows) as $i => $r) $out .= $draw($r, $i);
    return "<div class=\"list\" data-next=\"" . count($rows) . "\">$out<template>" . $draw($blank, '__i__') . "</template><button type=\"button\" class=\"btn btn--ghost\" data-add>$add</button></div>";
}

function form_top(): string
{
    return '<form method="post" enctype="multipart/form-data" data-guard>' . csrf_field();
}
const FORM_END = '<input type="hidden" name="whole" value="1"><div class="save"><button class="btn">Save and publish</button></div></form>';

page_top(TABS[$tab]);
?>
<header class="bar"><a href="../index.html"><img src="../assets/brand/logo.webp" width="785" height="301" alt="SYF Academy, open the website"></a>
<form method="post" action="logout.php"><?= csrf_field() ?><button class="btn btn--ghost">Sign out</button></form></header>
<nav class="tabs" aria-label="Panel"><?php foreach (TABS as $k => $n): ?><a href="index.php?tab=<?= $k ?>"<?= $k === $tab ? ' aria-current="page"' : '' ?>><?= $n ?></a><?php endforeach ?></nav>
<main>
<div class="head"><h1><?= TABS[$tab] ?></h1><a href="../<?= VIEW[$tab] ?>" target="_blank">See it on the website</a></div>
<?php if ($error): ?><p class="msg msg--error" role="alert"><?= h($error) ?></p><?php elseif (isset($_GET['saved'])): ?><p class="msg" role="status">Saved. The website is up to date.</p><?php endif ?>
<?php foreach ($problems as $p): ?><p class="msg msg--error" role="alert"><?= h($p) ?></p><?php endforeach ?>
<?php
if ($tab === 'notices') {
    echo '<p class="help">A notice opens as a pop-up window when someone visits the site. Each visitor sees it once, and again if you change it.</p>', form_top(),
        listing('notices', $draft['notices'] ?? $c['notices'], fn($r, $n) => input("{$n}[title]", 'Title', v($r, 'title'), 'text', 'maxlength="100"') . tick("{$n}[active]", 'Show on the website', !empty($r['active'])) . area("{$n}[text]", 'Text', v($r, 'text'), 3)
            . input("{$n}[from]", 'First day (optional)', v($r, 'from'), 'date') . input("{$n}[to]", 'Last day (optional)', v($r, 'to'), 'date')
            . input("{$n}[button]", 'Button text (optional)', v($r, 'button'), 'text', 'maxlength="40"') . input("{$n}[link]", 'Button link (optional)', v($r, 'link'), 'text', 'placeholder="https://... or schedule.html"'), 'Add a notice', ['active' => true]), FORM_END;
}
if ($tab === 'schedule') {
    echo '<p class="help">Classes that repeat every week. The end time is optional. For a holiday, add an event and mark "No classes".</p>', form_top();
    foreach ($c['schedule'] as $day => $classes) {
        echo "<section class=\"day\"><h2>$day</h2>", listing("schedule_$day", $draft ? $draft["schedule_$day"] ?? [] : $classes, function ($r, $n) {
            $groups = '';
            foreach (GROUPS as $k => $g) $groups .= tick("{$n}[groups][]", $g, in_array($k, (array)($r['groups'] ?? []), true), $k);
            return input("{$n}[start]", 'Starts', v($r, 'start'), 'time') . input("{$n}[end]", 'Ends', v($r, 'end'), 'time') . input("{$n}[name]", 'Class', v($r, 'name'), 'text', 'maxlength="80"') . "<div class=\"ticks\">$groups</div>";
        }, "Add a class on $day"), tick('private_days[]', 'Private lessons available', in_array($day, $draft ? (array)($draft['private_days'] ?? []) : $c['private_days'], true), $day), '</section>';
    }
    echo FORM_END;
}
if ($tab === 'events') {
    echo '<p class="help">Seminars, competitions, belt promotions and days without classes. Past events leave the website by themselves.</p>', form_top(),
        listing('events', $draft['events'] ?? $c['events'], fn($r, $n) => input("{$n}[title]", 'Title', v($r, 'title'), 'text', 'maxlength="100"') . input("{$n}[date]", 'Day', v($r, 'date'), 'date') . input("{$n}[end]", 'Last day (if more than one)', v($r, 'end'), 'date')
            . input("{$n}[time]", 'Time (optional)', v($r, 'time'), 'text', 'placeholder="10 am – 2 pm" maxlength="60"') . input("{$n}[link]", 'Link (optional)', v($r, 'link')) . tick("{$n}[closed]", 'No classes on this day', !empty($r['closed'])) . area("{$n}[text]", 'Description', v($r, 'text'), 2), 'Add an event'), FORM_END;
}
if ($tab === 'prices') {
    echo form_top(), '<h2>Monthly plans</h2>', listing('plans', $draft['plans'] ?? $c['plans'], fn($r, $n) => pick("{$n}[group]", 'For', ['Adults' => 'Adults', 'Kids' => 'Kids'], v($r, 'group')) . input("{$n}[name]", 'Plan', v($r, 'name'), 'text', 'maxlength="60"')
            . input("{$n}[price]", 'Dollars per month', v($r, 'price'), 'text', 'inputmode="decimal"') . tick("{$n}[top]", 'Highlight', !empty($r['top'])) . area("{$n}[text]", 'What it includes', v($r, 'text'), 2), 'Add a plan'),
        input('family_discount', 'Family discount, dollars per member each month (0 for none)', (string)($draft['family_discount'] ?? $c['family_discount']), 'text', 'inputmode="numeric"'),
        '<h2>Other prices</h2>', listing('other_prices', $draft['other_prices'] ?? $c['other_prices'], fn($r, $n) => input("{$n}[name]", 'Name', v($r, 'name')) . input("{$n}[price]", 'Price (empty shows "Ask us")', v($r, 'price')) . input("{$n}[text]", 'Details', v($r, 'text')), 'Add a price'), FORM_END;
}
if ($tab === 'gallery') {
    echo '<form method="post" enctype="multipart/form-data" class="card" data-guard>', csrf_field(), '<h2>Add photos and videos</h2><p class="help">Post photos of children only with a parent\'s permission. Each file up to ', ini_get('upload_max_filesize'), ', ', ini_get('post_max_size'), ' in total. For longer videos, use YouTube.</p>
<label class="f f--wide">Photos and videos<input type="file" name="files[]" multiple accept="image/jpeg,image/png,image/webp,video/mp4,video/quicktime,video/webm"></label>',
        input('youtube', 'Or a YouTube link', v($draft ?? [], 'youtube'), 'url'), input('caption', 'Caption (optional)', v($draft ?? [], 'caption'), 'text', 'maxlength="160"'), '<button class="btn" name="action" value="add">Add to the gallery</button></form>';
    if ($c['gallery']) {
        echo form_top(), '<div class="media">';
        foreach ($c['gallery'] as $g) {
            $src = '../admin/uploads/' . $g['src'];
            echo '<fieldset>', match ($g['type']) {
                'image' => "<img src=\"$src\" alt=\"\" loading=\"lazy\">",
                'video' => "<video src=\"$src\" controls preload=\"metadata\"></video>",
                'youtube' => "<img src=\"https://i.ytimg.com/vi/{$g['src']}/mqdefault.jpg\" alt=\"YouTube video\" loading=\"lazy\">",
            }, input("gallery[{$g['src']}][caption]", 'Caption', $g['caption'], 'text', 'maxlength="160"'), tick("gallery[{$g['src']}][remove]", 'Remove', false), '</fieldset>';
        }
        echo '</div>', FORM_END;
    }
}
if ($tab === 'blog') {
    $edit = null;
    foreach ($c['posts'] as $p) if ($p['slug'] === ($_GET['post'] ?? $draft['slug'] ?? '')) $edit = $p;
    if ($edit || isset($_GET['new']) || $draft) {
        $p = ($draft ?? []) + ($edit ?? ['date' => today(), 'status' => 'published']);
        echo '<p><a href="index.php?tab=blog">All posts</a></p><form method="post" action="index.php?tab=blog" enctype="multipart/form-data" class="card" data-guard>', csrf_field(), '<input type="hidden" name="whole" value="1"><input type="hidden" name="slug" value="', h($edit['slug'] ?? ''), '">',
            input('title', 'Title', v($p, 'title'), 'text', 'required maxlength="120"'), input('date', 'Date (a future date waits until that day)', v($p, 'date'), 'date', 'required'), pick('status', 'Status', ['published' => 'Published', 'draft' => 'Draft, only you see it'], v($p, 'status')),
            area('summary', 'Summary', v($p, 'summary'), 2, 'One or two sentences, shown on the card and in Google.'), '<label class="f f--wide">Cover photo (optional)<input type="file" name="image" accept="image/jpeg,image/png,image/webp"></label>',
            $edit && $edit['image'] ? '<img class="thumb" src="uploads/' . h($edit['image']) . '" alt="Current cover">' . tick('no_image', 'Remove this photo', false) : '',
            area('body', 'Text', v($p, 'body'), 18, 'An empty line starts a paragraph. ## Heading, **bold**, - list item, [link text](https://...)'),
            '<div class="save"><button class="btn">Save</button></div></form>';
        if ($edit) echo '<form method="post" action="index.php?tab=blog" data-confirm="Delete this post? This cannot be undone.">', csrf_field(), '<input type="hidden" name="whole" value="1"><input type="hidden" name="slug" value="', h($edit['slug']), '"><button class="btn btn--ghost" name="action" value="delete">Delete this post</button></form>';
    } else {
        usort($c['posts'], fn($a, $b) => $b['date'] <=> $a['date']);
        echo '<p><a class="btn" href="index.php?tab=blog&amp;new=1">Write a post</a></p><ul class="posts">';
        foreach ($c['posts'] as $p) echo '<li><a href="index.php?tab=blog&amp;post=', h($p['slug']), '">', h($p['title']), '</a><span>', $p['date'], $p['status'] === 'draft' ? ', draft' : ($p['date'] > today() ? ', scheduled' : ''), '</span></li>';
        echo '</ul>';
    }
}
if ($tab === 'coaches') {
    echo form_top(), listing('coaches', $draft['coaches'] ?? $c['coaches'], fn($r, $n, $i) => "<input type=\"hidden\" name=\"{$n}[i]\" value=\"$i\"><input type=\"hidden\" name=\"{$n}[photo]\" value=\"" . h(v($r, 'photo')) . '">'
        . input("{$n}[name]", 'Name', v($r, 'name'), 'text', 'maxlength="80"') . input("{$n}[role]", 'Role', v($r, 'role'), 'text', 'maxlength="80"') . input("{$n}[badge]", 'Belt or credential', v($r, 'badge'), 'text', 'maxlength="60"') . area("{$n}[text]", 'About', v($r, 'text'), 3)
        . (v($r, 'photo') ? '<img class="thumb" src="uploads/' . h(v($r, 'photo')) . '" alt="Current photo">' . tick("{$n}[no_photo]", 'Remove photo', false) : '') . "<label class=\"f\">Photo<input type=\"file\" name=\"coach_photo[$i]\" accept=\"image/jpeg,image/png,image/webp\"></label>", 'Add a coach'), FORM_END;
}
if ($tab === 'programs') {
    echo '<p class="help">Each program has its own page and appears in the menu.</p>', form_top(), listing('programs', $draft['programs'] ?? $c['programs'], fn($r, $n) => '<input type="hidden" name="' . $n . '[slug]" value="' . h(v($r, 'slug')) . '">'
        . input("{$n}[name]", 'Name in the menu', v($r, 'name'), 'text', 'maxlength="40"') . pick("{$n}[group]", 'Class times to show', GROUPS, v($r, 'group')) . input("{$n}[title]", 'Page title', v($r, 'title'), 'text', 'maxlength="100"') . input("{$n}[card]", 'Short text on the card', v($r, 'card'), 'text', 'maxlength="160"')
        . area("{$n}[lead]", 'Opening sentence', v($r, 'lead'), 2) . area("{$n}[text]", 'Text', v($r, 'text'), 6, 'An empty line starts a paragraph.') . area("{$n}[points]", 'Highlights', v($r, 'points'), 3, 'One per line.')
        . area("{$n}[faq]", 'Questions', v($r, 'faq'), 6, 'The question on one line and the answer below it. An empty line separates them.') . input("{$n}[link]", 'Sign-up link (optional, adds a button)', v($r, 'link')) . area("{$n}[desc]", 'Description for Google', v($r, 'desc'), 2), 'Add a program'), FORM_END;
}
if ($tab === 'questions') {
    echo '<p class="help">Shown on the home page and on the contact page.</p>', form_top(), listing('questions', $draft['questions'] ?? $c['questions'], fn($r, $n) => input("{$n}[q]", 'Question', v($r, 'q'), 'text', 'maxlength="200"') . area("{$n}[a]", 'Answer', v($r, 'a'), 2), 'Add a question'), FORM_END;
}
if ($tab === 'camp') {
    echo '<p class="help">Lines left empty show "To be announced".</p>', form_top(), listing('camp', $draft['camp'] ?? $c['camp'], fn($r, $n) => input("{$n}[label]", 'Name', v($r, 'label'), 'text', 'maxlength="40"') . input("{$n}[value]", 'Details', v($r, 'value'), 'text', 'maxlength="300"'), 'Add a line'), FORM_END;
}
if ($tab === 'password') {
    echo '<form method="post" class="card">', csrf_field(), input('current', 'Current password', '', 'password', 'required autocomplete="current-password"'), input('new', 'New password, at least 12 characters', '', 'password', 'required minlength="12" autocomplete="new-password"'),
        input('again', 'New password again', '', 'password', 'required minlength="12" autocomplete="new-password"'), '<div class="save"><button class="btn">Change password</button></div></form>';
}
?>
</main><script src="admin.js?v=1"></script></body></html>
