#!/usr/bin/env python3
"""Opens the running site page by page: every internal link, image and #anchor must resolve, and no page may show a PHP error.

    python3 tools/check_links.py http://127.0.0.1:8140/
"""
import re
import sys
from html import unescape
from urllib.error import HTTPError
from urllib.parse import urldefrag, urljoin, urlsplit
from urllib.request import urlopen

BASE = sys.argv[1]
pages, bad, count, todo = {}, [], 0, [(BASE, "start"), (urljoin(BASE, "sitemap.xml"), "start")]
wanted = []
while todo:
    url, source = todo.pop()
    if url in pages:
        continue
    try:
        with urlopen(url, timeout=20) as r:
            html = "html" in r.headers["Content-Type"]
            pages[url] = r.read().decode("utf-8") if html or url.endswith(".xml") else ""
    except HTTPError as e:
        pages[url] = ""
        bad.append(f"{source}: {url} -> {e.code}")
        continue
    text = pages[url]
    bad += [f"{url}: {m}" for m in re.findall(r"(?:Warning|Notice|Fatal error|Deprecated|Parse error)</b>:.{0,160}", text)]
    if url.endswith(".xml"):
        # The sitemap uses the final domain.
        todo += [(urljoin(BASE, urlsplit(u).path), url) for u in re.findall(r"<loc>([^<]+)", text)]
        continue
    ids = re.findall(r'\sid="([^"]+)"', text)
    bad += [f"{url}: id repeated: {i}" for i in {i for i in ids if ids.count(i) > 1}]
    for ref in re.findall(r'(?:href|src)="([^"]*)"', text):
        target, anchor = urldefrag(urljoin(url, unescape(ref)))
        if not target.startswith(BASE) or "/admin/" in target and "/uploads/" not in target:
            continue
        count += 1
        todo.append((target, url))
        if anchor:
            wanted.append((target, anchor, url))
bad += [f"{source}: missing anchor {target}#{a}" for target, a, source in wanted if f'id="{a}"' not in pages.get(target, "")]
print(*sorted(set(bad)), f"{sum(bool(t) for t in pages.values())} pages, {count} internal links checked, {len(set(bad))} problem(s)", sep="\n")
sys.exit(bool(bad))
