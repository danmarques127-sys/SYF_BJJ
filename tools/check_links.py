#!/usr/bin/env python3
"""Every internal link, image and #anchor of the built site must resolve. Standard library only.

    python3 tools/check_links.py
"""
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

SITE = Path(__file__).resolve().parents[1] / "syf-bjj"
bad, count = [], 0
for page in sorted(SITE.rglob("*.html")):
    text = page.read_text(encoding="utf-8")
    ids = re.findall(r'\sid="([^"]+)"', text)
    bad += [f"{page.name}: id repeated: {i}" for i in {i for i in ids if ids.count(i) > 1}]
    for ref in re.findall(r'(?:href|src)="([^"]+)"', text):
        u = urlsplit(ref)
        if u.scheme or u.netloc:
            continue
        count += 1
        path = unquote(u.path)
        target = page if not path else (SITE / path.lstrip("/") if path.startswith("/") else page.parent / path)
        if target.is_dir():
            target /= "index.html"
        if not target.is_file():
            bad.append(f"{page.relative_to(SITE)}: {ref}")
        elif u.fragment and f'id="{u.fragment}"' not in target.read_text(encoding="utf-8"):
            bad.append(f"{page.relative_to(SITE)}: missing anchor {ref}")
print(*bad, f"{count} internal links checked, {len(bad)} problem(s)", sep="\n")
sys.exit(bool(bad))
