#!/usr/bin/env python3
"""Static site builder for syf-bjj/ (Submit Your Friend Academy).

Facts, prices, schedule and events live in data.py, articles in posts/*.md, layout here. Then run:
    python3 site-src/syf-bjj/build.py
Never edit the generated HTML by hand. assets/css/site.css and assets/js/site.js are hand-written.
Standard library only (Python 3.11+).
"""
import html
import json
import re
import sys
import tomllib
from datetime import date
from pathlib import Path

sys.dont_write_bytecode = True
from data import (BASE, BIZ, BUILD_DATE, CAMP, COACHES, EVENTS, FAMILY_DISCOUNT, FAQ, FORMSPREE_ID, GA_ID, LIVE, OTHER_PRICES, PLANS,  # noqa: E402
                  PRIVATE_DAYS, PROGRAMS, SCHEDULE, SCHEDULE_UPDATED, SOCIAL, VERSION, ZEN)

HERE = Path(__file__).resolve().parent
SITE = HERE.parents[1] / "syf-bjj"
TEL = f'tel:{BIZ["phone_tel"]}'
TBA = "To be announced"
NAV = [("About", "about.html"), ("Programs", None), ("Schedule", "schedule.html"), ("Events", "events.html"), ("Pricing", "pricing.html"),
       ("Summer Camp", "summer-camp.html"), ("Blog", "blog/index.html"), ("Contact", "contact.html")]
SUB = [("All programs", "programs.html")] + [(p["name"], p["slug"] + ".html") for p in PROGRAMS]
FILTERS = [("all", "All"), ("adults", "Adults"), ("women", "Women"), ("kids", "Kids"), ("nogi", "No-Gi")]

_I = {
    "phone": '<path d="M5 4h3l2 5-2.500 1.500a11 11 0 0 0 6 6L15 14l5 2v3a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
    "pin": '<path d="M12 21s-7-6.200-7-11.500A7 7 0 0 1 19 9.500C19 14.800 12 21 12 21z"/><circle cx="12" cy="9.500" r="2.500"/>',
    "check": '<path d="m5 12.500 4.500 4.500L19 7.500"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "close": '<path d="M6 6l12 12M18 6 6 18"/>',
    "chevron": '<path d="m6 9 6 6 6-6"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "star": '<path d="m12 3 2.700 5.600 6.100.9-4.400 4.300 1 6.100L12 17l-5.400 2.900 1-6.100L3.200 9.500l6.100-.9z" fill="currentColor"/>',
    "facebook": '<path d="M14 8h3V4h-3a4 4 0 0 0-4 4v3H7v4h3v6h4v-6h3l1-4h-4V8z" fill="currentColor" stroke="none"/>',
    "instagram": '<rect x="3.500" y="3.500" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.300" cy="6.700" r="1" fill="currentColor"/>',
}


def icon(name, cls=""):
    c = f' class="{cls}"' if cls else ""
    return (f'<svg{c} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true" focusable="false">{_I[name]}</svg>')


def esc(s):
    return html.escape(s, quote=True)


