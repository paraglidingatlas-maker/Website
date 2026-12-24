#!/usr/bin/env python3
"""
Norway's destination page in v4 (chat 31, 9 Dec 2026; the owner: "float a norwegian tour as well in June, make a
page for that one based on the pages we already have"; the places, the owner's: "oslo, grefsen, hvittingfoss, vaga,
voss, loen, & lofoten"). Built like Panchgani's (tools/v4_panchgani.py): Kenya's v4 frame (head, nav, footer,
booking bar, the dst-* and kdates/kfaq classes) around this page's own body. Run by hand, then the build:

    python3 tools/v4_norway.py && python3 tools/v4_build.py

Every fact is the owner's (June, the seven places; the dates, 7 to 17 June 2027, owner 16 Dec 2026) or plain geography (which region each place is in). The dates,
length, price, pilot rating, group size, the route between the places and what the price covers are the owner's to
supply and show as [to supply], but for the price, which the departure card gives as "Price" over "To follow" and the bars as
"Price to follow", the site's one way of saying a price is not set yet (audit 22 Dec 2026, 2.3). The hero is the owner's Lofoten photo (img/norway/lofoten, 9 Dec 2026). Idempotent: a second run writes the same bytes.
"""
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V4 = os.path.join(ROOT, "prototypes", "v4")
OUT = os.path.join(V4, "destinations", "norway.html")
KENYA = os.path.join(V4, "destinations", "kenya.html")
URL = "https://paraglidingatlas.com/destinations/norway.html"
TBD = '<i class="v2-tbd">[to supply]</i>'
HERO = "../img/norway/lofoten"      # the owner's photo (9 Dec 2026), 728 x 546
FILM = "../episodes/art-of-flight-in-norwegian-skies.html"

TITLE = "Norway: A June Paragliding Tour, Oslo to Lofoten | Paragliding Atlas"
OG_TITLE = "Norway: A June Paragliding Tour, Oslo to Lofoten"
DESC = ("A guided paragliding tour of Norway, 7 to 17 June 2027: Oslo, Grefsen, Hvittingfoss, Vågå, Voss, Loen and "
        "the Lofoten islands.")

# the seven places, the owner's; each line is plain geography only
SITES = [
    ("Oslo", "The capital, at the head of the Oslofjord. Where the tour starts."),
    ("Grefsen", "A hill on the north side of Oslo, above the city."),
    ("Hvittingfoss", "A village in Kongsberg, south-west of Oslo."),
    ("Vågå", "In the Otta valley of Innlandet, between the Rondane and Jotunheimen mountains."),
    ("Voss", "In Vestland, between Bergen and the Sognefjord."),
    ("Loen", "On the Nordfjord in Vestland, where the Loen Skylift climbs Mount Hoven."),
    ("Lofoten", "The island chain in Nordland, north of the Arctic Circle."),
]

FAQ = [
    ("Who is this tour for?", True,
     ["The pilot rating and experience the tour asks for:", TBD]),     # the gap on its own line (audit 2.9)
    ("How do we get between the places?", False,
     ["The route and how the group travels between the seven places:", TBD]),
    ("What does the price cover?", True,
     ["What the tour price covers (stays, transport, guiding, meals):", TBD]),
    ("How light is it in June?", False,
     ["June is the month of the longest days in Norway. North of the Arctic Circle, in Lofoten, the sun does not "
      "set at all through June."]),
    ("What is the cancellation policy?", True,
     ['The deposit, when the balance is due and what happens if you cancel are all in the '
      '<a href="../terms.html#cancel-you">booking terms</a>. Read them before you book, and take out trip '
      'cancellation insurance.']),
]

FILMS = [
    ("art-of-flight-in-norwegian-skies", "Art Of Flight in Norwegian Skies"),
    ("just-another-day-in-paradise-oslo-paragliding-norway", "Just Another Day in Paradise: Oslo"),
    ("birds-eye-view-of-oslo-stunning-nordic-cityscape", "Bird’s-Eye View of Oslo"),
    ("birds-eye-view-of-oslo-stunning-nordic-cityscape-part-2", "Bird’s-Eye View of Oslo: Part 2"),
]


