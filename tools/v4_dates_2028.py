#!/usr/bin/env python3
"""
The tour dates of 14 Dec 2026 (owner: "the Kenya tour and Panchgani one have to go to 2028, and the first one is India
in spring with 2 dates 15th March both running for 10 days back to back; the ones in autumn retain their dates"):

    India      Tour 1 15 to 24 Mar 2027, Tour 2 25 Mar to 3 Apr 2027   (were 15 to 24 Apr, 25 Apr to 4 May 2027)
               Tour 3 21 to 30 Oct 2027, Tour 4 3 to 12 Nov 2027        (unchanged)
    Kenya      18 to 29 Jan 2028, 1 to 12 Feb 2028                      (were 2027; same days, a year later)
    Panchgani  14 to 21 Feb 2028                                        (was 2027)

So the season now runs from India in March 2027 to Panchgani in February 2028. The 14-month lines (the home opening,
the home departures, the expeditions page) keep their 14 months and start in March 2027 (Mar 2027 to Apr 2028), so
every departure and Kenya's season fit; the places fly in date order: India, Kazakhstan, Peru, Kenya, Panchgani, and
the home opening now opens on India.

What this changes:
  - the dates in every v4 page that states them (the trip pages, every episode's "Fly With Us", About, Book, Enquire,
    the sitemap page) and in the generators and sources that write them (the home opening and departures samples,
    tools/v4_panchgani.py, v4_expeditions.py, v2_episode.py, v4_pass.py, v4_book.py, v2_fly_options.py,
    v4_trip_calm.py, smoke.py), plus the India description fact in tools/data/v4_facts.json;
  - the episodes' "Fly With Us": India, the sooner trip now, first;
  - the season bands on the India, Kenya and Panchgani pages (2028 is a leap year: February has 29 days);
  - the home opening (sample): India first (scene, headline, trip card, radio, preload, the order it flies), the
    route's bars and names on the new line, its months and the year tick; the departures (sample): the rows in date
    order, their bars, the gaps, the months, today's place on the new line.
Not changed: the speed record pages (record-*.html), which tie the attempt to Kenya's 2027 window: the owner decides
that separately. Then run tools/v4_panchgani.py, tools/v4_expeditions_final.py, tools/v4_home_opening.py and
tools/v4_home_departures.py, and the build. Idempotent: run twice, the second run changes nothing.

    python3 tools/v4_dates_2028.py
"""
import calendar
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V4 = os.path.join(ROOT, "prototypes", "v4")