# ---------------------------------------------------------------- small pieces
def out_link(url, text, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<a{c} href="{esc(url)}" target="_blank" rel="noopener">{text}</a>'


def head(title, text="", link=""):
    side = f'<div class="head-side">{f"<p>{text}</p>" if text else ""}{link}</div>' if text or link else ""
    return f'<div class="section-head"><h2>{title}</h2>{side}</div>'


def more(href, text):
    return f'<a class="text-link" href="{href}">{text} {icon("arrow")}</a>'


def section(body, cls=""):
    return f'<section class="section{" " + cls if cls else ""}"><div class="container">{body}</div></section>'


def bullets(items):
    return '<ul class="check-list">' + "".join(f'<li>{icon("check")}<span>{esc(t)}</span></li>' for t in items) + "</ul>"


def faq(items):
    return '<div class="faq">' + "".join(
        f'<details><summary>{esc(q)}{icon("plus")}</summary><p>{esc(a)}</p></details>' for q, a in items) + "</div>"


def page_hero(title, lead, crumb, parents=()):
    trail = "".join(f'<a href="{h}">{n}</a><span aria-hidden="true">/</span>' for n, h in [("Home", "index.html"), *parents])
    return f"""<section class="page-hero"><div class="container"><nav class="crumbs" aria-label="Breadcrumb">{trail}<span aria-current="page">{esc(crumb)}</span></nav>
<h1>{title}</h1><p class="lead">{lead}</p></div></section>"""


def cta(title="Your first class is free.", text="Pick a time online, or call and we will help you choose."):
    return f"""<section class="cta"><div class="container"><div><h2>{title}</h2><p>{text}</p></div>
<div class="btn-row"><a class="btn btn--light" href="contact.html">Book a free class</a><a class="btn btn--line" href="{TEL}">{icon("phone")} {BIZ["phone_display"]}</a></div></div></section>"""


def clock(t):
    h, m = map(int, t.split(":"))
    return f'{(h - 1) % 12 + 1}{f":{m:02d}" if m else ""} {"am" if h < 12 else "pm"}'


def span(a, b):
    a, b = clock(a), clock(b)
    return f"{a[:-3] if a[-2:] == b[-2:] else a}–{b}"


def nice_date(iso):
    d = date.fromisoformat(iso)
    return f"{d:%B} {d.day}, {d.year}"


# ---------------------------------------------------------------- schedule, calendar, camp, form
def timetable(only=None):
    """All classes are in the HTML. site.js adds the filters, the day tabs on phones and the mark on today."""
    days = []
    for day, classes in SCHEDULE.items():
        rows = "".join(f'<li class="slot slot--{g.split()[0]}" data-groups="{g}"><span class="slot-time">{span(a, b)}</span><span class="slot-name">{n}</span></li>'
                       for a, b, n, g in classes if not only or only in g.split())
        private = '<li class="slot slot--note">Private lessons available</li>' if day in PRIVATE_DAYS and not only else ""
        days.append(f'<section class="day" data-day="{day}" aria-label="{day}"><h3>{day}</h3><ul>{rows or "<li class=\"slot slot--note\">No class in this program</li>"}{private}</ul></section>')
    filters = "" if only else '<div class="filters" role="group" aria-label="Show classes for" hidden>' + "".join(
        f'<button type="button" data-filter="{k}" aria-pressed="{"true" if k == "all" else "false"}">{n}</button>' for k, n in FILTERS) + "</div>"
    return f'<div class="timetable">{filters}<div class="days">{"".join(days)}</div></div>'


def schedule_note():
    return (f'<p class="note">Schedule as published by the academy in {SCHEDULE_UPDATED}. Holidays can change it, so check the '
            f'{out_link(ZEN["calendar"], "live booking calendar")} or {out_link(SOCIAL[0][1], "our Instagram")} before you come.</p>')


def calendar_data():
    """Read by site.js for the home page panel and the events calendar."""
    week = {d: [[a, span(a, b), n, g] for a, b, n, g in c] for d, c in SCHEDULE.items()}
    payload = json.dumps({"week": week, "events": EVENTS}, ensure_ascii=False).replace("</", "<\\/")
    return f'<script type="application/json" id="calendar-data">{payload}</script>'


def event_list():
    empty = (f'<div class="empty" data-no-events{" hidden" if EVENTS else ""}><h3>No dated events announced yet</h3><p>Seminars, belt promotions and competitions show up here as soon as the '
             f'academy confirms them. Until then, news goes out first on {out_link(SOCIAL[0][1], "Instagram")}.</p></div>')
    cards = "".join(
        f'<li class="event" data-until="{e.get("end", e["date"])}"><time datetime="{e["date"]}">{nice_date(e["date"])}{" to " + nice_date(e["end"]) if e.get("end") else ""}</time>'
        f'<div><h3>{esc(e["title"])}</h3><p>{esc(e["time"]) + ". " if e.get("time") else ""}{esc(e["text"])}</p>{out_link(e["link"], "Details", "text-link") if e.get("link") else ""}</div></li>'
        for e in sorted(EVENTS, key=lambda e: e["date"]))
    return empty + (f'<ul class="events">{cards}</ul>' if cards else "")


def form(kind="trial"):
    camp = kind == "camp"
    title, subject = ("Tell me when camp opens", "Summer camp interest") if camp else ("Book your free class", "Free class request")
    action = f"https://formspree.io/f/{FORMSPREE_ID}" if FORMSPREE_ID else f'mailto:{BIZ["email"]}'

    def field(name, label, typ, auto, extra=""):
        return (f'<div class="field"><label for="f-{name}">{label} <span aria-hidden="true">*</span></label><input id="f-{name}" name="{name}" type="{typ}" autocomplete="{auto}" '
                f'required data-validate="{name}" aria-describedby="f-{name}-error"{extra}><span class="field-error" id="f-{name}-error"></span></div>')

    def select(name, label, options, required=False):
        star, rule, err = (' <span aria-hidden="true">*</span>', f' required data-validate="{name}" aria-describedby="f-{name}-error"', f'<span class="field-error" id="f-{name}-error"></span>') if required else ("", "", "")
        return (f'<div class="field"><label for="f-{name}">{label}{star}</label><select id="f-{name}" name="{name}"{rule}><option value="">Choose one</option>'
                + "".join(f"<option>{o}</option>" for o in options) + f"</select>{err}</div>")

    choices = (field("child_age", "Child's age", "number", "off", ' min="2" max="17"') if camp else
               select("program", "Program", [p["name"] for p in PROGRAMS] + ["Private lessons", "Not sure yet"], True)
               + select("preferred_time", "Preferred time", ["Early morning", "Midday", "Afternoon", "Evening", "Weekend"]))
    how = "" if FORMSPREE_ID else " Your email app will open with the message ready to send."
    return f"""<div class="form-card"><h2>{title}</h2><p>We will contact you to confirm.{how}</p>
<form class="lead-form" id="{kind}-form" action="{action}" method="POST"{"" if FORMSPREE_ID else ' enctype="text/plain"'} novalidate>
<input type="hidden" name="_subject" value="{subject} (website)">
<div class="hp-field" aria-hidden="true"><label for="f-gotcha">Leave this field empty</label><input type="text" id="f-gotcha" name="_gotcha" tabindex="-1" autocomplete="off"></div>
<div class="form-grid">
{field("name", "Your name", "text", "name", ' maxlength="80"')}
{field("phone", "Phone", "tel", "tel", ' maxlength="20"')}
{field("email", "Email", "email", "email", ' maxlength="120"')}
{choices}
<div class="field field--full"><label for="f-message">Anything we should know?</label><textarea id="f-message" name="message" maxlength="1500" rows="4"></textarea></div>
</div>
<button class="btn" type="submit">{"Send" if camp else "Request my free class"}</button>
<p class="form-legal">Fields marked * are required. We use your details only to answer you. See the <a href="privacy.html">privacy policy</a>.</p>
<div class="form-status" role="status" aria-live="polite"></div>
</form></div>"""


def plans():
    return '<div class="plans">' + "".join(
        f'<div class="plan-group"><h3>{g}</h3>' + "".join(
            f'<div class="plan{" plan--top" if top else ""}"><h4>{n}</h4><p class="price">${price}<small> / month</small></p><p>{t}</p></div>' for n, price, t, top in items) + "</div>"
        for g, items in PLANS.items()) + "</div>"


def program_cards():
    return '<div class="programs">' + "".join(
        f'<a class="program" href="{p["slug"]}.html"><h3>{p["name"]}</h3><p>{p["card"]}</p><span>See the program {icon("arrow")}</span></a>' for p in PROGRAMS) + "</div>"


# ---------------------------------------------------------------- blog (same Markdown subset as the Thalita's commercial site)
def inline(s):
    """Bold, italic and links. Everything else in an article is shown as plain text, never as HTML."""
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*([^*]+)\*(?![\w*])", r"<em>\1</em>", s)

    def link(m):
        to = m[2].replace('"', "%22")
        if not re.match(r"https?://|mailto:|tel:|[\w./-]+(#[\w-]+)?$", to):
            return m[1]
        return f'<a href="{to}"' + (' target="_blank" rel="noopener"' if to.startswith("http") else "") + f">{m[1]}</a>"
    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, s)


