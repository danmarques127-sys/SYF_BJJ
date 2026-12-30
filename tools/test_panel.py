#!/usr/bin/env python3
"""Drives the panel like a person would and checks the public pages. Use it only on a test copy: it changes content.

    python3 tools/test_panel.py http://127.0.0.1:8140/ USER PASSWORD
"""
import re
import struct
import sys
import zlib
from datetime import date, timedelta
from html.parser import HTMLParser
from http.cookiejar import CookieJar
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPCookieProcessor, Request, build_opener

BASE, USER, PASSWORD = sys.argv[1:]
assert urlsplit(BASE).hostname in ("localhost", "127.0.0.1"), "test copy only"
opener = build_opener(HTTPCookieProcessor(CookieJar()))
failed = 0


def check(name, ok):
    global failed
    failed += not ok
    print("ok  " if ok else "FAIL", name)


def get(path, data=None, files=(), who=None):
    body, headers = None, {}
    if data is not None:
        parts = [f'--XX\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k, v in data]
        parts += [f'--XX\r\nContent-Disposition: form-data; name="{k}"; filename="{n}"\r\nContent-Type: application/octet-stream\r\n\r\n'.encode() + b + b"\r\n" for k, n, b in files]
        body, headers = b"".join(parts) + b"--XX--\r\n", {"Content-Type": "multipart/form-data; boundary=XX"}
    try:
        with (who or opener).open(Request(BASE + path, body, headers), timeout=30) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


class Forms(HTMLParser):
    """The fields each form of a page would send. Rows inside <template> are not sent."""
    def __init__(self, page):
        super().__init__()
        self.forms, self.hidden, self.area, self.select = [], 0, None, None
        self.feed(page)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "template":
            self.hidden += 1
        if self.hidden:
            return
        if tag == "form":
            self.forms.append([])
        elif tag == "input" and a.get("name") and a.get("type") != "file" and (a.get("type") != "checkbox" or "checked" in a):
            self.forms[-1].append([a["name"], a.get("value", "")])
        elif tag == "textarea":
            self.area = [a["name"], ""]
        elif tag == "select":
            self.select = a["name"]
        elif tag == "option" and "selected" in a:
            self.forms[-1].append([self.select, a["value"]])

    def handle_data(self, text):
        if self.area:
            self.area[1] += text

    def handle_endtag(self, tag):
        if tag == "template":
            self.hidden -= 1
        elif tag == "textarea" and self.area:
            self.forms[-1].append(self.area)
            self.area = None


def form(tab, n=1, extra=""):
    return Forms(get(f"admin/index.php?tab={tab}{extra}")[1]).forms[n]


def save(tab, change=(), files=(), n=1, extra="", drop=()):
    """Sends the form of a tab with some fields changed or added."""
    fields = [f for f in form(tab, n, extra) if f[0] not in drop and f[0] not in dict(change)]
    return get(f"admin/index.php?tab={tab}", fields + list(change), files)


def new(name, i, /, **values):
    return [(f"{name}[{i}][{k}]", v) for k, v in values.items()]


def png(w, h):
    raw = b"".join(b"\0" + b"\xb0\x1c\x1c" * w for _ in range(h))
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))  # noqa: E731
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")


SAVED, NOT = "Saved. The website", "Nothing was saved"
today = date.today()
soon = str(today + timedelta(days=10))
XSS = '<script>alert(1)</script>"\'&'
SAFE = "&lt;script&gt;alert(1)&lt;/script&gt;"

# sign-in
stranger = build_opener(HTTPCookieProcessor(CookieJar()))
check("panel asks for sign-in", "Sign in" in get("admin/index.php", who=stranger)[1])
check("saving without sign-in is refused", "Sign in" in get("admin/index.php?tab=prices", [("whole", "1")], who=stranger)[1])
login = lambda u, p: get("admin/login.php", [f for f in Forms(get("admin/login.php")[1]).forms[0] if f[0] == "csrf"] + [("user", u), ("password", p)])  # noqa: E731
check("wrong password", "Wrong user name" in login(USER, "wrong")[1])
check("wrong user", "Wrong user name" in login("someone", PASSWORD)[1])
check("right password", "Academy panel" not in login(USER, PASSWORD)[1])
check("form without its token is refused", get("admin/index.php?tab=prices", [("whole", "1")])[0] == 403)