# ---------------------------------------------------------------- the words, most specific first
TEXT = [
    # Kenya, a year later
    ("29 January</time> 2027", "29 January</time> 2028"),
    ("12 February</time> 2027", "12 February</time> 2028"),
    ("21 February</time> 2027", "21 February</time> 2028"),
    ('">24 April</time> 2027', '">24 March</time> 2027'),
    ('">25 April</time> to', '">25 March</time> to'),
    ('">4 May</time> 2027', '">3 April</time> 2027'),
    ("18 to 29 January and 1 to 12 February 2027", "18 to 29 January and 1 to 12 February 2028"),
    ("18 to 29 Jan, 1 to 12 Feb 2027", "18 to 29 Jan, 1 to 12 Feb 2028"),
    ("18 to 29 Jan 2027", "18 to 29 Jan 2028"),
    ("1 to 12 Feb 2027", "1 to 12 Feb 2028"),
    ("18 to 29 January 2027", "18 to 29 January 2028"),
    ("1 to 12 February 2027", "1 to 12 February 2028"),
    ("18+to+29+January+2027", "18+to+29+January+2028"),
    ("1+to+12+February+2027", "1+to+12+February+2028"),
    ("18 Jan to 12 Feb 2027", "18 Jan to 12 Feb 2028"),
    ("Next departure 18 Jan 2027", "Next departure 18 Jan 2028"),
    ("Kerio Valley, January and February 2027", "Kerio Valley, January and February 2028"),
    ("Jan, Feb 2027", "Jan, Feb 2028"),
    ('"2027-01-18"', '"2028-01-18"'), ('"2027-01-29"', '"2028-01-29"'),
    ('"2027-02-01"', '"2028-02-01"'), ('"2027-02-12"', '"2028-02-12"'),
    ('data-starts="2027-01-18 2027-02-01"', 'data-starts="2028-01-18 2028-02-01"'),
    # Panchgani, a year later
    ("14 to 21 February 2027", "14 to 21 February 2028"),
    ("14 to 21 Feb 2027", "14 to 21 Feb 2028"),
    ("14+to+21+February+2027", "14+to+21+February+2028"),
    ("Next departure 14 Feb 2027", "Next departure 14 Feb 2028"),
    ("Sahyadri hills, February 2027", "Sahyadri hills, February 2028"),
    ("8 days, February 2027", "8 days, February 2028"),
    ("<b>Panchgani</b><small>February 2027</small>", "<b>Panchgani</b><small>February 2028</small>"),
    ("Panchgani<small>February 2027</small>", "Panchgani<small>February 2028</small>"),
    ('"img/panchgani/plateau-thumb.webp", "sub": "February 2027"', '"img/panchgani/plateau-thumb.webp", "sub": "February 2028"'),
    ('"2027-02-14"', '"2028-02-14"'), ('"2027-02-21"', '"2028-02-21"'),
    ('data-starts="2027-02-14"', 'data-starts="2028-02-14"'),
    ('"startDate": "2027-02-14", "endDate": "2027-02-21"', '"startDate": "2028-02-14", "endDate": "2028-02-21"'),
    ('"startDate":"2027-02-14","endDate":"2027-02-21"', '"startDate":"2028-02-14","endDate":"2028-02-21"'),
    # India's spring, a month earlier: 15 to 24 March, then 25 March to 3 April
    ("15 to 24 April, 25 April to 4 May, 21 to 30 October", "15 to 24 March, 25 March to 3 April, 21 to 30 October"),
    ("15 to 24 April 2027", "15 to 24 March 2027"),
    ("25 April to 4 May 2027", "25 March to 3 April 2027"),
    ("15 to 24 April and 25 April to 4 May", "15 to 24 March and 25 March to 3 April"),
    ("15 to 24 April", "15 to 24 March"),
    ("25 April to 4 May", "25 March to 3 April"),
    ("15+to+24+April+2027", "15+to+24+March+2027"),
    ("25+April+to+4+May+2027", "25+March+to+3+April+2027"),
    ("15 to 24 Apr, 25 Apr to 4 May", "15 to 24 Mar, 25 Mar to 3 Apr"),
    ("15 to 24 Apr 2027", "15 to 24 Mar 2027"),
    ("25 Apr to 4 May 2027", "25 Mar to 3 Apr 2027"),
    ("15 to 24 Apr", "15 to 24 Mar"),
    ("25 Apr to 4 May", "25 Mar to 3 Apr"),
    ("Next departure 15 Apr 2027", "Next departure 15 Mar 2027"),
    ("<b>15 Apr 2027</b>", "<b>15 Mar 2027</b>"),
    ("Arrive 15 Apr &middot; eight flying days, 16 to 23 Apr &middot; leave 24 Apr",
     "Arrive 15 Mar &middot; eight flying days, 16 to 23 Mar &middot; leave 24 Mar"),
    ("Arrive 25 Apr &middot; eight flying days, 26 Apr to 3 May &middot; leave 4 May",
     "Arrive 25 Mar &middot; eight flying days, 26 Mar to 2 Apr &middot; leave 3 Apr"),
    ("back to back from 15 April to 4 May", "back to back from 15 March to 3 April"),
    ("first departure on 15 April", "first departure on 15 March"),
    ("April to May, October to November", "March to April, October to November"),
    ("Four departures in 2027, in April, May, October and November", "Four departures in 2027, in March, April, October and November"),
    ("April and May, and October and November 2027", "March and April, and October and November 2027"),
    ("Apr, May, Oct, Nov", "Mar, Apr, Oct, Nov"),
    ('"2027-04-15"', '"2027-03-15"'), ('"2027-04-24"', '"2027-03-24"'),
    ('"2027-04-25"', '"2027-03-25"'), ('"2027-05-04"', '"2027-04-03"'),
    ('data-starts="2027-04-15 2027-04-25 2027-10-21 2027-11-03"', 'data-starts="2027-03-15 2027-03-25 2027-10-21 2027-11-03"'),
    ("(2027, 4, 15, 24), (2027, 4, 25, 4)", "(2027, 3, 15, 24), (2027, 3, 25, 3)"),
    ("(2027, 1, 18, 29), (2027, 2, 1, 12)", "(2028, 1, 18, 29), (2028, 2, 1, 12)"),
    ("(2027, 2, 14, 21)", "(2028, 2, 14, 21)"),
]