def markdown(text):
    """The part of Markdown an article needs: headings, paragraphs, lists and tables.
    shortcut: no nested lists or pictures inside the text, switch to a Markdown library if articles need them."""
    out, kind, buf = [], None, []

    def flush():
        nonlocal kind
        if kind == "p":
            out.append(f"<p>{inline(' '.join(buf))}</p>")
        elif kind in ("ul", "ol"):
            out.append(f"<{kind}>" + "".join(f"<li>{inline(x)}</li>" for x in buf) + f"</{kind}>")
        elif kind == "table":
            rows = [[inline(c.strip()) for c in r.strip("|").split("|")] for r in buf if not re.fullmatch(r"[|:\s-]+", r) or not r.count("-")]
            cells = lambda r, tag: "<tr>" + "".join(f"<{tag}>{c}</{tag}>" for c in r) + "</tr>"
            out.append(f'<div class="table-wrap"><table><thead>{cells(rows[0], "th")}</thead><tbody>{"".join(cells(r, "td") for r in rows[1:])}</tbody></table></div>')
        kind = None
        buf.clear()

    def add(new, value):
        nonlocal kind
        if kind != new:
            flush()
        kind = new
        buf.append(value)

    for line in map(str.strip, text.splitlines()):
        if m := re.match(r"(#{1,4})\s+(.+)", line):
            flush()
            level = max(2, len(m[1]))
            out.append(f"<h{level}>{inline(m[2])}</h{level}>")
        elif m := re.match(r"(?:[-*+]|(\d+)[.)])\s+(.+)", line):
            add("ol" if m[1] else "ul", m[2])
        elif line.startswith("|"):
            add("table", line)
        elif line:
            add("p", line)
        elif kind not in ("ul", "ol"):  # a blank line between items does not end a list
            flush()
    flush()
    return "\n".join(out)


def load_posts():
    posts = []
    for f in sorted((HERE / "posts").glob("*.md")):
        _, meta, body = f.read_text(encoding="utf-8").split("+++", 2)
        p = tomllib.loads(meta)
        lost = [k for k in ("title", "summary", "date") if not p.get(k)]
        assert not lost and body.strip(), f"{f.name}: fill in {', '.join(lost) or 'the text'}"
        if not p.get("draft"):
            posts.append(p | {"slug": f.stem, "date": str(p["date"])[:10], "body": markdown(body)})
    return sorted(posts, key=lambda p: p["date"], reverse=True)


