"""Settings and contact data.

Everything else (schedule, prices, events, notices, gallery, coaches, programs, questions, summer camp, blog) is edited
in the panel, /admin/. A new installation starts from syf-bjj/admin/storage/default.json.
After any edit here run:  python3 site-src/syf-bjj/build.py
"""

# ---------------------------------------------------------------- settings
BASE = "https://syf-bjj.com/"   # final address, with the last slash
LIVE = False                    # True only on launch day: removes noindex and turns on the HTTPS redirect
VERSION = "1.1.1"               # raise it when site.css or site.js changes, so browsers fetch the new file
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