# every tab saves what it shows, without changing the site
public = ["", "schedule.html", "events.html", "pricing.html", "about.html", "programs.html", "strength.html", "contact.html", "summer-camp.html"]
before = [get(p)[1] for p in public]
for tab in ("notices", "schedule", "events", "prices", "coaches", "programs", "questions", "camp"):
    check(f"{tab}: saves", SAVED in save(tab)[1])
for p, old in zip(public, before):
    check(f"unchanged after saving: /{p}", get(p)[1] == old)

# notices
check("notice: saves", SAVED in save("notices", new("notices", 50, title="Snow " + XSS, text="Closed today", active="1", link="schedule.html", button="See"))[1])
home = get("")[1]
check("notice: on the home page, escaped", "Closed today" in home and SAFE in home and "<script>alert(1)" not in home)
save("notices", new("notices", 60, title="Later", text="Not yet", active="1", **{"from": soon}))
check("notice: waits for its first day", "Not yet" not in get("")[1])
r = save("notices", new("notices", 61, title="Bad", text="Bad link", active="1", link="javascript:alert(1)"))[1]
check("notice: bad link refused, text kept", NOT in r and "Bad link" in r)

# schedule
check("schedule: new class", SAVED in save("schedule", new("schedule_Monday", 90, start="21:15", end="22:00", name="Late rolls") + [("schedule_Monday[90][groups][]", "adults")])[1])
check("schedule: on the page", "Late rolls" in get("schedule.html")[1])
r = save("schedule", new("schedule_Monday", 91, start="21:15", end="20:00", name="Backwards") + [("schedule_Monday[91][groups][]", "adults")])[1]
check("schedule: end before start refused, draft kept", NOT in r and "Backwards" in r)
check("schedule: remove", SAVED in save("schedule", [(f"schedule_Monday[{i}][remove]", "1") for i in range(20)])[1] and "Late rolls" not in get("schedule.html")[1])
check("form cut short is refused", NOT in save("schedule", drop=("whole",))[1])

# events
save("events", new("events", 50, title="Test seminar", date=soon, link="https://example.com/a") + new("events", 51, title="Old one", date="2020-01-01"))
page = get("events.html")[1]
check("events: future shown, past hidden", "Test seminar" in page and "Old one" not in page.split("<main")[1].split("data-calendar")[0])
check("events: impossible date refused", NOT in save("events", new("events", 52, title="Bad", date="2027-02-31"))[1])

# prices
f = form("prices")
first = next(k for k, _ in f if k.endswith("[price]"))
check("prices: change", SAVED in save("prices", [(first, "163")])[1] and "163" in get("pricing.html")[1])
check("prices: words refused", NOT in save("prices", [(first, "cheap")])[1])

# coaches, programs, questions, camp
r = save("coaches", new("coaches", 50, i="50", name="Test Coach " + XSS, role="Tester", badge="Blue belt", text="Hi", photo=""), [("coach_photo[50]", "a.png", png(2000, 1000))])[1]
about = get("about.html")[1]
photo = re.search(r"admin/uploads/([a-f0-9]{24}\.webp)", about)
check("coaches: new coach with photo", SAVED in r and "Test Coach" in about and SAFE in about and bool(photo))
check("coaches: photo opens", photo and get("admin/uploads/" + photo[1])[0] == 200)
row = next((k for k, v in form("coaches") if v.startswith("Test Coach")), "x[0][name]")
save("coaches", [(row.replace("[name]", "[remove]"), "1")])
check("coaches: removed with the photo file", "Test Coach" not in get("about.html")[1] and photo and get("admin/uploads/" + photo[1])[0] == 404)
check("programs: new page", SAVED in save("programs", new("programs", 50, slug="", name="Judo Night", title="Judo classes", lead="Throws", text="First.\n\nSecond.", points="One\nTwo", group="adults", faq="Need a gi?\nYes.", link=""))[1])
code, page = get("judo-night.html")
check("programs: page, menu and form", code == 200 and "<h1>Judo classes</h1>" in page and "Need a gi?" in page and "Judo Night" in get("contact.html")[1] and "judo-night.html" in get("sitemap.xml")[1])
save("programs", new("programs", 60, slug="", name="Pricing", title="Pricing program", group="adults"))
check("programs: cannot take the address of a page", "Pricing program" not in get("pricing.html")[1].split("<main")[1] and "pricing-2.html" in get("programs.html")[1])
check("questions", SAVED in save("questions", new("questions", 50, q="Is it a test?", a="Yes it is"))[1] and "Is it a test?" in get("contact.html")[1])
check("camp", SAVED in save("camp", new("camp", 50, label="Snacks", value="Bring your own"))[1] and "Bring your own" in get("summer-camp.html")[1])