POSTS = load_posts()


def post_cards(posts):
    return '<div class="posts">' + "".join(
        f'<article class="post-card"><time datetime="{p["date"]}">{nice_date(p["date"])}</time><h3><a href="blog/{p["slug"]}.html">{esc(p["title"])}</a></h3><p>{esc(p["summary"])}</p></article>' for p in posts) + "</div>"


# ---------------------------------------------------------------- pages
def home():
    return f"""<section class="hero"><div class="container"><div>
<h1><span class="h1-place">Brazilian Jiu-Jitsu in Brighton, MA</span> Submit your <span class="tile">friend</span></h1>
<p class="lead">A family academy for men, women and kids, with classes seven days a week. Come try one. The first is free.</p>
<div class="btn-row"><a class="btn" href="contact.html">Book a free class</a><a class="btn btn--line" href="schedule.html">See the schedule</a></div>
<p class="rating">{icon("star")} <span>{BIZ["rating"]} stars from {BIZ["reviews"]} {out_link(BIZ["google"], "Google reviews")} ({BIZ["rating_date"]})</span></p></div>
<div class="today" data-today><h2>On the mat today</h2><p>Classes run Monday to Sunday, from 6 am on weekdays.</p>{more("schedule.html", "Full schedule")}</div></div></section>
{section(head("Find your class", "Never trained before? Every program below takes beginners.") + program_cards())}
{section('<div class="split"><div><h2>Taught by people who grew up on the mat</h2><p class="lead">Professor Bruno Braz leads the academy. Kaio, who has trained with him since he was 10, runs the kids classes. Both are black belts.</p>' + more("about.html", "Meet the coaches") + "</div>" + bullets(["No charge for stripes or belt promotions", "2,500 square feet, with showers and changing rooms", "Cleaned every morning and every night", "Free public parking, close to public transportation"]) + "</div>", "section--dark")}
{section(head("Simple monthly plans", f"Families save ${FAMILY_DISCOUNT} per member each month.", more("pricing.html", "All prices")) + plans())}
{section('<div class="split"><div><h2>Summer camp for kids</h2><p class="lead">When school is out, the mats stay busy. Leave your contact and we will write when dates and prices are set.</p></div><div class="split-action"><a class="btn" href="summer-camp.html">About summer camp</a></div></div>', "section--grey")}
{section(head("From the blog", link=more("blog/index.html", "All posts")) + post_cards(POSTS[:3]))}
{section(head("Before you come") + faq(FAQ), "section--grey")}
{cta()}{calendar_data()}"""


def about():
    coaches = "".join(f'<article class="coach"><p class="belt">{belt}</p><h3>{n}</h3><p class="role">{role}</p><p>{t}</p></article>' for n, role, belt, t in COACHES)
    return (page_hero("More than a gym", "Submit Your Friend is a small Boston team that trains hard, stays humble and looks after each other.", "About")
            + section("""<div class="split split--text"><h2>What we are here for</h2><div><p>People come to us for different reasons. Some want to compete. Some want to get in shape, handle stress or feel safer walking home. Parents want a child who stands taller.</p>
<p>The path is the same for everyone: show up, learn one thing, help the next person. Every student moves at their own pace and gets personal attention on the way.</p></div></div>""")
            + section(head("Coaches") + f'<div class="coaches">{coaches}</div>', "section--dark")
            + section(head("The academy") + '<dl class="facts"><div><dt>Space</dt><dd>2,500 square feet, two changing rooms, two showers and two bathrooms</dd></div><div><dt>Cleaning</dt><dd>Two cleaning companies, every morning and every night</dd></div><div><dt>Families</dt><dd>A separate waiting area for parents</dd></div><div><dt>Getting here</dt><dd>Close to public transportation, with free public parking</dd></div></dl>')
            + section(f'<div class="split"><div><h2>What members say</h2><p class="lead">Rated {BIZ["rating"]} out of 5 from {BIZ["reviews"]} Google reviews ({BIZ["rating_date"]}).</p></div><div class="split-action">{out_link(BIZ["google"], "Read the reviews on Google", "btn btn--dark")}</div></div>', "section--grey")
            + cta())


def programs():
    return (page_hero("Programs", "Four ways in, one academy. Start wherever you feel comfortable.", "Programs") + section(program_cards())
            + section('<div class="split"><div><h2>Private lessons</h2><p class="lead">One-on-one time with a coach, offered on ' + ", ".join(PRIVATE_DAYS[:-1]) + f" and {PRIVATE_DAYS[-1]}" + '. Ask us for times and price.</p></div><div class="split-action"><a class="btn" href="contact.html">Ask about private lessons</a></div></div>', "section--dark")
            + cta())


def program(p):
    return (page_hero(p["title"], p["lead"], p["name"], [("Programs", "programs.html")])
            + section('<div class="split split--text"><div>' + "".join(f"<p>{t}</p>" for t in p["text"]) + "</div>" + bullets(p["points"]) + "</div>")
            + section(head("Class times", link=more("schedule.html", "Full schedule")) + timetable(p["filter"]) + schedule_note(), "section--grey")
            + section(head("Common questions") + faq(p["faq"])) + cta())


