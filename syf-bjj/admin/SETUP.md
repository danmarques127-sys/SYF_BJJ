# Academy panel: installation

Address: `/admin/`. Needs Apache (cPanel is fine) and PHP 8.1 or later with `gd`, `exif`, `fileinfo` and `mbstring`. No database.

## First installation

1. Upload everything inside `syf-bjj/` to `public_html/`, including the hidden `.htaccess` files.
2. Upload `syf-admin.php` to the folder **above** `public_html/`. It holds the user name and the password hash. It is not in this repository, which is public, and must never be added to it.
   To create one, run this and type the password when asked:

   ```
   php -r 'echo "Password: "; $p = rtrim(fgets(STDIN), "\r\n"); file_put_contents("syf-admin.php", "<?php\nreturn " . var_export(["user" => "USER NAME", "hash" => password_hash($p, PASSWORD_DEFAULT)], true) . ";\n");'
   ```
3. PHP must be able to write to `admin/storage/`, `admin/uploads/` and `syf-admin.php`. On cPanel it already can.
4. In cPanel, MultiPHP INI Editor, set `upload_max_filesize` to 64M and `post_max_size` to 128M so phone videos fit.
5. Use HTTPS. Open `/admin/storage/default.json` in the browser: it must answer 403 (forbidden).

## Updating the site later

Upload the new files over the old ones. **Never delete or replace** these, they are the academy's own work:

- `admin/storage/content.json`: everything saved in the panel
- `admin/uploads/`: photos and videos

Back up both. `content-previous.json` is the version before the last save. `default.json` is only the starting content, used until the first save.

## Forgot the password

Create `syf-admin.php` again (step 2) and upload it over the old one.

## Tests

`tools/check_links.py` and `tools/test_panel.py` run against a test copy on your computer. The second one changes content, so never use it on the real site.
