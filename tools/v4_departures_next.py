#!/usr/bin/env python3
"""
The home page's departures, second form (owner, 14 Dec 2026: from mockups C and A, "show me this concept but with
departures shown like this", then "and upon hovering over the departures the picture on the left changes
accordingly", then "deploy directly, we'll make changes on live site itself").

Left, a card for the next departure: its place's photo (the opening's own), name, dates, a count of the days to it,
length, group and price, and its link. Right, every departure on one season chart: a lane each, its bar at its real
dates on a line of months, its price and status beside the bar, and a key. Pointing at (or focusing) a lane turns
the card into that departure; leaving the chart brings back the next one. On a phone the card comes first and the
lanes stack under it.

There is one card per departure in the page (only one shows), so every word is in the HTML and the translated
pages carry it; the script only picks which card shows, which departure is next (from today's date) and the day
counts. Without JavaScript the first departure's card shows, without counts.

It reads the departures (place, tour, dates, length, group, price, status, link) from the section it replaces in
prototypes/v4/samples/departures/index.html, so no fact is typed here; the dates are parsed from their own text.
A place of the trip data (tools/v4_expeditions.py PLACES, which Enquire's list also reads) that the rows lack joins
them from there, by date (Norway, audit 22 Dec 2026, 2.2). A price still to come reads "Price to follow" (in the card,
"To follow" under "Price"); a group still to come is left out of the card (audit 2.3, 2.9).
Run it once on the old section, then tools/v4_home_departures.py copies the sample into the home page.
A second run finds its own section and reads the rows from it (idempotent).

    python3 tools/v4_departures_next.py && python3 tools/v4_home_departures.py
"""
import datetime as dt
import html as H
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "prototypes", "v4", "samples", "departures", "index.html")
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
FULL = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
        "November", "December"]
# each place's photograph, under prototypes/v4/img/: the opening's own, and for Norway, which has no place in the opening
# yet (its scene waits for the owner's photographs), the owner's Lofoten photograph that heads its trip page
PHOTO = {"india": "opening/india-ground.webp", "kenya": "opening/kenya-9492-ground.webp",
         "panchgani": "opening/panchgani-ground.webp", "kazakhstan": "opening/kazakhstan-ground.webp",
         "peru": "opening/peru-ground.webp", "norway": "norway/lofoten.webp"}
TBD = "[to supply]"


def photo(rel, first):
    """A card's photograph. An opening photograph comes as the opening has it (tools/v4_home_opening.py ground_sources):
    the copy a screen takes, so the place's photograph is fetched once for the opening and its card, and a phone takes
    the 1280 copy, not the 1,600px file (audit 22 Dec 2026, 3.10, rounds 2 to 4 repair). Only the first card's comes
    with the page; the others wait (data-v4-srcset, data-v4-src) until the script below wakes them."""
    a = "" if first else "data-v4-"
    tag = '<img %ssrc="../../img/%s" alt="" decoding="async">' % (a, rel)
    if rel.startswith("opening/"):
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import v4_home_opening as O
        srcs = O.ground_sources(rel.split("/", 1)[1], "../../img/opening/", a + "srcset")
        if srcs:
            tag = "<picture>" + srcs + tag + "</picture>"
    return tag


def plain(v):
    return H.unescape(re.sub(r"<[^>]+>", "", v or "")).strip()


def no_price(v):
    """A price still to come: no figure in it (the owner's [to supply], or "Price to follow" as this writes it)."""
    return not re.search(r"\d", plain(v))


def no_fact(v):
    """A fact still to come: empty, or the owner's [to supply]."""
    return not plain(v) or TBD in plain(v)
BLOCK = re.compile(r"<!-- =+ DEPARTURES:[^\n]*-->\n<style>\n.*?</style>\n<section id=\"destinations\".*?\n</section>", re.S)