def schedule():
    return (page_hero("Class schedule", "Seven days a week, for kids and adults.", "Schedule")
            + section(timetable() + schedule_note() + f'<div class="btn-row"><a class="btn" href="contact.html">Book a free class</a>{out_link(ZEN["calendar"], "Open the booking calendar", "btn btn--dark")}</div>') + cta())


def events():
    return (page_hero("Events and calendar", "Every class and every academy event, day by day.", "Events")
            + section(head("Coming up") + event_list())
            + section(head("Calendar", "Choose a day to see what is on.")
                      + '<div class="calendar" data-calendar><p>The calendar needs JavaScript. You can also use the <a href="schedule.html">weekly schedule</a>.</p></div>' + schedule_note(), "section--grey")
            + section(f'<div class="split"><div><h2>Open mat</h2><p class="lead">The academy\'s booking calendar lists an open mat on Saturdays at 11 am. Check the calendar for the day you want before you come.</p></div><div class="split-action">{out_link(ZEN["calendar"], "Check the booking calendar", "btn btn--dark")}</div></div>')
            + cta() + calendar_data())


def pricing():
    rows = "".join(f'<tr><th scope="row">{n}</th><td>{v or "Ask us"}</td><td>{t}</td></tr>' for n, v, t in OTHER_PRICES)
    return (page_hero("Pricing", "Try a class for free first. Then pick the plan that matches your week.", "Pricing")
            + section(plans() + f'<p class="note">Training together? Families save ${FAMILY_DISCOUNT} per member each month. The academy does not charge for stripes or belt promotions.</p><div class="btn-row"><a class="btn" href="contact.html">Start with a free class</a>{out_link(ZEN["signup"], "Join online", "btn btn--dark")}</div>')
            + section(head("Other prices") + f'<div class="table-wrap"><table><thead><tr><th scope="col">Option</th><th scope="col">Price</th><th scope="col">Details</th></tr></thead><tbody>{rows}</tbody></table></div><p class="note">Prices checked in {SCHEDULE_UPDATED}. The amount shown at online sign-up is the one that applies.</p>', "section--grey")
            + cta())


def camp():
    rows = "".join(f'<div><dt>{k}</dt><dd{"" if v else " class=\"tba\""}>{esc(v) if v else TBA}</dd></div>' for k, v in CAMP.items())
    waiting = "" if all(CAMP.values()) else '<p>The academy has not published the details for the next camp yet. Leave your contact and we will tell you when they are out.</p>'
    return (page_hero("Summer camp for kids", "Time on the mat with friends while school is out.", "Summer Camp")
            + section(f'<div class="split split--form"><div><h2>Next camp</h2>{waiting}<dl class="facts facts--list">{rows}</dl><p>Want to start now? <a href="kids.html">Kids classes</a> run all year, and the first one is free.</p></div>{form("camp")}</div>') + cta("Questions about camp?", "Call us and talk to a coach."))


def blog():
    return page_hero("Blog", "News from the academy and practical advice for training.", "Blog") + section(post_cards(POSTS)) + cta()


def post(p):
    related = [x for x in POSTS if x is not p][:3]
    minutes = max(1, round(len(re.sub("<[^>]+>", " ", p["body"]).split()) / 200))
    return f"""<article class="article"><header class="page-hero"><div class="container"><nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a><span aria-hidden="true">/</span><a href="blog/index.html">Blog</a></nav>
<h1>{esc(p["title"])}</h1><p class="lead">{esc(p["summary"])}</p><p class="meta"><time datetime="{p["date"]}">{nice_date(p["date"])}</time>, {minutes} min read</p></div></header>
<div class="container prose">{p["body"]}</div></article>
{section(head("Keep reading", link=more("blog/index.html", "All posts")) + post_cards(related), "section--grey") if related else ""}{cta()}"""


def contact():
    social = "".join(f"<li>{icon(i)}{out_link(u, n)}</li>" for n, u, i in SOCIAL)
    return (page_hero("Book a free class", "Tell us who is coming and when. No experience needed.", "Contact")
            + section(f"""<div class="split split--form"><div><h2>Visit or call</h2><ul class="contact-list"><li>{icon("pin")}{out_link(BIZ["maps"], f'{BIZ["street"]}, {BIZ["city"]}, {BIZ["region"]} {BIZ["zip"]}')}</li>
<li>{icon("phone")}<a href="{TEL}">{BIZ["phone_display"]}</a></li><li>{icon("mail")}<a href="mailto:{BIZ["email"]}">{BIZ["email"]}</a></li>{social}</ul>
<h3>Prefer to pick the exact time?</h3><p>Reserve your trial on the academy's booking page.</p>{out_link(ZEN["trial"], "Choose a time online", "btn btn--dark")}</div>{form()}</div>""")
            + section(head("Before you come") + faq(FAQ), "section--grey"))


