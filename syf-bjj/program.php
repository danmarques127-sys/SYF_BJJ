<?php $pre = ''; require_once __DIR__ . '/site/render.php'; $program = find_or_404($content['programs']); ?><!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title><?= h($program['title']) ?> | SYF Academy</title>
<meta name="description" content="<?= h($program['desc'] ?: $program['lead']) ?>">
<meta name="robots" content="noindex">
<meta name="theme-color" content="#0B0B0C">
<meta property="og:site_name" content="Submit Your Friend Academy">
<meta property="og:type" content="website">
<meta property="og:title" content="<?= h($program['title']) ?> | SYF Academy">
<meta property="og:description" content="<?= h($program['desc'] ?: $program['lead']) ?>">
<link rel="canonical" href="https://syf-bjj.com/<?= $program['slug'] ?>.html">
<meta property="og:url" content="https://syf-bjj.com/<?= $program['slug'] ?>.html">
<meta property="og:image" content="https://syf-bjj.com/assets/brand/og.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Submit Your Friend Academy logo">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{"@context": "https://schema.org", "@graph": [{"@type": "SportsActivityLocation", "@id": "https://syf-bjj.com/#academy", "name": "Submit Your Friend Academy", "alternateName": ["SYF BJJ", "SYF Academy"], "url": "https://syf-bjj.com/", "logo": "https://syf-bjj.com/assets/brand/icon-512.png", "image": "https://syf-bjj.com/assets/brand/og.jpg", "telephone": "+18572518223", "email": "info@syf-bjj.com", "sameAs": ["https://www.instagram.com/syfabjj/", "https://www.facebook.com/SYFBJJ"], "hasMap": "https://www.google.com/maps/search/?api=1&query=600+Washington+St%2C+Brighton%2C+MA+02135", "address": {"@type": "PostalAddress", "streetAddress": "600 Washington St", "addressLocality": "Brighton", "addressRegion": "MA", "postalCode": "02135", "addressCountry": "US"}}]}</script>
<link rel="icon" href="favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="32x32" href="assets/brand/icon-32.png">
<link rel="apple-touch-icon" href="assets/brand/apple-touch-icon.png">
<link rel="manifest" href="site.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:wght@700;800&amp;family=Manrope:wght@400;600;700&amp;display=swap">
<link rel="stylesheet" href="assets/css/site.css?v=1.1.0">
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header"><div class="container">
<a class="brand" href="index.html" aria-label="Submit Your Friend Academy, home"><img src="assets/brand/logo.webp" width="785" height="301" alt="Submit Your Friend Academy, Brazilian Jiu-Jitsu"></a>
<nav class="site-nav" id="site-nav" aria-label="Main"><ul class="nav-list">$content['programs']</ul></nav>
<a class="btn header-cta" href="contact.html">Free class</a>
<button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav"><svg class="icon-menu" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 7h16M4 12h16M4 17h16"/></svg><svg class="icon-close" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M6 6l12 12M18 6 6 18"/></svg><span class="label">Menu</span></button>
</div></header>
<main id="main">
<section class="page-hero"><div class="container"><nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a><span aria-hidden="true">/</span><a href="programs.html">Programs</a><span aria-hidden="true">/</span><span aria-current="page"><?= h($program['name']) ?></span></nav>
<h1><?= h($program['title']) ?></h1><p class="lead"><?= h($program['lead']) ?></p></div></section><section class="section"><div class="container"><div class="split split--text"><div><?= markdown($program['text']) ?><?php if ($program['link']): ?><div class="btn-row"><a class="btn" href="<?= link_to($program['link']) ?>"<?= blank($program['link']) ?>>Sign up for this class</a></div><?php endif ?></div><?= bullets($program['points']) ?></div></div></section><section class="section section--grey"><div class="container"><div class="section-head"><h2>Class times</h2><div class="head-side"><a class="text-link" href="schedule.html">Full schedule <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M5 12h14M13 6l6 6-6 6"/></svg></a></div></div><?= timetable($program['group']) ?><p class="note">Schedule updated in <?= h($content['schedule_updated']) ?>. Holidays can change it, so check the <a href="https://submityourfriendacademy.sites.zenplanner.com/calendar.cfm" target="_blank" rel="noopener">live booking calendar</a> or <a href="https://www.instagram.com/syfabjj/" target="_blank" rel="noopener">our Instagram</a> before you come.</p></div></section><?php if ($items = read_faq($program['faq'])): ?><section class="section"><div class="container"><div class="section-head"><h2>Common questions</h2></div><?= faq($items) ?></div></section><?php endif ?><section class="cta"><div class="container"><div><h2>Your first class is free.</h2><p>Pick a time online, or call and we will help you choose.</p></div>
<div class="btn-row"><a class="btn btn--light" href="contact.html">Book a free class</a><a class="btn btn--line" href="tel:+18572518223"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M5 4h3l2 5-2.500 1.500a11 11 0 0 0 6 6L15 14l5 2v3a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/></svg> (857) 251-8223</a></div></div></section>
</main>
<footer class="site-footer"><div class="container"><div class="footer-grid">
<div><img class="footer-logo" src="assets/brand/logo-round.webp" width="447" height="447" alt="" loading="lazy" decoding="async"><ul class="social"><li><a href="https://www.instagram.com/syfabjj/" target="_blank" rel="noopener" aria-label="Instagram"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="3.500" y="3.500" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.300" cy="6.700" r="1" fill="currentColor"/></svg></a></li><li><a href="https://www.facebook.com/SYFBJJ" target="_blank" rel="noopener" aria-label="Facebook"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M14 8h3V4h-3a4 4 0 0 0-4 4v3H7v4h3v6h4v-6h3l1-4h-4V8z" fill="currentColor" stroke="none"/></svg></a></li></ul></div>
<div><h2>Train</h2><ul><?= program_links() ?><li><a href="schedule.html">Schedule</a></li><li><a href="pricing.html">Pricing</a></li><li><a href="summer-camp.html">Summer camp</a></li></ul></div>
<div><h2>Academy</h2><ul><li><a href="about.html">About</a></li><li><a href="events.html">Events</a></li><li><a href="gallery.html">Gallery</a></li><li><a href="blog/index.html">Blog</a></li><li><a href="contact.html">Contact</a></li><li><a href="https://submityourfriendacademy.sites.zenplanner.com/login.cfm" target="_blank" rel="noopener">Member login</a></li></ul></div>
<div><h2>Visit</h2><ul><li><a href="https://www.google.com/maps/search/?api=1&amp;query=600+Washington+St%2C+Brighton%2C+MA+02135" target="_blank" rel="noopener">600 Washington St<br>Brighton, MA 02135</a></li><li><a href="tel:+18572518223">(857) 251-8223</a></li><li><a href="mailto:info@syf-bjj.com">info@syf-bjj.com</a></li></ul></div>
</div><p class="footer-bottom">© 2026 Submit Your Friend Academy. All rights reserved. <a href="privacy.html">Privacy policy</a></p></div></footer>
<div class="mobile-cta"><a class="btn btn--line" href="tel:+18572518223"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M5 4h3l2 5-2.500 1.500a11 11 0 0 0 6 6L15 14l5 2v3a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/></svg> Call</a><a class="btn" href="contact.html">Free class</a></div>
<script src="assets/js/site.js?v=1.1.0" defer></script>
</body>
</html>