# the old rows (tools/v4_home_departures.py) and this script's own lanes
OLD_ROW = re.compile(
    r'<li class="sl-row(?: plan)?" data-dest="([a-z]+)"[^>]*><a href="([^"]+)">.*?<span class="sl-trip"><b>([^<]+)</b>'
    r'(?: <em>([^<]+)</em>)?</span><span class="sl-dates" data-l="Dates">([^<]+)</span>'
    r'<span data-l="Length"><span class="sl-l">Length</span>(.*?)</span><span data-l="Group"><span class="sl-l">Group</span>(.*?)</span>'
    r'<span data-l="Price" class="v2-price"><span class="sl-l">Price</span>(.*?)</span><span class="v2-status ?([^"]*)">([^<]+)</span>')
NEW_ROW = re.compile(
    r'<li class="sl-row" data-dest="([a-z]+)"[^>]*><a href="([^"]+)"[^>]*><span class="nx-n">(?:<span class="nx-t">)?<b>([^<]+)</b>(?: <em>([^<]+)</em>)?'
    r'(?:</span>)?<span class="nx-d">([^<]+)</span></span>.*?<span class="nx-len" hidden>(.*?)</span><span class="nx-grp" hidden>(.*?)</span>'
    r'<span class="nx-pr(?: is-tbf)?">(.*?)</span><span class="nx-st ?([^"]*)">([^<]+)</span>', re.S)


def dates(text):
    """'15 to 24 Mar 2027', '25 Mar to 3 Apr 2027', 'June 2027': (start, end, month_only)."""
    t = H.unescape(text).strip()
    m = re.fullmatch(r"(\d+) to (\d+) ([A-Z][a-z]{2}) (\d{4})", t)
    if m:
        mo, y = MON.index(m.group(3)) + 1, int(m.group(4))
        return dt.date(y, mo, int(m.group(1))), dt.date(y, mo, int(m.group(2))), False
    m = re.fullmatch(r"(\d+) ([A-Z][a-z]{2}) to (\d+) ([A-Z][a-z]{2}) (\d{4})", t)
    if m:
        y, a, b = int(m.group(5)), MON.index(m.group(2)) + 1, MON.index(m.group(4)) + 1
        return dt.date(y if a <= b else y - 1, a, int(m.group(1))), dt.date(y, b, int(m.group(3))), False
    m = re.fullmatch(r"([A-Z][a-z]+) (\d{4})", t)
    if m and m.group(1) in FULL:
        y, mo = int(m.group(2)), FULL.index(m.group(1)) + 1
        nxt = dt.date(y + (mo == 12), mo % 12 + 1, 1)
        return dt.date(y, mo, 1), nxt - dt.timedelta(days=1), True
    raise SystemExit("v4_departures_next: a date I cannot read: %r" % text)


def kind(cls, label):
    if "is-go" in cls:
        return "go"
    if "is-soon" in cls:
        return "soon"
    return "open" if label.strip() == "Booking open" else "set"


def rows_from(sec):
    out = []
    for m in OLD_ROW.finditer(sec):
        dest, href, place, tour, d, ln, grp, pr, cls, lab = m.groups()
        out.append(dict(dest=dest, href=href, place=place, tour=tour or "", d=d, len=ln, grp=grp, pr=pr, cls=cls.strip(), lab=lab))
    if out:
        return out
    for m in NEW_ROW.finditer(sec):
        dest, href, place, tour, d, ln, grp, pr, cls, lab = m.groups()
        out.append(dict(dest=dest, href=href, place=place, tour=tour or "", d=d, len=ln, grp=grp, pr=pr, cls=cls.strip(), lab=lab))
    return out