def privacy():
    sender = "Formspree, the service that delivers our form messages" if FORMSPREE_ID else "your own email app"
    ga = "<h2>Analytics</h2><p>We use Google Analytics to count visits and contact clicks. It uses cookies. You can block them in your browser.</p>" if GA_ID else ""
    return page_hero("Privacy policy", f"Last updated {nice_date(BUILD_DATE)}.", "Privacy") + f"""<div class="container prose"><h2>What we collect</h2><p>Only what you type in our forms: name, phone, email, the class you want or your child's age, and your message. It reaches us through {sender}.</p>
<h2>How we use it</h2><p>To answer you and arrange your class. We do not sell your information.</p>
<h2>Children</h2><p>Forms about children must be filled in by a parent or guardian.</p>{ga}
<h2>Other sites</h2><p>Booking and membership run on Zen Planner, and we link to Google and social networks. Each has its own privacy policy. Fonts load from Google Fonts.</p>
<h2>Your choices</h2><p>To see, correct or delete what you sent us, write to <a href="mailto:{BIZ["email"]}">{BIZ["email"]}</a> or call <a href="{TEL}">{BIZ["phone_display"]}</a>.</p></div>"""


def not_found():
    return page_hero("This page tapped out", "The address may have changed. Try one of these.", "Page not found") + section(
        '<div class="btn-row"><a class="btn" href="index.html">Home</a><a class="btn btn--dark" href="schedule.html">Schedule</a><a class="btn btn--dark" href="contact.html">Contact</a></div>')


# ---------------------------------------------------------------- shell
def url(path):
    return BASE + path.removesuffix("index.html")


def graph(path, title, desc, crumbs, extra):
    """One connected JSON-LD graph per page."""
    u, biz = url(path), BASE + "#academy"
    academy = {
        "@type": "SportsActivityLocation", "@id": biz, "name": BIZ["name"], "alternateName": ["SYF BJJ", "SYF Academy"], "url": BASE, "logo": BASE + "assets/brand/icon-512.png",
        "image": BASE + "assets/brand/og.jpg", "telephone": BIZ["phone_tel"], "email": BIZ["email"], "sameAs": [s[1] for s in SOCIAL], "hasMap": BIZ["maps"],
        "address": {"@type": "PostalAddress", "streetAddress": BIZ["street"], "addressLocality": BIZ["city"], "addressRegion": BIZ["region"], "postalCode": BIZ["zip"], "addressCountry": "US"}}
    page = {"@type": "WebPage", "@id": u + "#webpage", "url": u, "name": title, "description": desc, "inLanguage": "en-US", "isPartOf": {"@id": BASE + "#website"}, "about": {"@id": biz}}
    nodes = [academy, {"@type": "WebSite", "@id": BASE + "#website", "url": BASE, "name": BIZ["name"], "publisher": {"@id": biz}}, page]
    if path != "index.html":
        trail = [("Home", "index.html"), *crumbs, (title.split(" | ")[0], path)]
        nodes.append({"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": n, "name": l, "item": url(h)} for n, (l, h) in enumerate(trail, 1)]})
    if "faq" in extra:
        nodes.append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in extra["faq"]]})
    if "post" in extra:
        p = extra["post"]
        nodes.append({"@type": "BlogPosting", "headline": p["title"], "description": p["summary"], "image": BASE + "assets/brand/og.jpg", "datePublished": p["date"], "author": {"@id": biz}, "publisher": {"@id": biz}, "mainEntityOfPage": {"@id": u + "#webpage"}})
    if path == "events.html":
        nodes += [{"@type": "SportsEvent", "name": e["title"], "description": e["text"], "startDate": e["date"], "endDate": e.get("end", e["date"]), "location": {"@id": biz}, "organizer": {"@id": biz}} for e in EVENTS if not e.get("closed")]
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": nodes}, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def relink(page, path):
    """Links are written from the site root. Articles sit one folder down, and Apache shows the 404 page at any depth."""
    pre = "/" if path == "404.html" else "../" if path.startswith("blog/") else ""
    page = re.sub(r'((?:href|src)=")(?!https?:|tel:|mailto:|#)', rf"\1{pre}", page) if pre else page
    return page.replace(f'href="{pre}index.html"', f'href="{pre or "./"}"').replace("blog/index.html", "blog/") if LIVE else page