# the India page: its spring band is March and April now (61 days, as April and May were: the tours keep their places)
INDIA_BAND = [('<i class="kdates-tick" style="--p:49.18"></i>\n<i class="kdates-tour" style="--a:22.95',
               '<i class="kdates-tick" style="--p:50.82"></i>\n<i class="kdates-tour" style="--a:22.95'),
              ('<span style="--p:0">Apr</span><span style="--p:49.18">May</span>',
               '<span style="--p:0">Mar</span><span style="--p:50.82">Apr</span>')]
# Kenya's band, December 2027 to March 2028: 122 days with February's 29
KENYA_BAND = [('<i class="kdates-tick" style="--p:25.62"></i><i class="kdates-tick" style="--p:51.24"></i><i class="kdates-tick" style="--p:74.38"></i>',
               '<i class="kdates-tick" style="--p:25.41"></i><i class="kdates-tick" style="--p:50.82"></i><i class="kdates-tick" style="--p:74.59"></i>'),
              ('<i class="kdates-tour" style="--a:39.67;--w:9.92;--i:0">', '<i class="kdates-tour" style="--a:39.34;--w:9.84;--i:0">'),
              ('<i class="kdates-tour" style="--a:51.24;--w:9.92;--i:1">', '<i class="kdates-tour" style="--a:50.82;--w:9.84;--i:1">'),
              ('<span style="--p:25.62">Jan</span><span style="--p:51.24">Feb</span><span style="--p:74.38">Mar</span>',
               '<span style="--p:25.41">Jan</span><span style="--p:50.82">Feb</span><span style="--p:74.59">Mar</span>')]
# Panchgani's band (its generator), November 2027 to March 2028: 152 days
PANCH_BAND = [('<i class="kdates-tick" style="--p:19.87"></i><i class="kdates-tick" style="--p:40.4"></i><i class="kdates-tick" style="--p:60.93"></i><i class="kdates-tick" style="--p:79.47"></i>',
               '<i class="kdates-tick" style="--p:19.74"></i><i class="kdates-tick" style="--p:40.13"></i><i class="kdates-tick" style="--p:60.53"></i><i class="kdates-tick" style="--p:79.61"></i>'),
              ('<i class="kdates-tour" style="--a:69.54;--w:5.3;--i:0">', '<i class="kdates-tour" style="--a:69.08;--w:5.26;--i:0">'),
              ('<span style="--p:19.87">Dec</span><span style="--p:40.4">Jan</span><span style="--p:60.93">Feb</span><span style="--p:79.47">Mar</span>',
               '<span style="--p:19.74">Dec</span><span style="--p:40.13">Jan</span><span style="--p:60.53">Feb</span><span style="--p:79.61">Mar</span>')]

# ---------------------------------------------------------------- the 14-month line: March 2027 to April 2028
Y0, M0, N = 2027, 3, 14


def frac(y, m, d, end=False):
    i = (y - Y0) * 12 + (m - M0)
    return (i + (d if end else d - 1) / float(calendar.monthrange(y, m)[1])) / N * 100


def bar(y, m, d0, y1, m1, d1):
    a, b = frac(y, m, d0), frac(y1, m1, d1, end=True)
    return a, b - a


def f2(v):
    return ("%.2f" % v).rstrip("0").rstrip(".")


# the departures in date order: (dest, label, plan, (y, m, d0), (y1, m1, d1))
DEPS = [("india", "India Tour 1", False, (2027, 3, 15), (2027, 3, 24)),
        ("india", "India Tour 2", False, (2027, 3, 25), (2027, 4, 3)),
        ("kazakhstan", "Kazakhstan", True, (2027, 6, 1), (2027, 6, 30)),
        ("india", "India Tour 3", False, (2027, 10, 21), (2027, 10, 30)),
        ("india", "India Tour 4", False, (2027, 11, 3), (2027, 11, 12)),
        ("peru", "Peru", True, (2027, 11, 1), (2027, 11, 30)),
        ("kenya", "Kenya Tour 1", False, (2028, 1, 18), (2028, 1, 29)),
        ("kenya", "Kenya Tour 2", False, (2028, 2, 1), (2028, 2, 12)),
        ("panchgani", "Panchgani", False, (2028, 2, 14), (2028, 2, 21))]