def with_trips(rows):
    """Every place of the trip data (tools/v4_expeditions.py PLACES, which Enquire's list of destinations also reads)
    has its departures here: a place the rows lack is added from it, each departure in its place by date, and from
    then on it is one of the rows (audit 22 Dec 2026, 2.2: Norway, 7 to 17 June 2027, was missing). A fact the owner
    has still to give stays out of the card (the group) or reads as still to come (the price)."""
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import v4_expeditions as X
    have = {r["dest"] for r in rows}
    for p in X.PLACES:
        if p["id"] in have:
            continue
        facts = dict(p["facts"])
        tours = p["dates"] or [p["when"]]
        for k, d in enumerate(tours):
            row = dict(dest=p["id"], href="../../" + (p["more"] or p["book"])[1], place=p["name"],
                       tour=("Tour %d" % (k + 1)) if len(tours) > 1 else "", d=d, len=facts.get("Length", ""),
                       grp=facts.get("Group", ""), pr=facts.get("Price", ""),
                       cls="is-soon" if p["status"] == "planned" else "",
                       lab=p["state"] or ("Register interest" if p["status"] == "planned" else "Dates set"))
            start = dates(d)[0]
            rows.insert(next((j for j, r in enumerate(rows) if dates(r["d"])[0] > start), len(rows)), row)
    return rows