def plain(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s))


def faq_html():
    out = []
    for i, (q, key, ps) in enumerate(FAQ, 1):
        body = "\n        ".join("<p>%s</p>" % p for p in ps)
        out.append('''      <details class="kfaq-item%s">
        <summary>
          <span class="kfaq-n">%02d</span>
          <h3>%s</h3>
          <span class="kfaq-mark" aria-hidden="true"></span>
        </summary>
        <div class="kfaq-body"><div class="kfaq-inner">
        %s
        </div></div>
      </details>''' % (" is-key" if key else "", i, q, body))
    return "\n".join(out)


def sites_html():
    return "\n".join('''    <div class="kov-q nw-site">
      <span class="nw-n">%02d</span>
      <h3>%s</h3>
      <p>%s</p>
    </div>''' % (i, html.escape(n), html.escape(t)) for i, (n, t) in enumerate(SITES, 1))


def films_html():
    # each film's own 16:9 frame (the library's t still, the whole of its YouTube frame, so a title on it is never cut
    # in half; audit 4.2), its alt from its title
    return "\n".join('''    <a class="nw-film" href="../episodes/%s.html">
      <img src="../img/library/stills/t/%s.webp" width="416" height="234" loading="lazy" alt="%s">
      <span>%s</span>
    </a>''' % (s, s, html.escape(t), html.escape(t)) for s, t in FILMS)