BARS = [(d, plan) + bar(*a, *b) for d, _, plan, a, b in DEPS]


def centre(dest, first=None):
    bs = [(a, w) for d, p, a, w in BARS if d == dest][:first]
    return (bs[0][0] + bs[-1][0] + bs[-1][1]) / 2


X = {"india": centre("india", 2), "kazakhstan": centre("kazakhstan"), "peru": centre("peru"),
     "kenya": centre("kenya"), "panchgani": centre("panchgani")}
ORDER = ["india", "kazakhstan", "peru", "kenya", "panchgani"]


def months(tag_open="<li>", tag_close="</li>"):
    out = []
    for k in range(N):
        y, m = Y0 + (M0 - 1 + k) // 12, (M0 - 1 + k) % 12 + 1
        a = calendar.month_abbr[m]
        em = ("<em> %d</em>" % y) if (k == 0 or m == 1) else ""
        out.append('%s%s<span class="l">%s</span>%s%s' % (tag_open, a[0], a[1:], em, tag_close))
    return "".join(out)


OLD_MONTHS = ('<li>O<span class="l">ct</span><em> 2026</em></li><li>N<span class="l">ov</span></li><li>D<span class="l">ec</span></li>'
              '<li>J<span class="l">an</span><em> 2027</em></li><li>F<span class="l">eb</span></li><li>M<span class="l">ar</span></li>'
              '<li>A<span class="l">pr</span></li><li>M<span class="l">ay</span></li><li>J<span class="l">un</span></li><li>J<span class="l">ul</span></li>'
              '<li>A<span class="l">ug</span></li><li>S<span class="l">ep</span></li><li>O<span class="l">ct</span></li><li>N<span class="l">ov</span></li>')


def rd(p):
    return open(p, encoding="utf-8").read()


def wr(p, s, old):
    if s != old:
        open(p, "w", encoding="utf-8").write(s)
        print("  " + os.path.relpath(p, ROOT))
        return 1
    return 0


def need(s, old, new, where):
    """Replace exactly; stop if neither the old nor the new text is there (the page moved under us)."""
    if old in s:
        return s.replace(old, new)
    if new in s:
        return s
    raise SystemExit("v4_dates_2028: %s: not found: %s" % (where, old[:90]))


def text(s):
    for a, b in TEXT:
        s = s.replace(a, b)
    return s


FLY = re.compile(r'( *)(<a class="ep2-fly-row" href="\.\./destinations/kenya\.html">[^\n]*</a>)\n'
                 r'( *)(<a class="ep2-fly-row" href="\.\./destinations/india\.html">[^\n]*</a>)\n')


