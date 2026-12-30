"""Everything the academy may want to change: contact, schedule, prices, events, camp, coaches.

After any edit run:  python3 site-src/syf-bjj/build.py
Where each fact came from, and what is still unconfirmed: docs/RESEARCH.md
A value of None is shown on the site as "To be announced". Never fill one in by guessing.
"""

# ---------------------------------------------------------------- settings
BASE = "https://syf-bjj.com/"   # final address, with the last slash
LIVE = False                    # True only on launch day: removes noindex and turns on the HTTPS redirect
VERSION = "1.0.0"               # raise it when site.css or site.js changes, so browsers fetch the new file
BUILD_DATE = "2026-12-30"

FORMSPREE_ID = None   # CONFIGURE: this client's own form id, e.g. "abcdwxyz". Until then forms open the visitor's email app.
GA_ID = None          # CONFIGURE: this client's own GA4 id, e.g. "G-XXXXXXXXXX". Until then nothing is measured.

BIZ = {
    "name": "Submit Your Friend Academy",
    "short": "SYF Academy",
    "phone_display": "(857) 251-8223",
    "phone_tel": "+18572518223",
    "email": "info@syf-bjj.com",
    "street": "600 Washington St",
    "city": "Brighton",
    "region": "MA",
    "zip": "02135",
    "maps": "https://www.google.com/maps/search/?api=1&query=600+Washington+St%2C+Brighton%2C+MA+02135",
    "google": "https://www.google.com/maps/search/?api=1&query=Submit+Your+Friend+Brazilian+Jiujitsu+Academy&query_place_id=ChIJuUQuFfd544kR9hxjw9HMTIQ",
    "rating": "4.9",
    "reviews": "47",
    "rating_date": "December 2026",
}
SOCIAL = [
    ("Instagram", "https://www.instagram.com/syfabjj/", "instagram"),
    ("Facebook", "https://www.facebook.com/SYFBJJ", "facebook"),
]
_ZEN = "https://submityourfriendacademy.sites.zenplanner.com/"
ZEN = {"calendar": _ZEN + "calendar.cfm", "trial": _ZEN + "freeTrial.cfm", "signup": _ZEN + "sign-up-now.cfm", "login": _ZEN + "login.cfm"}

# ---------------------------------------------------------------- schedule
# (start, end, class, groups). 24-hour times. Groups drive the filter buttons: adults, women, kids, nogi.
SCHEDULE_UPDATED = "December 2026"
SCHEDULE = {
    "Monday": [
        ("06:00", "07:00", "Fundamentals", "adults"),
        ("07:00", "08:00", "Fundamentals", "adults"),
        ("08:00", "09:00", "Women's", "women"),
        ("12:00", "13:00", "No-Gi Fundamentals", "adults nogi"),
        ("16:30", "17:15", "Kids 4–6", "kids"),
        ("17:15", "18:15", "Kids 6–8 / Kids 9–12", "kids"),
        ("18:30", "19:45", "Fundamentals", "adults"),
        ("19:45", "20:45", "No-Gi Fundamentals", "adults nogi"),
    ],
    "Tuesday": [
        ("06:00", "07:00", "Fundamentals", "adults"),
        ("16:00", "16:45", "Kids 4–6", "kids"),
        ("17:00", "18:00", "Kids 6–8 / Kids 9–12", "kids"),
        ("18:00", "19:00", "Women's", "women"),
        ("19:00", "20:15", "Fundamentals", "adults"),
    ],
    "Wednesday": [
        ("06:00", "07:00", "No-Gi Fundamentals", "adults nogi"),
        ("07:00", "08:00", "No-Gi Fundamentals", "adults nogi"),
        ("08:00", "09:00", "No-Gi Women's", "women nogi"),
        ("12:00", "13:00", "Fundamentals", "adults"),
        ("16:30", "17:15", "Kids 4–6", "kids"),
        ("17:15", "18:15", "Boys 6–12 / Girls 6–12", "kids"),
        ("18:30", "19:45", "Fundamentals", "adults"),
        ("19:45", "20:45", "All Levels", "adults"),
    ],
    "Thursday": [
        ("06:00", "07:00", "Fundamentals", "adults"),
        ("16:00", "16:45", "No-Gi Kids 4–6", "kids nogi"),
        ("17:00", "18:00", "No-Gi Boys 6–12 / Girls 6–12", "kids nogi"),
        ("18:30", "19:45", "Fight Class", "adults"),
    ],
    "Friday": [
        ("06:00", "07:00", "Fundamentals", "adults"),
        ("07:00", "08:00", "Fundamentals", "adults"),
        ("08:00", "09:00", "Women's", "women"),
        ("12:00", "13:00", "Fundamentals", "adults"),
        ("16:30", "17:15", "Kids 4–6", "kids"),
        ("17:15", "18:15", "Kids 6–8 / Kids 9–12", "kids"),
        ("18:30", "19:30", "Fundamentals", "adults"),
        ("19:00", "20:00", "No-Gi Fundamentals", "adults nogi"),
    ],
    "Saturday": [
        ("08:30", "10:00", "All Levels", "adults"),
        ("10:00", "11:00", "Kids 6–12", "kids"),
    ],
    "Sunday": [
        ("10:00", "11:00", "All Levels", "adults"),
        ("11:00", "12:00", "No-Gi Fundamentals", "adults nogi"),
        ("11:00", "12:00", "Kids 6–12", "kids"),
    ],
}
PRIVATE_DAYS = ["Tuesday", "Thursday", "Saturday", "Sunday"]   # "Private lessons available" on the published schedule