BODY = '''<header class="khero nw-hero">
  <div class="khero-stage">
    <div class="khero-par">
      <div class="khero-slide is-on">
        <picture>
          <source srcset="HERO.webp" type="image/webp">
          <img style="object-position:50% 45%" src="HERO.jpg" width="728" height="546"
            draggable="false" fetchpriority="high" alt="Sharp peaks, fjords and a fishing village in the Lofoten islands at sunset">
        </picture>
      </div>
    </div>
  </div>
  <div class="khero-scrim" aria-hidden="true"></div>
  <div class="khero-copy">
    <span class="kicker">June 2027</span>
    <h1 class="dst-country">Norway</h1>
    <p class="dst-tag">Seven places in one June, from Oslo to the Lofoten islands, under the longest days of the year.</p>
    <div class="dst-hero-cta">
      <a href="#dates" class="btn-solid" data-hover><span>Hold a place</span></a>
      <a href="https://calendar.app.google/HaJMYuiomt5Db9eh8" target="_blank" rel="noopener" class="btn-lines" data-hover>Book a Call</a>
    </div>
  </div>
  <a class="khero-cue" href="#overview"><span>Scroll</span><i></i></a>
</header>

<div class="dst-jump">
  <div class="dst-jump-in">
    <a href="#overview">Overview</a>
    <a href="#dates">Dates</a>
    <a href="#from-the-show">Films</a>
    <a href="#faq">FAQ</a>
    <a href="#enquire" class="last">Enquire</a>
    <span class="v4u-jbook"><span class="v4u-jprice">Price to follow</span><a href="#dates" class="btn-solid" data-hover><span>Hold a place</span></a></span>
  </div>
</div>

<section class="dst-spec v4t-spec">
  <div class="dst-spec-grid">
    <div class="dst-spec-item"><span class="l">Country</span><span class="v">Norway</span></div>
    <div class="dst-spec-item"><span class="l">Month</span><span class="v">June 2027</span></div>
    <div class="dst-spec-item"><span class="l">Dates</span><span class="v">7 to 17 Jun 2027</span></div>
    <div class="dst-spec-item"><span class="l">Duration</span><span class="v">11 days</span></div>
    <div class="dst-spec-item"><span class="l">Places</span><span class="v">7</span></div>
  </div>
  <p class="dst-spec-more">More details to follow</p>
</section>
TRUST

<div class="dst-shell">
<div class="dst-main">
<section class="dst-sec is-loud nw-ov" id="overview">
  <div class="dst-head">
    <span class="kicker">Overview</span>
    <h2>Seven Places, One June</h2>
  </div>
  <p class="dst-lede">A tour that starts in Oslo and runs to the Lofoten islands, through the valleys and fjords of the south and west. June brings the longest days of the year, and above the Arctic Circle the sun stays up all night.</p>
  <div class="kov-quiet nw-sites">
SITES
  </div>
  <p class="nw-note">More details on the flying at each place to follow.</p>
</section>

<section class="dst-sec is-loud kdates nw-dates" id="dates">
  <div class="dst-head">
    <span class="kicker">Season Package</span>
    <h2>A June Across Norway</h2>
    <p>One departure, 7 to 17 June 2027.</p>
  </div>
  <div class="kdates-grid">
    <article class="kdates-card">
      <div class="kdates-card-l">
        <span class="kdates-n">01</span>
        <h3>Norway Tour</h3>
        <p class="kdates-when">7 to 17 June 2027 &middot; 11 days</p>
        <p class="kdates-meta">Oslo to Lofoten &middot; 7 places</p>
      </div>
      <div class="kdates-card-r">
        <p class="kdates-price"><span>Price</span><b class="kdates-tbf">To follow</b></p>
        <a href="../enquire.html?trip=norway&amp;when=7+to+17+June+2027" class="btn-solid" data-hover><span>Hold a place</span></a>
      </div>
    </article>
  </div>
  <p class="kdates-terms"><span class="v4t-hold-note">Hold a place sends an enquiry for that departure.</span></p>
</section>

<section class="dst-sec v4t-show" id="from-the-show">
  <div class="dst-head">
    <span class="kicker">Before You Come</span>
    <h2>Norway From The Air, On Our Films</h2>
  </div>
  <div class="nw-films">
FILMS
  </div>
</section>

<section class="dst-sec is-quiet kfaq" id="faq">
  <div class="kfaq-wrap">
    <div class="kfaq-rail">
      <span class="kicker">Questions</span>
      <h2>What Pilots Ask Before Booking</h2>
      <a class="kfaq-cta" href="#enquire">Book a call</a>
    </div>
    <div class="kfaq-list">
FAQS
    </div>
  </div>
</section>

</div>
</div>

'''