# ---------------------------------------------------------------- the home opening (its sample)
def opening(s):
    w = "samples/opening"
    s = need(s, '<link rel="preload" as="image" href="kenya-9492-ground.webp" type="image/webp">\n<link rel="preload" as="image" href="kenya-9492-wing.webp" type="image/webp">',
             '<link rel="preload" as="image" href="india-ground.webp" type="image/webp">\n<link rel="preload" as="image" href="india-wing.webp" type="image/webp">', w)
    # the first scene: India
    s = need(s, '<div class="scene sw is-on pushes" data-dest="kenya">', '<div class="scene sw pushes" data-dest="kenya">', w)
    s = need(s, '<img src="kenya-9492-ground.jpg" width="2000" height="1333" alt="" fetchpriority="high">',
             '<img src="kenya-9492-ground.jpg" width="2000" height="1333" alt="" loading="lazy">', w)
    s = need(s, 'alt="Three paragliders, yellow, red and orange, over a valley in Kenya" fetchpriority="high">',
             'alt="Three paragliders, yellow, red and orange, over a valley in Kenya" loading="lazy">', w)
    s = need(s, '<div class="scene sw" data-dest="india">\n      <div class="layer ground" aria-hidden="true"><img src="india-ground.webp" width="1600" height="1067" alt="" loading="lazy"></div>\n      <div class="layer shadow" aria-hidden="true"><img src="india-wing.webp" width="409" height="539" alt="" loading="lazy"></div>',
             '<div class="scene sw is-on" data-dest="india">\n      <div class="layer ground" aria-hidden="true"><img src="india-ground.webp" width="1600" height="1067" alt="" fetchpriority="high"></div>\n      <div class="layer shadow" aria-hidden="true"><img src="india-wing.webp" width="409" height="539" alt=""></div>', w)
    s = need(s, 'alt="A pilot under a red wing above snow-covered mountains in India" loading="lazy">',
             'alt="A pilot under a red wing above snow-covered mountains in India" fetchpriority="high">', w)
    s = need(s, '<span class="caption sw is-on" data-dest="kenya"', '<span class="caption sw" data-dest="kenya"', w)
    s = need(s, '<span class="caption sw" data-dest="india"', '<span class="caption sw is-on" data-dest="india"', w)
    s = need(s, '<span class="hl sw is-on" data-dest="kenya"', '<span class="hl sw" data-dest="kenya"', w)
    s = need(s, '<span class="hl sw" data-dest="india">', '<span class="hl sw is-on" data-dest="india">', w)
    s = need(s, '<article class="trip sw" data-dest="india"', '<article class="trip sw is-on" data-dest="india"', w)
    s = need(s, '<article class="trip sw is-on" data-dest="kenya"', '<article class="trip sw" data-dest="kenya"', w)
    s = need(s, '<span class="hint-w">Point at the name: a second view of Kenya</span>',
             '<span class="hint-w"></span>', w)   # the script writes it on load (setFine); empty keeps the translations whole
    # the route: bars, names (in date order), months, the year tick
    s = route(s, w)
    s = need(s, "left:calc(300% / 14)", "left:calc(1000% / 14)", w)
    # the script: where each name sits, the order they fly, where it starts
    for k in ORDER:
        s = re.sub(r"(\n    %s: \{[^\n]*(?:\n[^\n]*?){0,3}?x: )[0-9.]+" % k, lambda m: m.group(1) + f2(X[k]), s, count=1)
    s = need(s, "var ORDER = ['kenya', 'panchgani', 'india', 'kazakhstan', 'peru'];   /* the order they fly, October 2026 to November 2027 */",
             "var ORDER = ['india', 'kazakhstan', 'peru', 'kenya', 'panchgani'];   /* the order they fly, March 2027 to February 2028 */", w)
    s = need(s, "var active = 'kenya', target = 'kenya';", "var active = 'india', target = 'india';", w)
    s = need(s, "radios.forEach(function (r) { r.checked = r.value === 'kenya'; });",
             "radios.forEach(function (r) { r.checked = r.value === 'india'; });", w)
    s = need(s, "g.load('kenya', function () {", "g.load('india', function () {", w)
    return s


TP = {"india": ("tp", "Bir Billing, March and April, and October and November 2027"),
      "kazakhstan": ("tp lt-m", "the steppe, planned for June 2027"),
      "peru": ("tp", "Lima and the Andes, planned for November 2027"),
      "kenya": ("tp", "Kerio Valley, January and February 2028"),
      "panchgani": ("tp lt", "Sahyadri hills, February 2028")}
NAMES = {"india": "India", "kazakhstan": "Kazakhstan", "peru": "Peru", "kenya": "Kenya", "panchgani": "Panchgani"}


def route(s, w):
    m = re.search(r'( *)<i class="rt-bar" data-dest="kenya" style="left:25\.35%.*?<label class="tp end" for="tp-peru"[^\n]*</label>\n', s, re.S)
    if not m:
        if '<label class="tp" for="tp-india" style="--x:%s%%;--n:0">' % f2(X["india"]) in s:
            return s
        raise SystemExit("v4_dates_2028: %s: the route is not where it was" % w)
    pad = "        "
    rows = []
    for i, (d, plan, a, wd) in enumerate(BARS):
        rows.append('%s<i class="rt-bar%s" data-dest="%s" style="left:%s%%;width:%s%%" aria-hidden="true"></i>'
                    % (m.group(1) if i == 0 else pad, " plan" if plan else "", d, f2(a), f2(wd)))
    for n, k in enumerate(ORDER):
        cls, sr = TP[k]
        rows.append('%s<input type="radio" name="dest" id="tp-%s" value="%s" autocomplete="off"%s><label class="%s" for="tp-%s" '
                    'style="--x:%s%%;--n:%d"><span class="tp-n">%s</span><i class="tp-r"></i><span class="sr">, %s</span></label>'
                    % (pad, k, k, " checked" if k == "india" else "", cls, k, f2(X[k]), n, NAMES[k], sr))
    s = s[:m.start()] + "\n".join(rows) + "\n" + s[m.end():]
    s = need(s, OLD_MONTHS, months(), w)
    s = s.replace("<legend>Choose a trip on the season, October 2026 to November 2027</legend>",
                  "<legend>Choose a trip on the season, March 2027 to February 2028</legend>")
    return s