CSS = r"""
#destinations.sl{--nx-hair:color-mix(in srgb,var(--white) 10%,transparent);--nx-dim:color-mix(in srgb,var(--white) 58%,transparent);--nx-green:#5fd38a;--nx-ease:cubic-bezier(.16,1,.3,1);--nx-name:150px;--nx-price:150px}
#destinations.sl *,#destinations.sl *::before,#destinations.sl *::after{box-sizing:border-box}
.sl .sl-head{margin:0 0 clamp(2rem,4vw,3rem);max-width:none;scroll-margin-top:5rem}
.sl a{color:inherit;text-decoration:none}
/* the status words, as the old rows had them */
.sl .nx-st{font:600 .68rem/1 var(--font-body);letter-spacing:.16em;text-transform:uppercase;white-space:nowrap;color:var(--white)}
.sl .nx-st.is-go{color:var(--nx-green)}
.sl .nx-st.is-go::before{content:"";display:inline-block;width:6px;height:6px;border-radius:50%;background:var(--nx-green);margin-right:.5em;vertical-align:1px;box-shadow:0 0 8px var(--nx-green)}
.sl .nx-st.is-soon{color:var(--nx-dim)}
.sl .v2-tbd{font-style:italic;color:var(--nx-dim)}
.nx{display:grid;grid-template-columns:minmax(0,.82fr) minmax(0,1.18fr);gap:clamp(28px,3.2vw,48px);align-items:stretch}
/* the card: one per departure in the same cell, only the one shown is on */
.nx-cards{position:relative;display:grid;min-height:520px;border-radius:6px;overflow:hidden;background:#0d0e11;isolation:isolate}
.nx-card{grid-area:1/1;position:relative;display:flex;flex-direction:column;justify-content:flex-end;padding:clamp(22px,2.4vw,34px);color:#fff;opacity:0;visibility:hidden;transition:opacity .5s var(--nx-ease),visibility 0s linear .5s}
.nx-card.is-on{opacity:1;visibility:visible;transition:opacity .5s var(--nx-ease),visibility 0s}
.nx-card img{position:absolute;inset:0;z-index:-2;width:100%;height:100%;object-fit:cover;transform:scale(1.04);transition:transform 1.2s var(--nx-ease)}
.nx-card.is-on img{transform:none}
.nx-card::before{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(180deg,rgba(10,11,14,.1) 15%,rgba(10,11,14,.55) 45%,rgba(10,11,14,.94));filter:none;opacity:1;transform:none}
/* the site's link marks (an orange glow on a::before, a mark on a::after) stay off these cards and lanes */
.sl .nx a::after{content:none}
.sl .nx-rows a::before{content:none}
.nx-k{margin:0 0 14px;font:600 .72rem/1 var(--font-body);letter-spacing:.18em;text-transform:uppercase;text-shadow:0 1px 8px rgba(0,0,0,.6)}
.nx-k::before{content:"";display:inline-block;width:22px;height:2px;background:var(--orange);margin-right:10px;vertical-align:3px}
.nx-k .nx-up,.nx-card.is-next .nx-k .nx-next{display:inline}.nx-k .nx-next,.nx-card.is-next .nx-k .nx-up{display:none}
.nx-card h3{margin:0;font:700 clamp(2.4rem,4vw,3.2rem)/1 var(--font-display);color:#fff}
.nx-card h3 b{font-weight:inherit}
.nx-card h3 em{font:500 1.3rem/1 var(--font-body);color:rgba(255,255,255,.72);font-style:normal;margin-left:.15em}
.nx-when{margin:14px 0 0;font:500 1.5rem/1.2 var(--font-body)}
.nx-cd{display:none;margin:8px 0 0;font:400 1rem/1.2 var(--font-body);color:rgba(255,255,255,.72)}
.sl.nx-js .nx-cd{display:block}.sl.nx-js .nx-cd.is-month{display:none}
.nx-cd .nx-up,.nx-card.is-next .nx-cd .nx-next{display:inline}.nx-cd .nx-next,.nx-card.is-next .nx-cd .nx-up{display:none}
.nx-fx{display:flex;gap:28px;flex-wrap:wrap;margin:22px 0 24px;padding:18px 0 0;border-top:1px solid rgba(255,255,255,.18)}
.nx-fx dt{font:600 .62rem/1 var(--font-body);letter-spacing:.16em;text-transform:uppercase;color:rgba(255,255,255,.62);margin-bottom:6px}
.nx-fx dd{margin:0;font:500 1rem/1.3 var(--font-body);white-space:nowrap}
.nx-fx .v2-tbd{color:rgba(255,255,255,.72)}
.nx-act{display:flex;align-items:center;gap:22px;flex-wrap:wrap}
.nx-btn{display:inline-block;padding:14px 26px;background:var(--orange);color:#141519;font:600 .95rem/1 var(--font-body);white-space:nowrap;clip-path:polygon(6% 0,100% 0,94% 100%,0 100%);transition:filter .2s}
.nx-card:hover .nx-btn{filter:brightness(1.08)}
.nx-btn.is-alt{background:none;color:#fff;box-shadow:inset 0 0 0 1px rgba(255,255,255,.6);clip-path:none}
.nx-card .nx-st.is-soon{display:none}
/* the chart */
.nx-today{display:none;margin:0 0 18px;font:600 .7rem/1.4 var(--font-body);letter-spacing:.16em;text-transform:uppercase;color:var(--gray-light)}
.sl.nx-js .nx-today{display:block}
.nx-today b{color:var(--white);font-weight:600}
.nx-today .nx-open[hidden]{display:none}
.nx-today .nx-open::before{content:"\00b7";margin:0 .5em}
.nx-top{display:grid;grid-template-columns:var(--nx-name) 1fr var(--nx-price);align-items:end;padding-bottom:12px;border-bottom:1px solid var(--nx-hair)}
.nx-m{position:relative;display:grid;grid-template-columns:repeat(var(--nx-n),1fr);padding-top:16px;font:500 .62rem/1 var(--font-body);letter-spacing:.04em;text-transform:uppercase;color:var(--nx-dim)}
.nx-m span{padding-left:4px;border-left:1px solid var(--nx-hair);white-space:nowrap}
.nx-m span.is-y{border-left-color:var(--nx-dim)}
.nx-m i{position:absolute;top:0;font:600 .62rem/1 var(--font-body);font-style:normal;color:var(--white);padding-left:4px}
.nx-rows{list-style:none;margin:0;padding:0}
.nx-rows .sl-row>a{display:grid;grid-template-columns:var(--nx-name) 1fr var(--nx-price);align-items:center;min-height:58px;border-bottom:1px solid var(--nx-hair);transition:background .2s,box-shadow .2s}
.nx-rows .sl-row>a:hover,.nx-rows .sl-row.is-on>a{background:color-mix(in srgb,var(--orange) 7%,transparent);box-shadow:inset 2px 0 0 var(--orange)}
.nx-rows .sl-row.is-on .nx-n{padding-left:10px}
.nx-n{font:400 .85rem/1.3 var(--font-body);color:var(--white);transition:padding .2s}
.nx-n b{font:700 1.02rem/1.2 var(--font-display)}
.nx-n em{font-style:normal;color:var(--gray-light);font-size:.82rem}
.nx-n .nx-d{display:block;margin-top:2px;color:var(--nx-dim);white-space:nowrap}
.nx-tr{position:relative;height:58px;background:repeating-linear-gradient(90deg,var(--nx-hair) 0 1px,transparent 1px calc(100% / var(--nx-n)))}
.nx-bar{position:absolute;top:23px;height:12px;border-radius:2px}
.nx-bar.go{background:var(--orange);box-shadow:0 0 18px color-mix(in srgb,var(--orange) 45%,transparent)}
.nx-bar.open{background:var(--white)}
.nx-bar.set{border:1.5px solid var(--white)}
.nx-bar.soon{border:1.5px dashed var(--nx-dim)}
/* the price and the status: a column of their own at the right, the figures in step; only the bar moves along the
   season (audit 22 Dec 2026, 3.9: home-27) */
.nx-tag{display:flex;flex-direction:column;align-items:flex-end;justify-content:center;gap:6px;padding-left:10px;white-space:nowrap;text-align:right}
.nx-pr{font:600 .92rem/1 var(--font-body);color:var(--white);font-variant-numeric:tabular-nums}
.nx-pr.is-tbf,.nx-fx .nx-tbf{font-weight:500;color:var(--nx-dim)}   /* "Price to follow": words, not a figure, in the note's grey (audit 2.3) */
.nx-tag .nx-st{font-size:.6rem;white-space:normal;line-height:1.25;text-wrap:balance}   /* a longer language's status ("Durchführung garantiert") takes two lines, never the track */
.nx-key{display:flex;gap:18px;flex-wrap:wrap;margin:16px 0 0;padding:0;list-style:none;font:500 .64rem/1 var(--font-body);letter-spacing:.12em;text-transform:uppercase;color:var(--nx-dim)}
.nx-key i{display:inline-block;width:18px;height:7px;margin-right:7px;border-radius:2px}
.nx-key .go{background:var(--orange)}.nx-key .open{background:var(--white)}.nx-key .set{border:1.5px solid var(--white)}.nx-key .soon{border:1.5px dashed var(--nx-dim)}
@media (max-width:1079px){
  .nx{grid-template-columns:1fr}
  .nx-cards{min-height:440px}
}
/* a narrow laptop: the card beside the chart leaves the season less room, so the columns are a little narrower and the
   months smaller (the price column's English status may take two lines) */
@media (min-width:1080px) and (max-width:1279px){
  #destinations.sl{--nx-name:136px;--nx-price:124px}
  .nx-m{font-size:.56rem;letter-spacing:0}.nx-m span{padding-left:2px}
}
@media (max-width:759px){
  #destinations.sl{--nx-name:140px;--nx-price:136px}
  .nx-n .nx-d{font-size:.8rem}
  .nx-m{font-size:.56rem;letter-spacing:0}.nx-m span{padding-left:2px}
}
/* a phone (audit 22 Dec 2026, 3.1: home-8): no line of months; each departure in two lines, its name and dates, then
   its price and status, about 64px a row; the next departure's card shorter */
@media (max-width:599px){
  .nx-cards{min-height:380px}
  .nx-top,.nx-tr,.nx-key{display:none}
  .nx-rows .sl-row>a{grid-template-columns:minmax(0,1fr) auto;grid-template-areas:"t d" "p s";align-items:baseline;gap:8px 14px;min-height:64px;padding:12px 0}
  .nx-rows .sl-row.is-on>a{padding-left:10px;padding-right:10px}
  .nx-rows .sl-row.is-on .nx-n{padding-left:0}
  .nx-n,.nx-tag{display:contents}
  .nx-tag{text-align:left}
  .nx-t{grid-area:t;min-width:0}
  .nx-n .nx-d{grid-area:d;margin:0;font-size:.85rem;text-align:right;white-space:nowrap}
  .nx-pr{grid-area:p}
  .nx-tag .nx-st{grid-area:s;justify-self:end;text-align:right}
}
@media (prefers-reduced-motion:reduce){.sl .nx-card,.sl .nx-card img{transition:none!important}}
"""