STYLE = '''<style>
/* Norway (tools/v4_norway.py): one still from the owner's film, the seven places as a numbered list */
.nw-hero .nw-credit{position:absolute;right:var(--gutter);bottom:clamp(1rem,2.4vw,1.6rem);z-index:3;margin:0;
  font-size:var(--fs-small,.75rem);color:var(--gray-light);letter-spacing:.02em}
.nw-hero .nw-credit a{color:inherit;text-decoration:underline;text-underline-offset:2px}
/* the seven places (audit 4.2): four and three on a wide screen, two across on a tablet with Lofoten the width of
   both, one column on a phone; each under a hairline of its own (these come before destinations.css, so .nw-ov
   carries them past its .kov-quiet rules) */
.nw-ov .nw-sites{margin-top:clamp(1.6rem,3vw,2.4rem);grid-template-columns:repeat(4,minmax(0,1fr));column-gap:clamp(1.2rem,2.6vw,2.4rem);border-top:0}
.nw-ov .nw-sites .nw-site{padding:clamp(1.2rem,2.4vw,1.8rem) 0 clamp(1.4rem,2.6vw,2rem);border:0;border-top:1px solid var(--rule)}
@media (max-width:1099px){.nw-ov .nw-sites{grid-template-columns:repeat(2,minmax(0,1fr))}.nw-ov .nw-sites .nw-site:last-child{grid-column:1/-1}}
@media (max-width:820px){.nw-ov .nw-sites{grid-template-columns:minmax(0,1fr)}}
.nw-site .nw-n{display:block;font-family:var(--font-mono,ui-monospace,monospace);font-size:.8rem;color:var(--orange);margin-bottom:.3rem}
.nw-note{margin:var(--sp-3) 0 0;color:var(--gray);font-size:.9rem}
.nw-dates .kdates-grid{grid-template-columns:1fr}
.nw-films{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,13rem),1fr));gap:clamp(.8rem,2vw,1.2rem)}
.nw-film{display:flex;flex-direction:column;gap:.6rem;color:var(--white);text-decoration:none}
.nw-film img{width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;border-radius:12px;display:block}
.nw-film span{font-family:var(--font-display);font-weight:600;line-height:1.3}
.nw-film:hover span{color:var(--orange)}
/* each film: the site's play mark on its still (the YouTube-style rounded rectangle, never round) and its Share
   under the title (tools/v4_photo_share.py; audit 1.15) */
.nw-film-w{display:flex;flex-direction:column}
.nw-film-pic{position:relative;display:block}
.nw-play{position:absolute;left:50%;top:50%;z-index:1;display:grid;place-items:center;width:68px;height:48px;margin:-24px 0 0 -34px;border-radius:12px;
  background:rgba(20,21,25,.62);-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);color:#fff;box-shadow:inset 0 0 0 1.5px rgba(255,255,255,.22);
  transition:transform .3s var(--ease),background-color .3s var(--ease),box-shadow .3s var(--ease)}
.nw-play svg{display:block;width:18px;height:18px;margin-left:2px;fill:currentColor}
.nw-film:hover .nw-play,.nw-film:focus-visible .nw-play{background:#f00;box-shadow:0 6px 26px rgba(255,0,0,.4);transform:scale(1.08)}
@media (prefers-reduced-motion:reduce){.nw-play{transition:none}.nw-film:hover .nw-play,.nw-film:focus-visible .nw-play{transform:none}}
@media (max-width:640px){.nw-hero .nw-credit{left:var(--gutter);right:var(--gutter);top:6.4rem;bottom:auto}}
/* on a phone the films two across (audit 4.2), the play mark scaled with them (still the rounded rectangle) */
@media (max-width:640px){.nw-films{grid-template-columns:repeat(2,minmax(0,1fr));gap:var(--sp-3) .9rem}.nw-film img{border-radius:10px}
  .nw-film span{font-size:.95rem}.nw-play{width:48px;height:34px;margin:-17px 0 0 -24px;border-radius:10px}.nw-play svg{width:14px;height:14px}}
</style>
'''


def site_schema(head):
    """Kenya's site-schema block with this page's WebPage and FAQPage."""
    m = re.search(r'(<!-- site-schema -->\s*<script type="application/ld\+json">)(.*?)(</script>\s*<!-- /site-schema -->)', head, re.S)
    data = json.loads(m.group(2))
    graph = []
    for node in data["@graph"]:
        if node.get("@type") == "WebPage":
            node = dict(node, **{"@id": URL + "#webpage", "url": URL, "dateModified": "2026-12-09", "name": TITLE})
        elif node.get("@type") == "FAQPage":
            node = {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": " ".join(
                    re.sub(r"\s+", " ", plain(p.replace(TBD, "to be confirmed"))).strip() for p in ps)}}
                for q, _, ps in FAQ]}
        graph.append(node)
    data["@graph"] = graph
    return head[:m.start()] + m.group(1) + "\n" + json.dumps(data, indent=1, ensure_ascii=False) + "\n" + m.group(3) + head[m.end():]