# ---------------------------------------------------------------- the home departures (their sample)
def departures(s):
    w = "samples/departures"
    a = s.index("<!-- ======================= DEPARTURES:")
    head, sec = s[:a], s[a:]
    # the line's bars
    m = re.search(r'( *)<i class="rt-bar" data-dest="kenya" data-i="0" style="left:25\.35%.*?data-dest="peru" data-i="8"[^\n]*\n', sec, re.S)
    if m:
        pad = m.group(1)
        lines = ['%s<i class="rt-bar%s" data-dest="%s" data-i="%d" style="left:%s%%;width:%s%%"></i>'
                 % (pad, " plan" if plan else "", d, i, f2(a), f2(wd)) for i, (d, plan, a, wd) in enumerate(BARS)]
        sec = sec[:m.start()] + "\n".join(lines) + "\n" + sec[m.end():]
    elif 'data-dest="india" data-i="0" style="left:%s%%' % f2(BARS[0][2]) not in sec:
        raise SystemExit("v4_dates_2028: %s: the line's bars are not where they were" % w)
    sec = need(sec, OLD_MONTHS, months(), w)
    sec = need(sec, ".sl-line .rt-ticks::after{content:\"\";position:absolute;left:calc(300% / 14)",
               ".sl-line .rt-ticks::after{content:\"\";position:absolute;left:calc(1000% / 14)", w)
    # the rows, in date order, with the gaps between them
    rows = dict((r.group(1), r.group(0)) for r in re.finditer(r'<li class="sl-row(?: plan)?" data-dest="[a-z]+" data-i="\d" style="[^"]*">.*?<span class="sl-dates" data-l="Dates">([^<]*)</span>.*?</li>', sec))
    rows = {text(k): text(v) for k, v in rows.items()}
    want = ["15 to 24 Mar 2027", "25 Mar to 3 Apr 2027", "June 2027", "21 to 30 Oct 2027", "3 to 12 Nov 2027",
            "November 2027", "18 to 29 Jan 2028", "1 to 12 Feb 2028", "14 to 21 Feb 2028"]
    ol = re.search(r'(    <ol class="sl-rows">\n)(.*?)(\n    </ol>)', sec, re.S)
    if not all(k in rows for k in want):
        raise SystemExit("v4_dates_2028: %s: the rows are not what they were: %s" % (w, sorted(rows)))
    out = []
    for i, k in enumerate(want):
        r = rows[k]
        a, wd = BARS[i][2], BARS[i][3]
        r = re.sub(r'data-i="\d" style="--l:[^;]*;--w:[^"]*"', 'data-i="%d" style="--l:%s%%;--w:%s%%"' % (i, f2(a), f2(wd)), r, count=1)
        if k == "June 2027":
            out.append('      <li class="sl-gap" aria-hidden="true">May</li>')
        if k == "21 to 30 Oct 2027":
            out.append('      <li class="sl-gap" aria-hidden="true">Jul, Aug, Sep</li>')
        if k == "18 to 29 Jan 2028":
            out.append('      <li class="sl-gap" aria-hidden="true">Dec</li>')
        out.append("      " + r)
    sec = sec[:ol.start(2)] + "\n".join(out) + sec[ol.end(2):]
    sec = need(sec, '<p class="sl-gap" aria-hidden="true">Nov, Dec</p>', '<p class="sl-gap" aria-hidden="true">Jan, Feb</p>', w)
    sec = need(sec, 'class="kit-band sl" data-lit="kenya"', 'class="kit-band sl" data-lit="india"', w)
    sec = need(sec, "/* today on the 14 months, Oct 2026 = 0, Nov 2027 = 1, as the opening measures it */\n  var now = new Date(), mi = (now.getFullYear() - 2026) * 12 + now.getMonth() - 9;",
               "/* today on the 14 months, Mar 2027 = 0, Apr 2028 = 1, as the opening measures it */\n  var now = new Date(), mi = (now.getFullYear() - 2027) * 12 + now.getMonth() - 2;", w)
    sec = need(sec, "if (td && mi >= 0 && mi < 14) td.textContent", "if (td && mi < 14) td.textContent", w)
    return head + sec