# ---------------------------------------------------------------- events
# One dict per event. Past ones leave the page by themselves. "closed": True marks a day without classes.
#   {"date": "2027-03-06", "end": "2027-03-07", "time": "10 am – 2 pm", "title": "Seminar", "text": "One sentence.", "link": "https://..."}
#   {"date": "2027-05-31", "title": "Memorial Day", "text": "No classes today.", "closed": True}
# Required: date, title, text. The rest is optional.
EVENTS = []

# ---------------------------------------------------------------- prices
# (name, monthly price in dollars, short description, highlighted)
PLANS = {
    "Adults": [
        ("Adults Basic", 150, "Up to 3 days a week, with more than one class a day.", False),
        ("Adults Unlimited", 175, "Unlimited training, weekends included.", True),
    ],
    "Kids": [
        ("Kids Basic", 150, "Up to 3 days a week, weekends included.", False),
        ("Kids Unlimited", 170, "Unlimited training, weekends included.", True),
    ],
}
FAMILY_DISCOUNT = 10
OTHER_PRICES = [
    ("Free first class", "$0", "Men, women and kids. No experience needed."),
    ("Drop-in", "$30", "For visitors and occasional training."),
    ("12-month adult membership", "$1,440", "Unlimited classes."),
    ("Family rate, Adults Basic", "$140 / month", "3 classes per week."),
    ("Family rate, Kids Basic", "$140 / month", "3 classes per week."),
    ("Family rate, Kids Unlimited", "$160 / month", "Unlimited classes."),
    ("Private lessons", None, "Offered Tuesday, Thursday, Saturday and Sunday."),
]

# ---------------------------------------------------------------- summer camp
CAMP = {"Dates": None, "Hours": None, "Ages": None, "Price": None, "What to bring": None}

# ---------------------------------------------------------------- coaches
COACHES = [
    ("Bruno Braz", "Professor, head instructor", "Black belt",
     "Professor Bruno leads the academy. He has trained and competed internationally for years, and he teaches technique together with confidence, discipline and a strong mindset."),
    ("Kaio", "Kids head instructor", "Black belt",
     "Kaio has trained with Professor Bruno since he was 10 and began teaching here at 16. In July 2026 he became the academy's 11th black belt."),
]

