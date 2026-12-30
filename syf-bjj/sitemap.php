<?php require __DIR__ . '/site/render.php';
header('Content-Type: application/xml; charset=utf-8');
echo '<?xml version="1.0" encoding="UTF-8"?>', "\n"; ?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>https://syf-bjj.com/</loc></url>
  <url><loc>https://syf-bjj.com/about.html</loc></url>
  <url><loc>https://syf-bjj.com/programs.html</loc></url>
  <url><loc>https://syf-bjj.com/schedule.html</loc></url>
  <url><loc>https://syf-bjj.com/events.html</loc></url>
  <url><loc>https://syf-bjj.com/pricing.html</loc></url>
  <url><loc>https://syf-bjj.com/summer-camp.html</loc></url>
  <url><loc>https://syf-bjj.com/contact.html</loc></url>
  <url><loc>https://syf-bjj.com/privacy.html</loc></url>
  <url><loc>https://syf-bjj.com/blog/</loc></url>
  <url><loc>https://syf-bjj.com/gallery.html</loc></url>
<?php foreach ($content['programs'] as $p) echo "  <url><loc>https://syf-bjj.com/{$p['slug']}.html</loc></url>\n";
foreach (posts() as $p) echo "  <url><loc>https://syf-bjj.com/blog/{$p['slug']}.html</loc><lastmod>{$p['date']}</lastmod></url>\n"; ?>
</urlset>