def build():
    k = open(KENYA, encoding="utf-8").read()
    b = k.index("<body")
    head, rest = k[:b], k[b:]
    head = re.sub(r"<title>.*?</title>", "<title>%s</title>" % html.escape(TITLE, quote=False), head, count=1)
    for name in ('name="description"', 'property="og:description"'):
        head = re.sub(r'(<meta %s content=")[^"]*(")' % name, lambda m: m.group(1) + html.escape(DESC) + m.group(2), head, count=1)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*(")', lambda m: m.group(1) + html.escape(OG_TITLE) + m.group(2), head, count=1)
    head = re.sub(r'(<meta property="og:image" content=")[^"]*(")',
                  r"\1https://paraglidingatlas.com/assets/v4/img/norway/lofoten.jpg\2", head, count=1)
    head = head.replace("https://paraglidingatlas.com/destinations/kenya.html", URL)
    trip = {"@context": "https://schema.org", "@type": "TouristTrip", "name": "Norway Paragliding Tour",
            "description": "A guided paragliding tour of Norway, 7 to 17 June 2027, from Oslo to the Lofoten islands.",
            "subTrip": [{"@type": "TouristTrip", "name": "Norway Tour", "departureTime": "2027-06-07", "arrivalTime": "2027-06-17"}],
            "itinerary": {"@type": "ItemList", "itemListElement": [
                {"@type": "ListItem", "position": i, "item": {"@type": "Place", "name": n}} for i, (n, _) in enumerate(SITES, 1)]},
            "provider": {"@type": "Organization", "name": "Paragliding Atlas", "url": "https://paraglidingatlas.com/"}}
    head = re.sub(r'<script type="application/ld\+json">\n\{"@context":"https://schema.org","@type":"TouristTrip".*?</script>',
                  lambda _: '<script type="application/ld+json">\n%s\n</script>' % json.dumps(trip, separators=(",", ":"), ensure_ascii=False),
                  head, count=1, flags=re.S)
    head = site_schema(head)
    head = head.replace('<link rel="stylesheet" href="../../../destinations.css', STYLE + '<link rel="stylesheet" href="../../../destinations.css', 1)

    nav = rest[:rest.index('<header class="khero">')]
    nav = re.sub(r'<span class="nav-coords">[^<]*</span>', '<span class="nav-coords">59.9139°N · 10.7522°E</span>', nav, count=1)
    trust = re.search(r'<aside class="v4t-trust".*?</aside>', rest, re.S).group(0)
    tail = rest[rest.index('<section class="cta-band" id="enquire">'):]
    tail = re.sub(r'<span class="n">.*?</span><span class="w">.*?</span></span></div>',
                  # no "From" before a price still to come (it read "From Coming soon" live; audit 2.3)
                  '<span class="n">Price to follow</span><span class="w"><span>7 to 17 June 2027</span> &middot; '
                  '<span>Oslo to Lofoten</span></span></div>', tail, count=1, flags=re.S)
    # Kenya's scripts for parts this page does not have: each found by its note or, on a Kenya page written compactly
    # (tools/v4_trip_calm.py, which also takes out its hero's, Overview's and Flying Etiquette's), by its code
    for marks in (("/* Hero. Five photographs", ".khero-tab"), ("/* Overview prototype.", "kovGlory"),
                  ("/* Packing kit:", ".kkit-item"), ("/* Flying Etiquette:", "etqPin")):
        m = next((m for m in re.finditer(r"<script>.*?</script>", tail, re.S) if any(k in m.group(0) for k in marks)), None)
        if m:
            tail = tail[:m.start()].rstrip(" \n") + "\n" + tail[m.end():].lstrip("\n")

    body = (BODY.replace("SITES", sites_html()).replace("FILMS", films_html()).replace("TRUST", trust)
            .replace("FAQS", faq_html()).replace("HERO", HERO).replace("FILM\"", FILM + "\"")
            .replace(">TBD<", ">%s<" % TBD).replace("</small> TBD<", "</small> %s<" % TBD)
            .replace("dates TBD", "dates " + TBD))
    page = head + nav + body + tail
    page = page.replace("—", ",")
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(page)


def main():
    build()
    print("v4_norway: wrote %s" % os.path.relpath(OUT, ROOT))


if __name__ == "__main__":
    main()
