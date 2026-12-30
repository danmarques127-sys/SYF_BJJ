<?php
declare(strict_types=1);
require __DIR__ . '/bootstrap.php';
if (signed_in()) {
    header('Location: index.php', true, 303);
    exit;
}
$error = account() ? '' : 'The panel has no account yet. See SETUP.md.';
if ($_SERVER['REQUEST_METHOD'] === 'POST' && !$error) {
    check_csrf();
    $a = account();
    if (attempts() >= 5) {
        http_response_code(429);
        $error = 'Too many attempts. Wait 15 minutes and try again.';
    } elseif (password_verify((string)($_POST['password'] ?? ''), $a['hash']) && hash_equals($a['user'], trim((string)($_POST['user'] ?? '')))) {
        attempts(true);
        session_regenerate_id(true);
        $_SESSION['admin'] = md5($a['hash']);
        header('Location: index.php', true, 303);
        exit;
    } else {
        attempts(false);
        $error = 'Wrong user name or password.';
    }
}
page_top('Sign in');
?>
<main class="login"><img src="../assets/brand/logo.webp" width="785" height="301" alt="Submit Your Friend Academy">
<h1>Academy panel</h1>
<?php if ($error): ?><p class="msg msg--error" role="alert"><?= h($error) ?></p><?php endif ?>
<form method="post"><?= csrf_field() ?>
<label>User name<input name="user" autocomplete="username" autocapitalize="none" required maxlength="80"></label>
<label>Password<input type="password" name="password" autocomplete="current-password" required maxlength="200"></label>
<button class="btn">Sign in</button></form></main></body></html>