# ---------------------------------------------------------------- programs
# slug, menu name, page title, lead, paragraphs, bullets, schedule filter, FAQ
PROGRAMS = [
    {"slug": "adults", "name": "Adults", "card": "Fundamentals and all-levels classes from 6 am to the evening.",
     "title": "Adult jiu-jitsu in Brighton", "seo": "Adult Brazilian Jiu-Jitsu Classes in Brighton, MA",
     "desc": "Adult Brazilian Jiu-Jitsu in Brighton, MA. Fundamentals and all-levels classes seven days a week, morning, noon and evening. First class free.",
     "lead": "Start with Fundamentals, stay for the people. Classes run seven days a week.",
     "text": ["Fundamentals is where everyone begins: takedowns, positions, escapes and submissions, taught step by step. You do not need to be in shape first, and you do not need to know anyone.",
              "All Levels classes mix newer and experienced students. Fight Class runs on Thursday evenings; ask a coach when you are ready to join it."],
     "points": ["Early morning, lunch-hour and evening classes", "Self-defense, fitness and a skill you keep building", "A path to competition for those who want one"],
     "filter": "adults",
     "faq": [("Do I need experience?", "No. Beginners are welcome, and your first class is free."),
             ("Which class should I try first?", "Fundamentals. It runs Monday to Friday, and you can pick a time on the schedule."),
             ("What should I wear?", "Tell us which class you picked and we will let you know what to bring.")]},
    {"slug": "womens", "name": "Women", "card": "Self-defense and jiu-jitsu, in a class of women.",
     "title": "Women's jiu-jitsu and self-defense", "seo": "Women's Jiu-Jitsu and Self-Defense in Brighton, MA",
     "desc": "Women's Brazilian Jiu-Jitsu and self-defense classes in Brighton, MA. Four classes a week, beginners welcome, first class free.",
     "lead": "Practical self-defense built on the core principles of Brazilian Jiu-Jitsu.",
     "text": ["Jiu-jitsu relies on leverage and timing rather than size, which is why it works for self-defense. In the women's class you learn how to stay calm, protect yourself and get out of bad positions.",
              "Four classes a week, in the morning and on Tuesday evening, including one without the gi."],
     "points": ["Get out of dangerous situations", "Protect yourself against someone coming at you", "Build speed, coordination and everyday confidence"],
     "filter": "women",
     "faq": [("Is it only for beginners?", "No. New and experienced students train together, each at their own pace."),
             ("Can I join the other adult classes too?", "Ask us when you visit. We will help you put together a week that fits your membership.")]},
    {"slug": "kids", "name": "Kids", "card": "Ages 4 to 12, grouped by age, with classes every day of the week.",
     "title": "Kids jiu-jitsu in Brighton", "seo": "Kids Jiu-Jitsu Classes in Brighton, MA (Ages 4–12)",
     "desc": "Kids Brazilian Jiu-Jitsu in Brighton, MA for ages 4 to 12. Classes seven days a week with a black belt kids head instructor. First class free.",
     "lead": "Confidence, respect and a strong stance against bullying, taught on the mat.",
     "text": ["Children learn to fall safely, to control a partner without hurting anyone and to keep trying after a bad round. The values matter as much as the technique: work ethic, teamwork, courage, compassion and respect.",
              "Classes are grouped by age. Peewees are 4 to 6. Juniors are 6 to 12, split on some days into 6–8 and 9–12, and on others into boys and girls. Kaio, our kids head instructor, is a black belt who started training with Professor Bruno at 10."],
     "points": ["Peewees: ages 4–6, 45-minute classes", "Juniors: ages 6–12, one-hour classes", "Separate waiting area for parents"],
     "filter": "kids",
     "faq": [("My child is 6. Which group?", "Both groups take 6-year-olds. Come to the free class and the coach will suggest the right one."),
             ("Can my child train every day?", "Yes, with the Kids Unlimited plan. Kids classes run seven days a week."),
             ("Is there a program when school is out?", "See the summer camp page. Dates and prices are announced there once confirmed.")]},
    {"slug": "no-gi", "name": "No-Gi", "card": "Faster pace, no uniform, same principles.",
     "title": "No-gi jiu-jitsu in Brighton", "seo": "No-Gi Jiu-Jitsu Classes in Brighton, MA",
     "desc": "No-gi Brazilian Jiu-Jitsu in Brighton, MA for adults, women and kids. Fundamentals classes for beginners. First class free.",
     "lead": "Jiu-jitsu without the uniform: quicker, more movement, fewer grips.",
     "text": ["Without a jacket to hold on to, you control people with position, hooks and timing. The pace goes up and so does the fun.",
              "Most of our no-gi classes are Fundamentals, so you can start here with no experience. There are no-gi classes for women and kids too."],
     "points": ["Agility, movement and adaptability", "Beginner-friendly Fundamentals format", "A good complement to gi training"],
     "filter": "nogi",
     "faq": [("Should I start with gi or no-gi?", "Either works. Try one of each and keep the one that makes you want to come back."),
             ("What do I wear?", "Fitted athletic clothes without zippers or pockets are the usual choice for no-gi. Ask us if you are not sure.")]},
]

FAQ = [
    ("Is the first class really free?", "Yes. Pick a time on the booking page or send us the form, and come try it."),
    ("I have never done a martial art. Is that okay?", "Yes. Most people start with zero experience. Fundamentals classes are made for that."),
    ("How do I get there?", "We are at 600 Washington St in Brighton, close to public transportation, with free public parking."),
    ("Are there showers?", "Yes: two showers, two changing rooms and two bathrooms."),
    ("Do you charge for belts and stripes?", "No. The academy does not charge for stripes or belt promotions."),
]