def shell(path, title, desc, crumbs, body, extra):
    def cur(h):
        return ' aria-current="page"' if h == path or (h == "blog/index.html" and path.startswith("blog/")) else ""

    items = []
    for n, h in NAV:
        if h:
            items.append(f'<li><a href="{h}"{cur(h)}>{n}</a></li>')
        else:
            on = " is-current" if any(t == path for _, t in SUB) else ""
            items.append(f'<li><button class="nav-parent{on}" type="button" aria-expanded="false">{n}{icon("chevron")}</button><ul class="subnav">'
                         + "".join(f'<li><a href="{t}"{cur(t)}>{l}</a></li>' for l, t in SUB) + "</ul></li>")
    robots = "index,follow,max-image-preview:large" if LIVE and path != "404.html" else "noindex"
    seo = "" if path == "404.html" else f"""<link rel="canonical" href="{url(path)}">
<meta property="og:url" content="{url(path)}">
<meta property="og:image" content="{BASE}assets/brand/og.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{BIZ["name"]} logo">
<meta name="twitter:card" content="summary_large_image">
{graph(path, title, desc, crumbs, extra)}
"""
    ga = f"""<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag("js",new Date());gtag("config","{GA_ID}");</script>
""" if GA_ID else ""
    links = lambda xs: "".join(f'<li><a href="{t}">{l}</a></li>' for l, t in xs)
    social = "".join(f'<li><a href="{u}" target="_blank" rel="noopener" aria-label="{n}">{icon(i)}</a></li>' for n, u, i in SOCIAL)
    return relink(f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="{robots}">
<meta name="theme-color" content="#0B0B0C">
<meta property="og:site_name" content="{BIZ["name"]}">
<meta property="og:type" content="{"article" if "post" in extra else "website"}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
{seo}<link rel="icon" href="favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="32x32" href="assets/brand/icon-32.png">
<link rel="apple-touch-icon" href="assets/brand/apple-touch-icon.png">
<link rel="manifest" href="site.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:wght@700;800&amp;family=Manrope:wght@400;600;700&amp;display=swap">
<link rel="stylesheet" href="assets/css/site.css?v={VERSION}">
{ga}</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header"><div class="container">
<a class="brand" href="index.html" aria-label="{BIZ["name"]}, home"><img src="assets/brand/logo.webp" width="785" height="301" alt="{BIZ["name"]}, Brazilian Jiu-Jitsu"></a>
<nav class="site-nav" id="site-nav" aria-label="Main"><ul class="nav-list">{"".join(items)}</ul></nav>
<a class="btn header-cta" href="contact.html">Free class</a>
<button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">{icon("menu", "icon-menu")}{icon("close", "icon-close")}<span class="label">Menu</span></button>
</div></header>
<main id="main">
{body}
</main>
<footer class="site-footer"><div class="container"><div class="footer-grid">
<div><img class="footer-logo" src="assets/brand/logo-round.webp" width="447" height="447" alt="" loading="lazy" decoding="async"><ul class="social">{social}</ul></div>
<div><h2>Train</h2><ul>{links(SUB[1:] + [("Schedule", "schedule.html"), ("Pricing", "pricing.html"), ("Summer camp", "summer-camp.html")])}</ul></div>
<div><h2>Academy</h2><ul>{links([("About", "about.html"), ("Events", "events.html"), ("Blog", "blog/index.html"), ("Contact", "contact.html")])}<li>{out_link(ZEN["login"], "Member login")}</li></ul></div>
<div><h2>Visit</h2><ul><li>{out_link(BIZ["maps"], f'{BIZ["street"]}<br>{BIZ["city"]}, {BIZ["region"]} {BIZ["zip"]}')}</li><li><a href="{TEL}">{BIZ["phone_display"]}</a></li><li><a href="mailto:{BIZ["email"]}">{BIZ["email"]}</a></li></ul></div>
</div><p class="footer-bottom">© {BUILD_DATE[:4]} {BIZ["name"]}. All rights reserved. <a href="privacy.html">Privacy policy</a></p></div></footer>
<div class="mobile-cta"><a class="btn btn--line" href="{TEL}">{icon("phone")} Call</a><a class="btn" href="contact.html">Free class</a></div>
<script src="assets/js/site.js?v={VERSION}" defer></script>
</body>
</html>
""", path)


T = " | SYF Academy"
PROG, BLOG = [("Programs", "programs.html")], [("Blog", "blog/index.html")]
# path, title, description, breadcrumb parents, content, extra structured data
PAGES = [
    ("index.html", "Brazilian Jiu-Jitsu in Brighton, MA" + T, "Brazilian Jiu-Jitsu in Brighton, Boston for men, women and kids. Classes seven days a week, black belt instruction and a free first class at SYF Academy.", [], home, {"faq": FAQ}),
    ("about.html", "About the Academy and Coaches" + T, "Meet Professor Bruno Braz, Kaio and the Submit Your Friend Academy team in Brighton, MA. A family-oriented Brazilian Jiu-Jitsu school.", [], about, {}),
    ("programs.html", "Jiu-Jitsu Programs for Adults, Women and Kids" + T, "Adult, women's, kids and no-gi Brazilian Jiu-Jitsu programs in Brighton, MA, plus private lessons. Beginners welcome.", [], programs, {}),
    ("schedule.html", "BJJ Class Schedule in Brighton, MA" + T, "Weekly Brazilian Jiu-Jitsu schedule in Brighton, MA: adults, women, kids and no-gi classes from early morning to evening, seven days a week.", [], schedule, {}),
    ("events.html", "Events and Class Calendar" + T, "Calendar of classes and events at Submit Your Friend Academy in Brighton, MA.", [], events, {}),
    ("pricing.html", "BJJ Prices and Memberships in Brighton, MA" + T, "Monthly jiu-jitsu memberships for adults and kids in Brighton, MA, from $150 a month. Family discount, drop-in option and a free first class.", [], pricing, {}),
    ("summer-camp.html", "Kids Summer Camp in Brighton, MA" + T, "Jiu-jitsu summer camp for kids at Submit Your Friend Academy in Brighton, MA. Leave your contact to hear when dates and prices are announced.", [], camp, {}),
    ("contact.html", "Book a Free BJJ Class in Brighton, MA" + T, "Book your free first jiu-jitsu class at 600 Washington St, Brighton, MA. Call (857) 251-8223 or send the form.", [], contact, {"faq": FAQ}),
    ("privacy.html", "Privacy Policy" + T, "How Submit Your Friend Academy handles the information you send through this website.", [], privacy, {}),
    ("blog/index.html", "Jiu-Jitsu Blog" + T, "News from Submit Your Friend Academy and practical advice for people starting Brazilian Jiu-Jitsu.", [], blog, {}),
    ("404.html", "Page Not Found" + T, "This page could not be found.", [], not_found, {}),
] + [(p["slug"] + ".html", p["seo"], p["desc"], PROG, lambda p=p: program(p), {"faq": p["faq"]}) for p in PROGRAMS
] + [(f'blog/{p["slug"]}.html', p["title"] + T, p["summary"], BLOG, lambda p=p: post(p), {"post": p}) for p in POSTS]


def htaccess():
    text = (HERE / "htaccess.txt").read_text(encoding="utf-8")
    host = BASE.split("/")[2]
    rule = f"""  RewriteCond %{{HTTPS}} !=on [OR]
  RewriteCond %{{HTTP_HOST}} !^{re.escape(host)}$ [NC]
  RewriteRule ^ https://{host}%{{REQUEST_URI}} [R=301,L,NE]""" if LIVE else "  # The HTTPS and host redirect is written here once LIVE is True in data.py."
    return text.replace("@@CANONICAL@@", rule)


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def self_check():
    assert markdown("# A\n\n1. x\n\n2. **y** <b>\n\nz [a](b.html) [c](javascript:1)") == '<h2>A</h2>\n<ol><li>x</li><li><strong>y</strong> &lt;b&gt;</li></ol>\n<p>z <a href="b.html">a</a> c</p>'
    assert (span("06:00", "07:00"), span("11:00", "12:00"), span("16:30", "17:15")) == ("6–7 am", "11 am–12 pm", "4:30–5:15 pm")
    assert list(SCHEDULE) == "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()
    for day, classes in SCHEDULE.items():
        assert classes == sorted(classes, key=lambda c: c[:1]) and all(a < b and re.fullmatch(r"\d\d:\d\d", a) and set(g.split()) <= {"adults", "women", "kids", "nogi"} for a, b, _, g in classes), f"data.py: check {day}"
    for e in EVENTS:
        assert e.get("title") and e.get("text") and date.fromisoformat(e["date"]) <= date.fromisoformat(e.get("end", e["date"])), f"data.py: check event {e}"
        assert re.match("https?://|$", e.get("link", "")), f"data.py: event link must start with https:// {e}"


if __name__ == "__main__":
    self_check()
    for path, title, desc, crumbs, fn, extra in PAGES:
        write(SITE / path, shell(path, title, desc, crumbs, fn(), extra))
    for old in (SITE / "blog").glob("*.html"):  # an article that was deleted or turned back into a draft
        if f"blog/{old.name}" not in {p[0] for p in PAGES}:
            old.unlink()
    listed = sorted((path, extra["post"]["date"] if "post" in extra else BUILD_DATE) for path, *_, extra in PAGES if path != "404.html")
    write(SITE / "sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"  <url><loc>{url(p)}</loc><lastmod>{d}</lastmod></url>\n" for p, d in listed) + "</urlset>\n")
    write(SITE / "robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n")
    write(SITE / ".htaccess", htaccess())
    write(SITE / "site.webmanifest", json.dumps({
        "name": BIZ["name"], "short_name": "SYF BJJ", "start_url": "./", "display": "browser", "background_color": "#FFFFFF", "theme_color": "#0B0B0C",
        "icons": [{"src": f"assets/brand/icon-{z}.png", "sizes": f"{z}x{z}", "type": "image/png"} for z in (192, 512)]}, indent=2) + "\n")
    print(f"built {len(PAGES)} pages into {SITE.name}/")
    for name, value in (("FORMSPREE_ID", FORMSPREE_ID), ("GA_ID", GA_ID), ("LIVE", LIVE)):
        if not value:
            print(f"  not set yet in data.py: {name}")