# ---------------------------------------------------------------- the expeditions generator
def expeditions(s):
    w = "tools/v4_expeditions.py"
    s = need(s, 'deps=[(2028, 1, 18, 29), (2028, 2, 1, 12)], season=((2026, 12), (2027, 3)), pick="Jan, Feb", lab="r",',
             'deps=[(2028, 1, 18, 29), (2028, 2, 1, 12)], season=((2027, 12), (2028, 3)), pick="Jan, Feb", lab="r",', w)
    s = need(s, "# the year: October 2026 to November 2027, fourteen months\nY0, M0, NMONTHS = 2026, 10, 14",
             "# the year: March 2027 to April 2028, fourteen months (owner, 14 Dec 2026: India from 15 March 2027 first,\n"
             "# Kenya and Panchgani in 2028)\nY0, M0, NMONTHS = 2027, 3, 14", w)
    s = need(s, '"""Where a day falls on the year line, 0 at 1 October 2026 and 1 at the end of November 2027."""',
             '"""Where a day falls on the year line, 0 at 1 March 2027 and 1 at the end of April 2028."""', w)
    return s


def main():
    n = 0
    files = sorted(glob.glob(os.path.join(V4, "episodes", "*.html")))
    files += [os.path.join(V4, p) for p in ("about.html", "book.html", "enquire.html", "sitemap.html", "index.html",
                                            "destinations/india.html", "destinations/kenya.html")]
    for p in files:
        s0 = rd(p)
        s = text(s0)
        s = FLY.sub(lambda m: m.group(3) + m.group(4) + "\n" + m.group(1) + m.group(2) + "\n", s)
        if p.endswith("destinations/india.html"):
            for a, b in INDIA_BAND:
                s = need(s, a, b, "india.html")
        if p.endswith("destinations/kenya.html"):
            for a, b in KENYA_BAND:
                s = need(s, a, b, "kenya.html")
        n += wr(p, s, s0)
    p = os.path.join(V4, "samples", "opening", "index.html")
    s0 = rd(p)
    n += wr(p, opening(text(s0)), s0)
    p = os.path.join(V4, "samples", "departures", "index.html")
    s0 = rd(p)
    n += wr(p, departures(text(s0)), s0)
    for t in ("v4_panchgani.py", "v4_expeditions.py", "v2_episode.py", "v4_pass.py", "v4_book.py", "v2_fly_options.py",
              "v4_trip_calm.py", "smoke.py"):
        p = os.path.join(ROOT, "tools", t)
        s0 = rd(p)
        s = text(s0)
        if t == "v4_panchgani.py":
            for a, b in PANCH_BAND:
                s = need(s, a, b, t)
            s = s.replace('"startDate": "2027-02-14", "endDate": "2027-02-21"', '"startDate": "2028-02-14", "endDate": "2028-02-21"')
            s = s.replace("'<span>Next departure 14 Feb 2027</span>'", "'<span>Next departure 14 Feb 2028</span>'")
            s = s.replace('WHEN = "14 to 21 February 2027"', 'WHEN = "14 to 21 February 2028"')
        if t == "v4_expeditions.py":
            s = expeditions(s)
        if t == "v2_episode.py":
            s = need(s, '    ("Kenya", "18 to 29 Jan 2028", "12 days", "US$2,100", "../destinations/kenya.html"),\n'
                        '    ("India", "15 to 24 Mar 2027", "10 days", "&pound;1,100", "../destinations/india.html"),',
                     '    ("India", "15 to 24 Mar 2027", "10 days", "&pound;1,100", "../destinations/india.html"),\n'
                     '    ("Kenya", "18 to 29 Jan 2028", "12 days", "US$2,100", "../destinations/kenya.html"),', t)
        n += wr(p, s, s0)
    p = os.path.join(ROOT, "tools", "data", "v4_facts.json")
    s0 = rd(p)
    s = s0.replace('"Four departures in 2027, in April, May, October and November"',
                   '"Four departures in 2027, in March, April, October and November"')
    n += wr(p, s, s0)
    print("v4_dates_2028: %d files changed" % n)


if __name__ == "__main__":
    sys.exit(main())