SCRIPT = r"""<script>
/* The departures: which one is next (from today's date), the day counts, and the card on the left follows the
   lane pointed at or focused; leaving the chart brings the next one back. One card per departure is in the page. */
(function () {
  var s = document.getElementById('destinations'); if (!s || !s.querySelector('.nx')) return;
  var rows = [].slice.call(s.querySelectorAll('.nx-rows .sl-row')), cards = [].slice.call(s.querySelectorAll('.nx-card'));
  if (!rows.length || rows.length !== cards.length) return;
  var now = new Date(), t = Date.UTC(now.getFullYear(), now.getMonth(), now.getDate());
  function day(iso) { var p = iso.split('-'); return Date.UTC(+p[0], +p[1] - 1, +p[2]); }
  var next = -1;
  rows.forEach(function (r, i) { if (next < 0 && day(r.dataset.start) >= t) next = i; });
  if (next < 0) rows.forEach(function (r, i) { if (next < 0 && day(r.dataset.end) >= t) next = i; });
  if (next < 0) next = 0;
  cards.forEach(function (c, i) {
    var n = Math.round((day(rows[i].dataset.start) - t) / 864e5);
    [].forEach.call(c.querySelectorAll('[data-days]'), function (b) { b.textContent = n; });
    if (n < 0) { var cd = c.querySelector('.nx-cd'); if (cd) cd.classList.add('is-month'); }
  });
  cards[next].classList.add('is-next');
  var td = s.querySelector('[data-today]');
  if (td) try { var lg = document.documentElement.lang || 'en'; td.textContent = new Intl.DateTimeFormat(/^en/.test(lg) ? 'en-GB' : lg, { day: 'numeric', month: 'short', year: 'numeric' }).format(now); } catch (e) {}
  var open = s.querySelector('.nx-open'), first = day(rows[0].dataset.start);
  if (open) { if (first > t) open.querySelector('[data-days]').textContent = Math.round((first - t) / 864e5); else open.hidden = true; }
  s.classList.add('nx-js');
  var on = -1, back = 0;
  /* a card's photograph waits until the card is about to show: the one shown, and all of them once the visitor points
     at the chart (audit 3.10) */
  function wake(c) {
    [].forEach.call(c.querySelectorAll('source[data-v4-srcset]'), function (so) { so.srcset = so.getAttribute('data-v4-srcset'); so.removeAttribute('data-v4-srcset'); });
    var im = c.querySelector('img[data-v4-src]'); if (im) { im.src = im.getAttribute('data-v4-src'); im.removeAttribute('data-v4-src'); }
  }
  function show(i) {
    if (i === on) return; on = i; wake(cards[i]);
    cards.forEach(function (c, k) {
      c.classList.toggle('is-on', k === i);
      if (k === i) { c.removeAttribute('aria-hidden'); c.removeAttribute('tabindex'); }
      else { c.setAttribute('aria-hidden', 'true'); c.setAttribute('tabindex', '-1'); }
    });
    rows.forEach(function (r, k) { r.classList.toggle('is-on', k === i); });
  }
  rows.forEach(function (r, i) {
    r.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse' || e.pointerType === 'pen') { clearTimeout(back); show(i); } });
    r.addEventListener('focusin', function () { clearTimeout(back); show(i); });
  });
  var list = s.querySelector('.nx-rows');
  function wakeAll() { cards.forEach(wake); }
  list.addEventListener('pointerenter', wakeAll, { once: true });
  list.addEventListener('focusin', wakeAll, { once: true });
  list.addEventListener('pointerleave', function () { if (!list.contains(document.activeElement)) back = setTimeout(function () { show(next); }, 600); });
  list.addEventListener('focusout', function (e) { if (!list.contains(e.relatedTarget)) show(next); });
  show(next);
})();
</script>"""