# gallery
mp4 = b"\0\0\0\x18ftypmp42\0\0\0\0mp42isom" + b"\0" * 64
fake = b"<?php echo 'run'; ?>"
r = save("gallery", [("action", "add"), ("caption", "Open mat " + XSS), ("youtube", "https://youtu.be/dQw4w9WgXcQ")], [("files[]", "a.png", png(2000, 1000)), ("files[]", "v.mp4", mp4), ("files[]", "x.php.jpg", fake)])[1]
page = get("gallery.html")[1]
media = re.findall(r"admin/uploads/([a-f0-9]{24}\.\w+)", page)
check("gallery: photo, video and YouTube", {m[-4:] for m in media} == {"webp", ".mp4"} and "dQw4w9WgXcQ" in page and SAFE in page)
check("gallery: photo reduced", 'width="1600" height="800"' in page)
check("gallery: false photo reported", "x.php.jpg: use JPG" in r)
check("gallery: other sites refused", NOT in save("gallery", [("action", "add"), ("youtube", "https://example.com/watch?v=dQw4w9WgXcQ")])[1])
fields = form("gallery", 2)
check("gallery: remove all", SAVED in get("admin/index.php?tab=gallery", fields + [(k.replace("[caption]", "[remove]"), "1") for k, _ in fields if "[caption]" in k])[1] and get("admin/uploads/" + media[0])[0] == 404)

# blog
post = [("title", "A Test Post é " + XSS), ("summary", "Sum"), ("date", str(today)), ("status", "published"), ("body", "Hello **bold** <b>x</b>\n\n- one\n- two\n\n[bad](javascript:alert(1)) [good](contact.html)")]
check("blog: publish", SAVED in save("blog", post, [("image", "c.png", png(40, 20))], extra="&new=1")[1])
slug = re.search(r'href="[./]*(?:blog/)?(a-test-post[a-z0-9-]*)\.html"', get("blog/")[1])
slug = slug[1] if slug else "none"
page = get(f"blog/{slug}.html")[1]
check("blog: article", "<strong>bold</strong>" in page and "&lt;b&gt;x" in page and "<li>one</li>" in page and 'href="javascript' not in page and "contact.html" in page and "admin/uploads/" in page)
check("blog: title is safe inside the page data", "<script>alert(1)" not in page)
save("blog", [("status", "draft")], extra=f"&post={slug}")
check("blog: draft is hidden", get(f"blog/{slug}.html")[0] == 404 and slug not in get("blog/")[1])
save("blog", [("status", "published"), ("date", soon)], extra=f"&post={slug}")
check("blog: future post waits", get(f"blog/{slug}.html")[0] == 404)
r = save("blog", [("title", ""), ("body", "keep me")], extra=f"&post={slug}")[1]
check("blog: empty title refused, text kept", NOT in r and "keep me" in r)
check("blog: delete", SAVED in save("blog", [("action", "delete")], n=2, extra=f"&post={slug}")[1] and slug not in get("admin/index.php?tab=blog")[1])

# wrong addresses
for path in ("nope.html", "blog/nope.html", "a/b"):
    code, page = get(path)
    check(f"not found page: {path}", code == 404 and "<h1" in page and "</html>" in page)

# private files
for path in ("admin/storage/content.json", "admin/storage/default.json", "admin/storage/login.json", "site/render.php"):
    check(f"closed: {path}", get(path)[0] == 403)

# password
new_pw = PASSWORD + "-new"
check("password: wrong current one refused", "not right" in save("password", [("current", "nope"), ("new", new_pw), ("again", new_pw)])[1])
check("password: change", SAVED in save("password", [("current", PASSWORD), ("new", new_pw), ("again", new_pw)])[1])
get("admin/logout.php", Forms(get("admin/index.php")[1]).forms[0])
check("sign out", "Sign in" in get("admin/index.php")[1])
check("old password no longer works", "Wrong user name" in login(USER, PASSWORD)[1])
login(USER, new_pw)
check("new password works", SAVED in save("password", [("current", new_pw), ("new", PASSWORD), ("again", PASSWORD)])[1])
get("admin/logout.php", Forms(get("admin/index.php")[1]).forms[0])
for _ in range(6):
    code, _page = login(USER, "wrong")
check("too many attempts are blocked", code == 429 and login(USER, PASSWORD)[0] == 429)

print(f"{failed} failure(s)")
sys.exit(bool(failed))