def build(rows, call, call_script):
    d0 = min(dates(r["d"])[0] for r in rows)
    d1 = max(dates(r["d"])[1] for r in rows)
    m0, m1 = d0.year * 12 + d0.month - 1, d1.year * 12 + d1.month - 1
    n = m1 - m0 + 1
    t0 = dt.date(d0.year, d0.month, 1)
    t1 = dt.date(m1 // 12 + (m1 % 12 == 11), (m1 + 1) % 12 + 1, 1)
    span = (t1 - t0).days

    def pc(day):
        return 100.0 * (day - t0).days / span

    months, years = [], []
    for k in range(n):
        y, mo = divmod(m0 + k, 12)
        months.append('<span%s>%s</span>' % (' class="is-y"' if mo == 0 and k else "", MON[mo]))
        if k == 0 or mo == 0:
            years.append('<i style="left:%.4f%%">%d</i>' % (100.0 * k / n, y))
    lanes, cards = [], []
    for i, r in enumerate(rows):
        a, b, month = dates(r["d"])
        k = kind(r["cls"], r["lab"])
        l, w = pc(a), pc(b + dt.timedelta(days=1)) - pc(a)
        st = '<span class="nx-st%s">%s</span>' % ({"go": " is-go", "soon": " is-soon"}.get(k, ""), r["lab"])
        tour = " <em>%s</em>" % r["tour"] if r["tour"] else ""
        # a price still to come reads "Price to follow" in the price column and "To follow" under the card's "Price";
        # a group still to come is left out of the card (audit 22 Dec 2026, 2.3 and 2.9: they read "[to supply]")
        grp = "" if no_fact(r["grp"]) else r["grp"]
        pr = '<span class="nx-pr is-tbf">Price to follow</span>' if no_price(r["pr"]) else '<span class="nx-pr">%s</span>' % r["pr"]
        fx = '<div><dt>Length</dt><dd>%s</dd></div>' % r["len"]
        if grp:
            fx += '<div><dt>Group</dt><dd>%s</dd></div>' % grp
        fx += '<div><dt>Price</dt><dd%s</dd></div>' % (' class="nx-tbf">To follow' if no_price(r["pr"]) else ">" + r["pr"])
        lanes.append(
            '      <li class="sl-row" data-dest="%s" data-start="%s" data-end="%s"><a href="%s"><span class="nx-n"><span class="nx-t"><b>%s</b>%s</span>'
            '<span class="nx-d">%s</span></span><span class="nx-tr" aria-hidden="true"><i class="nx-bar %s" style="left:%.2f%%;width:%.2f%%"></i></span>'
            '<span class="nx-tag">'
            '<span class="nx-len" hidden>%s</span><span class="nx-grp" hidden>%s</span>%s%s</span></a></li>'
            % (r["dest"], a.isoformat(), b.isoformat(), r["href"], r["place"], tour, r["d"], k, l, w,
               r["len"], grp, pr, st))
        btn = "Register interest" if k == "soon" else "See the tour"
        # only the first card's photograph comes with the page (it shows without script); the others wait until their card
        # is about to show (the script below), so the page does not fetch every place's photograph for one card (audit 3.10)
        img = photo(PHOTO[r["dest"]], i == 0)
        cards.append(
            '      <a class="nx-card%s" href="%s"%s>%s<p class="nx-k"><span class="nx-next">Next departure</span><span class="nx-up">Coming up</span></p>'
            '<h3><b>%s</b>%s</h3><p class="nx-when">%s</p>'
            '<p class="nx-cd%s"><span class="nx-next">Next one in <b data-days>0</b> days</span><span class="nx-up">Starts in <b data-days>0</b> days</span></p>'
            '<dl class="nx-fx">%s</dl>'
            '<span class="nx-act"><span class="nx-btn%s">%s</span>%s</span></a>'
            % (" is-on" if i == 0 else "", r["href"], "" if i == 0 else ' aria-hidden="true" tabindex="-1"', img,
               r["place"], (" <em>%s</em>" % r["tour"]) if r["tour"] else "", r["d"], " is-month" if month else "",
               fx, " is-alt" if k == "soon" else "", btn, st))
    used = []
    for k in ("go", "open", "set", "soon"):
        lab = {"go": "Guaranteed to run", "open": "Booking open", "set": "Dates set", "soon": "Register interest"}[k]
        if any(kind(r["cls"], r["lab"]) == k for r in rows):
            used.append('<li><i class="%s"></i><span>%s</span></li>' % (k, lab))
    # the band's content sits in the kit's column (.kit-in), like every other band: above 1440px the site's ONE
    # WIDTH rule (src/v2.css) takes a band's side padding to 0 and lets .kit-in keep the 72px edge, so without it
    # the departures and the call ran from screen edge to screen edge (audit 22 Dec 2026, home-m1)
    sec = """<section id="destinations" class="kit-band sl" aria-labelledby="slTitle">
<div class="kit-in">
  <div class="kit-head sl-head" id="dates">
    <span class="kit-kicker">Dates &amp; prices</span>
    <h2 class="kit-title" id="slTitle">Every Departure</h2>
    <p class="kit-note">Small groups, fixed dates. Prices are per pilot.</p>
  </div>

  <div class="nx">
    <div class="nx-cards">
%s
    </div>
    <div class="nx-chart">
      <p class="nx-today"><b>Today</b> <b data-today></b><span class="nx-open">The season opens in <b data-days>0</b> days</span></p>
      <div class="nx-top" aria-hidden="true" style="--nx-n:%d"><span></span><div class="nx-m">%s%s</div><span></span></div>
      <ol class="nx-rows" style="--nx-n:%d">
%s
      </ol>
      <ul class="nx-key" aria-hidden="true">%s</ul>
    </div>
  </div>

%s
</div>
%s
%s
</section>""" % ("\n".join(cards), n, "".join(years), "".join(months), n, "\n".join(lanes), "".join(used), call, call_script, SCRIPT)
    return sec


def main():
    src = open(SRC, encoding="utf-8").read()
    m = BLOCK.search(src)
    if not m:
        raise SystemExit("v4_departures_next: the sample's departures are not where they were")
    blk = m.group(0)
    style = re.search(r"<style>\n(.*?)</style>", blk, re.S).group(1)
    sec = blk[blk.index('<section id="destinations"'):]
    rows = with_trips(rows_from(sec))
    if len(rows) < 2:
        raise SystemExit("v4_departures_next: found %d departures" % len(rows))
    call = re.search(r'  <div class="v4-call">.*?\n  </div>\n', sec, re.S).group(0).rstrip("\n")
    call = call.replace('\n    <i class="sl-end" aria-hidden="true"></i>', "")
    call_script = re.search(r"<script>\n/\* the call arrives.*?</script>", sec, re.S).group(0)
    # the call's own styles stay, less the phone's line down the margin (there is no line now)
    cs = re.search(r"(/\* the call at the foot of the season.*?@media print\{\.sl \.v4-call::before\{animation:none\}\}\n)", style, re.S)
    if not cs:
        raise SystemExit("v4_departures_next: the call's styles are not where they were")
    call_css = cs.group(1)
    call_css = re.sub(r"  /\* the season line runs on past Peru to a ring at the call \*/\n  \.sl \.v4-call\{padding:var\(--sp-3\) 0 0 30px\}\n"
                      r"  \.sl \.v4-call::before\{left:30px\}\n  \.sl \.v4-call::after\{left:30px\}\n  \.sl-end\{.*?\n  \.sl-end::after\{.*?\n.*?\n",
                      "  .sl .v4-call{padding:var(--sp-3) 0 0}\n", call_css, flags=re.S)
    new = ("<!-- ======================= DEPARTURES: the next departure and the season chart (owner, 14 Dec 2026) ======================= -->\n"
           "<style>\n" + CSS.lstrip("\n") + call_css + "</style>\n" + build(rows, call, call_script))
    out = src[:m.start()] + new + src[m.end():]
    open(SRC, "w", encoding="utf-8").write(out)
    print("v4 departures next: %d departures, %s" % (len(rows), ", ".join(r["dest"] for r in rows)))


if __name__ == "__main__":
    main()
