#!/usr/bin/env python3
"""
The v4 pass: v4's changes to the pages the v2 generators write.

The episode, knowledge base, topic and text pages in prototypes/v4/ are built
by the same generators as v2 (tools/v2_episode.py --site v4, tools/v2_twin.py
--site v4). Rather than branch those generators (v2 must stay byte-identical),
v4's changes to those pages live here and run after them. Idempotent.

    python3 tools/v4_pass.py                 # every v4 page
    python3 tools/v4_pass.py episodes/x.html

Rebuild order for v4:
    python3 tools/v2_episode.py --site v4 --all
    python3 tools/v2_twin.py --site v4
    python3 tools/v4_pass.py
    python3 tools/v2_localize.py --site v4
    ./build.sh

What it does
  titles   an episode's on-screen title is the short part; the rest of the
           title sits under it, smaller. Every word stays in the <h1>.
  kb fold  a knowledge base section's long paragraphs fold under "Read more";
           its title, summary line and sources stay in view.
  kb figs  the knowledge base figures, redrawn with the kit (tools/v4_kbsvg.py,
           prototypes/v4/img/kb/), in place of the pictures: inline where
           they are small or carry words (the site's type), a lazy <img>
           where large and wordless; the alt text kept as the drawing's
           title; og:image untouched. Flight Mechanics opens on the kit's
           three-view (tools/v4_figs.py).
  globe    an episode whose place is on the site's globe opens on a globe
           turned to it (tools/v4_globe.py), with its coordinates, range and
           bearing from Oslo in the instrument font.
  video    an episode's film is its sharp still and the site's play button
           until it is pressed; then the YouTube embed takes its place
           (episode_video, audit 7.3).
  tags     an episode's topics with a page are chips; the rest one plain
           line under them, "Also: ..." (episode_tags, audit 7.4).
"""
import html
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V4 = os.path.join(ROOT, "prototypes", "v4")
LONG = 50          # a big title longer than this is split
SHORT = 12         # ... but never into a head shorter than this


def plain(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def split_title(big):
    """(pre, head, tail) of an on-screen title: the head is shown large."""
    pre = ""
    # "Luc Armant talks about X" / "Bruce Goldsmith explains X": the speaker goes above
    m = re.match(r"^(.{3,40}?\b(?:talks about|explains|on))\s+(.+)$", big, re.I)
    if m and len(plain(m.group(2))) >= SHORT and re.match(r"^[A-Z]", m.group(1)) and len(plain(big)) > LONG:
        pre, big = m.group(1), m.group(2)
    if len(plain(big)) <= LONG:
        return pre, big, ""
    # the first natural break that leaves a head of a readable length
    best = None
    for sep in (": ", " - ", " – ", ", ", "? ", " | ", " #", " by ", " from ", " to ", " with ", " and ", " in the "):
        i = big.find(sep)
        while i != -1:
            head = big[:i + (1 if sep.startswith("?") else 0)]
            if SHORT <= len(plain(head)) <= LONG:
                if best is None or (i > best[0] and sep != " #"):
                    best = (i, sep)
            i = big.find(sep, i + 1)
        if best:
            break
    if not best:
        return pre, big, ""
    i, sep = best
    keep = sep.strip() if sep.strip() in ("?", ":") else ""
    head = big[:i] + keep
    tail = big[i + len(sep):]
    if sep == " #":
        tail = "#" + tail
    elif sep.strip() not in (",", ":", "-", "–", "|", "?"):
        tail = sep.strip() + " " + tail          # "by Brett Janaway" keeps its word
    return pre, head.strip(), tail.strip()


def titles(src):
    m = re.search(r'(<h1\b[^>]*>)(.*?)(</h1>)', src, re.S)
    if not m or 'class="ep2-h1"' not in m.group(2) or "ep2-pre" in m.group(2) or "is-split" in m.group(2):
        return src
    h = m.group(2)
    big = re.search(r'<span class="ep2-h1">(.*?)</span>', h, re.S)
    pre, head, tail = split_title(big.group(1))
    if not pre and not tail:
        return src
    new = '<span class="ep2-h1 is-split">%s</span>' % head
    if pre:
        new = '<span class="ep2-pre">%s</span> ' % pre + new
    h2 = h.replace(big.group(0), new, 1)
    if tail:
        sub = re.search(r'<span class="ep2-sub">(.*?)</span>', h2, re.S)
        if sub:
            h2 = h2.replace(sub.group(0), '<span class="ep2-sub">%s &middot; %s</span>' % (tail, sub.group(1)), 1)
        else:
            h2 = h2.replace(new, new + ' <span class="ep2-sub">%s</span>' % tail, 1)
    # the "with <name>" line says the name twice when the speaker line already does
    w = re.search(r'<span class="ep2-with">with <strong>(.*?)</strong></span>\s*', h2, re.S)
    if pre and w and plain(w.group(1)).split()[0] in plain(pre):
        h2 = h2.replace(w.group(0), "", 1)
    return src[:m.start(2)] + h2 + src[m.end(2):]


KB_FOLD = re.compile(r'\s*(?:<p class="k-lead">(.*?)</p>)?\s*<details class="v4-fold k-more"><summary>Read more</summary>'
                     r'(.*)</details>\s*', re.S)


def kb_fold(src):
    """A knowledge base section shows its title and its one-line summary on the
    left; on the right its first paragraph is open (.k-lead), so the column
    beside the summary is never an empty half, and the rest folds under "Read
    more" (still in the HTML; audit 22 Dec 2026, 8.1). The sources (the "From"
    chips) stay in view. Idempotent: an earlier fold, with or without its lead
    taken out, is opened up and folded again the same way."""
    def one(m):
        body = m.group(2)
        if not body.strip() or "</section>" in body or '<div class="r">' in body:
            return m.group(0)     # empty, or a column without sources reaching into the next section
        f = KB_FOLD.fullmatch(body)
        if f:
            body = ("<p>%s</p>" % f.group(1) if f.group(1) is not None else "") + f.group(2)
        p = re.match(r"\s*<p>(.*?)</p>", body, re.S)
        if not p:
            return m.group(0)
        rest = body[p.end():]
        out = '<p class="k-lead">%s</p>' % p.group(1)
        if rest.strip():
            out += '<details class="v4-fold k-more"><summary>Read more</summary>' + rest.strip() + '</details>'
        return m.group(1) + out + m.group(3)
    return re.sub(r'(<div class="r">)(.*?)(<div class="chips">)', one, src, flags=re.S)


_pins = None


def pins():
    """The site's own globe pins (globe-episodes.js): slug -> the pin."""
    global _pins
    if _pins is None:
        src = open(os.path.join(ROOT, "globe-episodes.js"), encoding="utf-8").read()
        import json
        _pins = json.loads(src[src.index("{"):src.rindex("}") + 1])
    return _pins


def episode_globe(rel, src):
    """An episode whose story has a place on the site's globe opens on a globe
    turned to it; the others keep the usual opening. The pin, the range and
    the bearing are the podcast globe's own (from Oslo, as its popup says)."""
    if "v4-globe-wrap" in src:
        return src
    slug = rel.split("/")[-1][:-5]
    p = pins().get(slug)
    if not p or p.get("home"):
        return src
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import v4_globe as G
    lat, lon = p["lat"], p["lon"]
    ns, ew = ("N" if lat >= 0 else "S"), ("E" if lon >= 0 else "W")
    coord = "%.2f\u00b0%s %.2f\u00b0%s" % (abs(lat), ns, abs(lon), ew)
    title = "A globe turned to %s, where this episode is from" % coord
    desc = "The episode's pin on the podcast globe, %s, %s km %s of Oslo." % (coord, format(p["km"], ","), p["card"])
    svg = G.globe(lat, lon, slug[:24], title, desc)
    block = '\n  <div class="v4-globe-wrap">%s</div>' % svg
    line = '<p class="v4-coord"><span>%s</span><span>%s km %s of Oslo</span></p>' % (coord, format(p["km"], ","), p["card"])
    src = src.replace('<header class="cd-head">', '<header class="cd-head v4-has-globe">' + block, 1)
    src = re.sub(r'(<p class="cd-epno">.*?</p>)', lambda m: m.group(1) + "\n    " + line, src, count=1, flags=re.S)
    return src


_meta = None


def meta():
    global _meta
    if _meta is None:
        import json
        _meta = {e["slug"]: e for e in json.load(open(os.path.join(ROOT, "episode-meta.json"), encoding="utf-8"))}
    return _meta


def minutes(e):
    m = re.match(r"(\d+)", e.get("duration_label") or "")
    return int(m.group(1)) if m else 0


def topic_log(name, eps, ident, where=None):
    """The topic's conversations as a log: one bar per episode, placed by its
    publish date, as tall as it is long. Real dates, real lengths."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import datetime as dt
    import v4_draw as K
    dated = [(dt.date.fromisoformat(e["published"]), minutes(e), e) for e in eps if e.get("published")]
    if len(dated) < 2:
        return ""
    W, H = 640, 300
    x0, x1, yb, yt = 40, 610, 236, 46
    d0 = dt.date(min(x[0] for x in dated).year, 1, 1)
    d1 = dt.date(max(x[0] for x in dated).year + 1, 1, 1)
    span = (d1 - d0).days
    X = lambda day: x0 + (x1 - x0) * (day - d0).days / span
    top = max(x[1] for x in dated) or 1
    Y = lambda m: yb - (yb - yt) * m / top
    und = len(eps) - len(dated)
    d = K.Drawing(W, H, "tg-" + ident, "The %s conversations by date and length" % name, inline_css=False, desc=
                  ("Each bar is one of the %d conversations %s, placed by the date it was published and as tall as it "
                  "is long; the longest is %d minutes.%s" % (len(eps), where or "tagged " + name, top,
                  (" 1 has no publish date and is not drawn." if und == 1 else
                   " %d have no publish date and are not drawn." % und) if und else "")))
    d.backdrop(glow=((x0 + x1) / 2, yb - 70), glow_r=200, sheet=False)
    d.line((x0, yb), (x1, yb), "outline")
    y = d0.year
    while dt.date(y, 1, 1) <= d1:
        xx = X(dt.date(y, 1, 1))
        d.line((xx, yb), (xx, yb + 8), "hair")
        if dt.date(y, 1, 1) < d1:
            d.text((xx + 4, yb + 22), str(y), "sub")
        for q in (4, 7, 10):
            if dt.date(y, q, 1) < d1:
                qx = X(dt.date(y, q, 1))
                d.line((qx, yb), (qx, yb + 4), "hair")
        y += 1
    longest = max(dated, key=lambda x: x[1])
    # every bar in one path and every top in another (a round cap on a zero
    # length segment is a dot): the same drawing in a fraction of the bytes
    bars, tops = [], []
    for day, m, e in sorted(dated, key=lambda x: x[0]):
        if e is longest[2]:
            continue
        xx = X(day)
        bars.append("M%s %sV%s" % (K.f(xx), K.f(yb), K.f(Y(m))))
        tops.append("M%s %sh0" % (K.f(xx), K.f(Y(m))))
    d.raw('<path class="d" d="%s"/>' % "".join(bars))
    d.raw('<path d="%s" stroke="#f6f4f4" stroke-width="4.4" stroke-linecap="round" fill="none"/>' % "".join(tops))
    lx0 = X(longest[0])
    d.line((lx0, yb), (lx0, Y(longest[1])), "accent")
    d.dot((lx0, Y(longest[1])), 2.2, accent=True)
    # the one dimension: the longest, in minutes
    lx = X(longest[0])
    d.line((x0 - 8, Y(longest[1])), (lx - 6, Y(longest[1])), "ghost")
    d.text((x0 - 8, Y(longest[1]) - 6), "%d min" % longest[1], "val")
    d.text((x1, yt - 22), "Minutes", "sub", "end")
    return d.svg("v4-tg-log")


def topic_page(rel, src):
    """A topic opens like the knowledge base: a drawing and a stats row; the
    three newest conversations lead as a featured row."""
    if "v4-tg-top" in src:
        return src
    slugs = re.findall(r'<a class="tg-ep-link" href="\.\./episodes/([^"]+)\.html"', src)
    eps = [meta()[x] for x in slugs if x in meta()]
    if not eps:
        return src
    name = re.sub(r"<[^>]+>", "", re.search(r"<h1>(.*?)</h1>", src, re.S).group(1)).lstrip("#").strip()
    mins = sum(minutes(e) for e in eps)
    chap = sum(len(e.get("chapters") or []) for e in eps)
    series = len(set(e.get("series") for e in eps if e.get("series")))
    stats = ('<dl class="v4-stats">'
             '<div><dt>Listening</dt><dd>%dh %02dm</dd></div>'
             '<div><dt>Chapters</dt><dd>%d</dd></div>'
             '<div><dt>Series</dt><dd>%d</dd></div></dl>') % (mins // 60, mins % 60, chap, series)   # the count is the intro's (7.8)
    log = topic_log(name, eps, rel.split("/")[-1][:-5])
    src = src.replace('<header class="kit-hero is-sky v2-tg-hero">', '<header class="kit-hero is-sky v2-tg-hero v4-tg-top">', 1)
    src = re.sub(r'(<p class="kit-intro">.*?</p>)(\s*</div>)', lambda m: m.group(1) + "\n  " + stats + m.group(2) +
                 ('\n  <figure class="v4-tg-fig">%s</figure>' % log if log else ""), src, count=1, flags=re.S)
    # the featured row: the three newest, larger
    items = re.findall(r'<li class="tg-ep"[^>]*data-date="([^"]*)"[^>]*>(.*?)</li>', src, re.S)
    items = sorted([i for i in items if i[0]], key=lambda i: i[0], reverse=True)[:3]
    if len(items) == 3:
        cards = ""
        for date, body in items:
            a = re.search(r'<a class="tg-ep-link" href="([^"]+)">(.*?)</a>', body, re.S)
            im = re.search(r'<span class="tg-thumb[^"]*">(.*?)</span>', a.group(2), re.S)
            img = im.group(1) if im else ""
            ser = re.search(r'<span class="tg-ep-series">(.*?)</span>', a.group(2), re.S).group(1)
            h = re.search(r"<h2>(.*?)</h2>", a.group(2), re.S).group(1)
            cards += ('<a class="v4-feat" href="%s"><span class="v4-feat-art">%s</span><span class="v4-feat-s">%s</span>'
                      '<span class="v4-feat-t">%s</span></a>' % (a.group(1), img, ser, h))
        row = ('\n<section class="v4-feat-row" aria-label="Newest"><div class="kit-in"><span class="kit-kicker">Newest</span>'
               '<div class="v4-feat-grid">%s</div></div></section>\n' % cards)
        src = src.replace('<p class="tg-answer">', row + '<p class="tg-answer">', 1)
    return src


def topic_feat_art(src):
    """Audit 22 Dec 2026, 7.3 (tags-safety-2): the topic's three lead cards are 340 to 520px wide, and their
    picture was the 320px still (mqdefault). They take YouTube's 480px one (hqdefault: 4:3, the film's 16:9
    frame between two black bands, which the cards' 16:9 crop cuts away; the wider first card's 16:10 frame is
    scaled to cut them too, src/v2.css). The list's small thumbnails keep the 320px still. Idempotent."""
    row = re.search(r'<section class="v4-feat-row".*?</section>', src, re.S)
    if not row:
        return src
    new = re.sub(r'(<span class="v4-feat-art"><img src="https://i\.ytimg\.com/vi/[\w-]+/)mqdefault\.jpg" width="320" height="180"',
                 r'\1hqdefault.jpg" width="480" height="360"', row.group(0))
    return src[:row.start()] + new + src[row.end():]


def topic_stats_trim(src):
    """The topic's stats row without what the line above it already says or what it cannot know (audit 22 Dec 2026,
    7.8): the count of conversations is the intro's first words ("30 conversations, 29 with a full transcript."),
    so the row's "Conversations 30" went; a listening time of "0h 00m" or no chapters means the lengths and chapters
    are not known (the films), not that there are none, so those go too. A row left with one figure is no row (the
    films' topics kept a lone "Series 1": Norway, Oslo, Pegalajar, Spain, Task Highlights; audit 7.8, repair), so
    then the whole row goes. Idempotent."""
    m = re.search(r'<dl class="v4-stats">(.*?)</dl>', src, re.S)
    if not m:
        return src
    items = re.findall(r"<div><dt>[^<]*</dt><dd>[^<]*</dd></div>", m.group(1))
    keep = [i for i in items if not re.search(r"<dt>Conversations</dt>|<dd>0h 00m</dd>|<dt>Chapters</dt><dd>0</dd>", i)]
    if len(keep) < 2:
        keep = []
    if keep == items:
        return src
    dl = ('<dl class="v4-stats">%s</dl>' % "".join(keep)) if keep else ""
    return src[:m.start()] + dl + src[m.end():]


def topic_empty_desc(src):
    """A card whose episode has no summary had an empty line under its title (audit 22 Dec 2026, 7.8: the Safety page's
    Urs Haari answer): it takes the episode's chapter titles, or, with none, the first sentence the episode's own page
    gives as its description. Nothing is written that the site does not already say. Idempotent."""
    def fill(m):
        slug = m.group(2)
        e = meta().get(slug, {})
        chap = [c.get("title", "").strip() for c in (e.get("chapters") or []) if c.get("title")]
        if chap:
            t = chap[:3]
            text = "Chapters: " + (", ".join(t[:-1]) + " and " + t[-1] if len(t) > 1 else t[0]) + "."
        else:
            p = os.path.join(V4, "episodes", slug + ".html")
            d = re.search(r'<meta name="description" content="([^"]*)"', open(p, encoding="utf-8").read()) if os.path.exists(p) else None
            if not d or not d.group(1).strip():
                return m.group(0)
            text = re.split(r"(?<=[.!?])\s", d.group(1).strip(), maxsplit=1)[0]
        return m.group(1) + '<p class="tg-ep-fb">%s</p>' % text
    return re.sub(r'(<a class="tg-ep-link" href="\.\./episodes/([^".]+)\.html">(?:(?!</a>).)*?)<p></p>', fill, src, flags=re.S)


def topic_feat_marks(src):
    """The three newest lead as the featured row; the list under them leaves them out (audit 22 Dec 2026, 2.11: each
    showed twice, one above the other). They stay in the list's HTML, marked is-feat and hidden by src/v2.css, so
    every conversation is still in the served page, the topics' traces (tools/v4_topics.py) still count them, and
    the sort (tags-sort.js) moves them with the rest. Idempotent."""
    row = re.search(r'<section class="v4-feat-row".*?</section>', src, re.S)
    if not row:
        return src
    feat = set(re.findall(r'<a class="v4-feat" href="([^"]+)"', row.group(0)))

    def mark(m):
        if "is-feat" in m.group(1) or m.group(3) not in feat:
            return m.group(0)
        return '<li class="%s is-feat"%s' % (m.group(1), m.group(2)) + m.group(0)[m.end(2) - m.start(0):]
    return re.sub(r'<li class="(tg-ep[^"]*)"([^>]*>\s*<a class="tg-ep-link" href="([^"]+)")', mark, src)


# "Fly it yourself" (step 5): an episode whose place is within reach of a trip
# links to it. The trips' places and next dates as the site states them.
TRIPS = [("India", "Bir Billing", (32.04, 76.72), "15 to 24 Mar 2027", "destinations/india.html"),
         ("Kenya", "Kerio Valley", (0.72, 35.65), "18 to 29 Jan 2028", "destinations/kenya.html"),
         ("Panchgani", "Panchgani", (17.92, 73.82), "14 to 21 Feb 2028", "destinations/panchgani.html")]


def km(a, b):
    import math
    la1, lo1, la2, lo2 = map(math.radians, [a[0], a[1], b[0], b[1]])
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371.0 * 2 * math.asin(math.sqrt(h))


# YouTube has no maxresdefault (nor sddefault) still for these videos: i.ytimg.com answered 404 for them on 24 Dec
# 2026, when the other 90 episode films had one. Their sharp layer is hqdefault, 480 wide.
NO_MAXRES = {"TuRx8zd3NrE"}      # Jean-Baptiste Chandelier
YT_PLAYER = re.compile(r'(<div class="cd-player" style="[^"]*--cd-poster:url\(https://i\.ytimg\.com/vi/([\w-]+)/mqdefault\.jpg\))(">\s*'
                       r'<span class="cd-player-corner cd-pc-tl"></span>\s*<span class="cd-player-corner cd-pc-br"></span>\s*)'
                       r'<iframe src="(https://www\.youtube-nocookie\.com/embed/[\w-]+\?[^"]*)" title="([^"]*)"[^>]*></iframe>')
YT_PLAY = ('<svg viewBox="0 0 10 10" aria-hidden="true"><path d="M2 1.2v7.6c0 .5.5.8.9.5l5.9-3.8c.4-.2.4-.8 0-1L2.9.7C2.5.4 '
           '2 .7 2 1.2z"/></svg>')     # the media pages' play mark (tools/v4_media.py PLAY)


def episode_video(src):
    """Audit 22 Dec 2026, 7.3: the episode's film as its picture until it is asked for. The page drew a 320px still
    (mqdefault) blown up to the player's width while the YouTube embed and the megabyte it brings loaded with the
    page. Now the player shows the film's sharp still (maxresdefault, over the small one, which a card has usually
    put in the cache already, so it shows at once) and the site's play button, the owner's rounded rectangle
    (.md-play's, never round); pressing it, or any timestamp, puts the embed in its place and plays
    (episodes/episode-sync.js). The button is the film's YouTube link, so with no script it still plays there.
    The embed's address stays in the page (data-embed): tools/v4_ux.py knows a filmed episode by it."""
    def one(m):
        head, vid, mid, embed, title = m.groups()
        hi = "hqdefault" if vid in NO_MAXRES else "maxresdefault"
        return ('%s;--cd-hi:url(https://i.ytimg.com/vi/%s/%s.jpg)%s'
                '<a class="cd-yt" href="https://www.youtube.com/watch?v=%s" target="_blank" rel="noopener" data-embed="%s" '
                'data-title="%s" aria-label="Play %s"><span class="cd-yt-in">%s</span></a>'
                % (head, vid, hi, mid, vid, embed, title, title, YT_PLAY))
    return YT_PLAYER.sub(one, src, count=1)


def episode_tags(src):
    """Audit 22 Dec 2026, 7.4: an episode's topics were chips of two kinds, an outlined one for a topic with a page
    and a filled one, that looked the same to a finger but went nowhere, for a topic without. A topic with a page
    stays a chip (one style, src/v2.css); the rest are a plain line under them, "Also: Colombia, Roldanillo,
    Tourism" (only the line, unlabelled, where no topic has a page). Idempotent."""
    m = re.search(r'(<div class="cd-tags[^"]*">)(.*?)(\n?[ \t]*</div>)', src, re.S)
    if not m or '<span class="cd-tag">' not in m.group(2):
        return src
    names = re.findall(r'<span class="cd-tag">([^<]*)</span>', m.group(2))
    rest = re.sub(r'\n?[ \t]*<span class="cd-tag">[^<]*</span>', "", m.group(2))
    line = '<p class="cd-tags-also">%s%s</p>' % ("Also: " if "<a " in rest else "", ", ".join(n.strip() for n in names))
    if "<a " in rest:
        return src[:m.start()] + m.group(1) + rest + m.group(3) + "\n        " + line + src[m.end():]
    return src[:m.start()] + line + src[m.end():]


def episode_extras(rel, src):
    """The phone bar (Play, Next) and, where the place is a trip's, the bridge."""
    slug = rel.split("/")[-1][:-5]
    if "v4-epbar" not in src:
        nxt = re.search(r'<a class="ep2-card" href="([^"]+)">.*?<span class="ep2-card-t">(.*?)</span>', src, re.S)
        bar = '\n<div class="v4-epbar" id="v4Epbar"><button type="button" class="btn-solid v4-play"><span>Play</span></button>'
        if nxt:
            bar += '<a class="btn-lines v4-next" href="%s"><span class="v4-next-k">Next</span> %s</a>' % (nxt.group(1), nxt.group(2))
        bar += "</div>\n"
        src = src.replace("</div><!-- /.page-wrap -->", bar + "</div><!-- /.page-wrap -->", 1)
    p = pins().get(slug)
    if p and not p.get("home") and "v4-bridge" not in src:
        for name, place, at, when, href in TRIPS:
            if km((p["lat"], p["lon"]), at) < 400:
                link = '<a class="v4-bridge" href="../%s"><span>Fly it yourself</span> %s, %s <i aria-hidden="true">&rarr;</i></a>' % (href, place, when)
                src = src.replace('</p>', '</p>', 1)
                src = re.sub(r'(<p class="v4-coord">.*?</p>)', lambda m: m.group(1) + "\n    " + link, src, count=1, flags=re.S)
                break
    return src


TEXT_PAGES = ("terms.html", "privacy-policy.html", "cookie-policy.html", "participant-agreement.html",
              "corrections.html", "safety-and-disclosure.html", "mission.html")


NEXT_ARROW = re.compile(r'(<a class="v4-next-a"[^>]*>(?:(?!</a>).)*?)(?:<span class="v4-nw">)?([^\s<>]+)(?:</span>)?\s*'
                        r'(<i aria-hidden="true">(?:&rarr;|\u2192)</i>)</a>', re.S)


def next_arrow(rel, src):
    """The next step's arrow goes with its last word (audit 22 Dec 2026, 9.7): the link is set as running text, so a
    line breaks between words, and the last word and the arrow share a nowrap span (the arrow stood apart, beside the
    words, as a flex item of its own). English pages only: a translated page is made from its English page."""
    if rel.split("/")[0] in ("de", "fr", "es", "zh"):
        return src
    return NEXT_ARROW.sub(lambda m: '%s<span class="v4-nw">%s&nbsp;%s</span></a>' % m.groups(), src)


def next_step(rel, src):
    """Every page ends on one clear next step (step 5), in words the site
    already uses: the text pages on the call, the library on the topics, a
    topic on the library."""
    if "v4-next" in src:
        return next_arrow(rel, src)
    up = "../" * rel.count("/")
    if rel in TEXT_PAGES:
        band = ('<section class="v4-next"><div class="v4-next-in"><span class="kit-kicker">Ready To Touch The Sky With Glory?</span>'
                '<a class="v4-next-a" href="https://calendar.app.google/HaJMYuiomt5Db9eh8" target="_blank" rel="noopener">'
                'Book a free 30-minute, no obligation virtual <span class="v4-nw">call&nbsp;<i aria-hidden="true">&rarr;</i></span></a></div></section>')
    elif rel == "library.html":
        band = ('<section class="v4-next"><div class="v4-next-in"><span class="kit-kicker">Browse by subject</span>'
                '<a class="v4-next-a" href="tags.html"><span class="v4-nw">Topics&nbsp;<i aria-hidden="true">&rarr;</i></span></a></div></section>')
    elif rel.startswith("tags"):
        def conv(m):
            inner = re.sub(r'<a href="([^"]*library\.html)">', r'<a class="is-next" href="\1">', m.group(2))
            return '<div class="%s v4-next v4-next-tg" role="navigation" aria-label="Next">%s</div>' % (m.group(1), inner)
        src = re.sub(r'<p class="(tg-back[^"]*)">(.*?)</p>', conv, src, count=1, flags=re.S)
        return src
    else:
        return src
    return src.replace("</div><!-- /.page-wrap -->", band + "\n</div><!-- /.page-wrap -->", 1)


# Expeditions has its own page (owner, 19 Oct: "the expeditions tab ... is just an off copy of leftover
# material at homepage"); it was index.html#destinations
NAV = [("Expeditions", "expeditions.html", ("expeditions", "destinations/", "enquire.html")),
       ("Podcast", "podcast.html", ("podcast.html", "library.html", "episodes/", "tags", "samples/library")),
       ("Knowledge Base", "knowledge-base.html", ("knowledge-base",)),
       ("About", "about.html", ("about.html", "mission.html", "partners.html"))]


def nav(rel, src):
    """The header (owner's decision 5): Expeditions, Podcast, Knowledge Base,
    About, then Enquire. Sitemap is in the footer. The current section is
    marked (aria-current)."""
    m = re.search(r'<div class="nav-links">.*?</div>', src, re.S)
    if not m:
        old = re.search(r'<div class="nav-links v4-nav">.*?</div>', src, re.S)
        if old and 'index.html#destinations">Expeditions' in old.group(0):
            # a page written before Expeditions had its own page: point the link there
            up = "../" * rel.count("/")
            blk = re.sub(r'<a href="(?:\.\./)*index\.html#destinations"[^>]*>Expeditions</a>',
                         '<a href="%sexpeditions.html"%s>Expeditions</a>' % (
                             up, ' aria-current="page" class="is-here"' if any(rel.startswith(x) for x in NAV[0][2]) else ""),
                         old.group(0))
            return src[:old.start()] + blk + src[old.end():]
        return src
    if "v4-nav" in m.group(0):
        return src
    up = "../" * rel.count("/")
    items = []
    for i, (label, href, starts) in enumerate(NAV):
        here = any(rel.startswith(x) for x in starts)
        items.append('<a href="%s%s"%s>%s</a>' % (up, href, ' aria-current="page" class="is-here"' if here else "", label))
    new = '<div class="nav-links v4-nav">\n    ' + '\n    <span class="nav-sep">|</span>\n    '.join(items) + "\n  </div>"
    return src[:m.start()] + new + src[m.end():]


KBSVG = os.path.join(V4, "img", "kb")
INLINE_MAX = 12 * 1024           # compressed bytes: a larger wordless drawing is fetched lazily instead
PIC = re.compile(r'<picture><source srcset="[^"]*?assets/images/(kb-[a-z0-9-]+)\.webp" type="image/webp">'
                 r'<img src="[^"]*" alt="([^"]*)" width="(\d+)" height="(\d+)"([^>]*)></picture>')
DONE = re.compile(r'<(?:svg|img)(?=[^>]*class="kbd)[^>]*?data-kb="([a-z0-9-]+)".*?<!--/kb-->', re.S)   # either attribute order


def kb_figure(name, alt, w, h, hero, up="../"):
    """One figure's markup (None when it has no redraw); up leads from the page to v4's root."""
    import gzip
    a = html.unescape(alt)
    if name == "kb-flight-mechanics":
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import v4_figs
        svg = v4_figs.three_view("wide")
        svg = re.sub(r'(<title id="[^"]*">).*?(</title>)', lambda m: m.group(1) + html.escape(a) + m.group(2), svg, 1)
        return svg.replace('<svg class="dk ', '<svg data-kb="%s" class="kbd kbd-tv dk ' % name, 1).replace(
            'class="kbd kbd-tv dk', 'class="kbd kbd-tv dk', 1) + "<!--/kb-->"
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import v4_lens
    if name in v4_lens.names():
        # drawn with the kit (tools/v4_lens.py, which lists the Dark Side's too): the drawing's title and
        # description are its alt text. A drawing in a band, or beside a quote (side), may bring a phone version,
        # shown instead of the wide one at phone widths (.kbd-p), so it reads without scrolling sideways or being
        # cropped (side figures since audit 22 Dec 2026, 8.5)
        wide, phone = v4_lens.build(name)
        par = {True: "xMaxYMid meet", "side": "xMaxYMid slice"}.get(hero, "xMidYMid meet")
        out = wide.replace('<svg class="dk ', '<svg data-kb="%s" class="kbd%s%s dk ' % (
            name, " kbd-hero" if hero is True else "", " has-p" if phone and hero is not True else ""), 1
            ).replace(' role="img"', ' preserveAspectRatio="%s" role="img"' % par, 1)
        if phone and hero is not True:
            out += phone.replace('<svg class="dk ', '<svg data-kbp="%s" class="kbd kbd-p dk ' % name, 1)
        return out + "<!--/kb-->"
    fp = os.path.join(KBSVG, name + ".svg")
    if not os.path.exists(fp):
        return None
    src = open(fp, encoding="utf-8").read().strip()
    body = src[src.index(">") + 1:src.rindex("</svg>")]
    words = "<text" in body
    if hero is not True and not words and len(gzip.compress(src.encode(), 9)) > INLINE_MAX:
        return ('<img class="kbd" data-kb="%s" src="%simg/kb/%s.svg" alt="%s" width="%s" height="%s" loading="lazy" '
                'decoding="async"><!--/kb-->' % (name, up, name, alt, w, h))
    vb = re.search(r'viewBox="([^"]+)"', src).group(1)
    return ('<svg class="kbd%s" data-kb="%s" viewBox="%s" preserveAspectRatio="%s" role="img" aria-labelledby="%s-t" '
            'style="aspect-ratio:%s/%s"><title id="%s-t">%s</title>%s</svg><!--/kb-->' % (
                " kbd-hero" if hero is True else "", name, vb, {True: "xMaxYMid meet", "side": "xMaxYMid slice"}.get(hero, "xMidYMid meet"), name,
                w, h, name, html.escape(a), body))


def kb_figures(src, up="../"):
    """Swap each knowledge base picture (or an earlier swap) for its kit redraw (up: from the page to v4's root)."""
    def alt_of(m):
        t = re.search(r'<title id="[^"]*">(.*?)</title>', m.group(0)) or re.search(r'alt="([^"]*)"', m.group(0))
        return html.escape(html.unescape(t.group(1)), quote=True)

    def dims(m):
        v = re.search(r'aspect-ratio:(\d+)/(\d+)', m.group(0)) or re.search(r'width="(\d+)" height="(\d+)"', m.group(0))
        return v.groups() if v else ("2400", "900")

    def pic(m):
        before = src[max(0, m.start() - 60):m.start()]
        hero = True if "k-hero-media" in before else ("side" if "bf-media" in before else False)
        out = kb_figure(m.group(1), m.group(2), m.group(3), m.group(4), hero, up)
        return out or m.group(0)

    def again(m):
        before = src[max(0, m.start() - 60):m.start()]
        hero = True if "k-hero-media" in before else ("side" if "bf-media" in before else False)
        w, h = dims(m)
        return kb_figure(m.group(1), alt_of(m), w, h, hero, up) or m.group(0)
    src = DONE.sub(again, src)
    return PIC.sub(pic, src)


def trip_paths(src):
    """Paths inside the Kenya map's panels (HTML kept in a data attribute, so the localizer does not see them):
    written for the live page (../assets/), they miss from prototypes/v4/destinations/. From here they reach
    the same files; after the switch-over they still do (a path cannot climb above the site's root)."""
    return re.sub(r'data-panel="[^"]*"', lambda m: m.group(0).replace("&quot;../assets/", "&quot;../../../assets/"), src)


def trip_dials(src):
    """The trips' season and vario dials, finished with the kit's hairlines: an inner ring with the month
    boundaries on the season dial, half-step ticks on the vario. Geometry only; no new labels or values."""
    import math

    def ln(cx, cy, r0, r1, deg):
        a = math.radians(deg)
        return '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (
            cx + r0 * math.sin(a), cy - r0 * math.cos(a), cx + r1 * math.sin(a), cy - r1 * math.cos(a))

    def season(m):
        if "v4k-h" in m.group(0):
            return m.group(0)
        ticks = "".join(ln(120, 120, 74, 80, 15 + 30 * i) for i in range(12))
        add = '<g class="v4k-h"><circle cx="120" cy="120" r="74"/>%s</g>' % ticks
        return m.group(0).replace("</svg>", add + "</svg>")

    def vario(m):
        if "v4k-h" in m.group(0):
            return m.group(0)
        ticks = "".join(ln(120, 120, 95, 101, -90 + 11.25 * i) for i in range(1, 16, 2))
        add = '<g class="v4k-h"><path d="M34.00 120.00A86 86 0 0 1 206.00 120.00"/>%s</g>' % ticks
        return m.group(0).replace('<line class="needle"', add + '<line class="needle"', 1)
    src = re.sub(r'<svg class="kseason".*?</svg>', season, src, flags=re.S)
    return re.sub(r'<svg class="kvario".*?</svg>', vario, src, flags=re.S)


def kb_index_art(src):
    """The knowledge base index paints each category's picture faintly behind it (--art): the kit's drawing
    in place of the old picture, where one exists, as its wordless copy (img/kb/*-art.svg, tools/v4_lens.py):
    a background cannot use the page's fonts or the kit's styles (audit 22 Dec 2026, 8.7)."""
    def swap(m):
        fp = os.path.join(KBSVG, m.group(2) + "-art.svg")
        return "--art:url('img/kb/%s-art.svg')" % m.group(2) if os.path.exists(fp) else m.group(0)
    return re.sub(r"--art:url\('([^']*?)assets/images/(kb-[a-z0-9-]+)\.webp'\)", swap, src)


def icon(rel, src):
    """The tab icon: the same picture at 96px (prototypes/v4/img/favicon-96.png, 4 KB) in place of the
    256px original (18 KB) that every page fetched on arrival. Browsers show it at 16 to 32px; 96 is a
    multiple of 48, the size search results ask for. The home-screen icon (apple-touch-icon) is unchanged."""
    up = "../" * rel.count("/")
    return re.sub(r'<link rel="icon" type="image/png" href="[^"]*assets/logo/favicon\.png[^"]*">',
                  '<link rel="icon" type="image/png" href="%simg/favicon-96.png">' % up, src)


NF_FIND = ('<p class="v4-404-find"><a class="btn-solid" href="index.html" data-hover><span>Back to the home page</span></a>'
           '<a class="btn-lines" href="sitemap.html" data-v4-search>Search the site</a></p>')


def not_found(src):
    """The 404 page: the way home as the orange button (audit 22 Dec 2026, 9.10), and beside it search, the
    quickest way to a page that moved (the button opens it; a plain link to the sitemap without JavaScript).
    The row is written whole each run."""
    if '<p class="v4-404-find">' in src:
        return re.sub(r'<p class="v4-404-find">.*?</p>', lambda m: NF_FIND, src, count=1, flags=re.S)
    return src.replace("through the doors below.</p>", "through the doors below.</p>\n" + NF_FIND, 1)


_facts = None


def facts_data():
    global _facts
    if _facts is None:
        import json
        _facts = json.load(open(os.path.join(ROOT, "tools", "data", "v4_facts.json"), encoding="utf-8"))
    return _facts


def facts(rel, src):
    """The owner's facts (tools/data/v4_facts.json): the episode count, the planned trips' length, group
    and price, an episode's missing summary. Only what the owner gave; the rest stays [to supply]."""
    F = facts_data()
    import v4_counts      # the owner's 86 is the count the data gives (tools/v4_counts.py, audit 2.1)
    n = str(v4_counts.conversations())
    for a, b in F["episode_count"]["replace"]:
        src = src.replace(a, b.replace(str(F["episode_count"]["value"]), n))
    tbd = '<i class="v2-tbd">[to supply]</i>'
    for trip, t in F["trips"].items():
        # the departures table: Length, Group, Price cells of this trip's row
        def row(m):
            r = m.group(0)
            r = r.replace('<span data-l="Length">%s</span>' % tbd, '<span data-l="Length">%s</span>' % t["length"])
            r = r.replace('<span data-l="Group">%s</span>' % tbd, '<span data-l="Group">%s</span>' % t["group"])
            r = r.replace('<span data-l="Price" class="">%s</span>' % tbd,
                          '<span data-l="Price" class="v2-price">%s</span>' % html.escape(t["price"]))
            return r
        src = re.sub(r'<a class="v2-dep" href="[^"]*trip=%s"[^>]*>.*?</a>' % trip, row, src, flags=re.S)
    # the feature blocks: "Details" or "Length, group, price" beside the planned month; each belongs to
    # the trip named last before it
    lines = {k: "%s, %s, %s" % (t["length"], t["group"].lower(), html.escape(t["price"])) for k, t in F["trips"].items()}
    def block(m):
        before = src[max(0, m.start() - 2500):m.start()].lower()
        pos = {k: max([before.rfind("trip=" + k)] + [before.rfind(n) for n in F["trips"][k].get("names", [k])])
               for k in lines}
        k = max(pos, key=pos.get)
        return m.group(1) + lines[k] if pos[k] >= 0 else m.group(0)
    src = re.sub(r'(<dt>(?:Details|Length, group, price)</dt><dd>)' + re.escape(tbd), block, src)
    slug = rel[len("episodes/"):-len(".html")] if rel.startswith("episodes/") else None
    ep = F["episodes"].get(slug) if slug else None
    if ep and ep.get("summary"):
        text = html.escape(ep["summary"], quote=False)
        if '<p class="cd-summary"></p>' in src:
            src = src.replace('<p class="cd-summary"></p>', '<p class="cd-summary">%s</p>' % text, 1)
        elif 'class="cd-summary"' not in src:
            src = src.replace('<main class="cd-center">', '<main class="cd-center">\n      <p class="cd-summary">%s</p>' % text, 1)
    return src


def dark_side(src):
    """The Dark Side (the owner, 26 Sep 2026): the rescue drawing and its caption come out; the Brazil section
    gets Tilen Ceglar and Stan Radzikowski's timeline instead (tools/v4_darkside.py)."""
    import v4_darkside
    src = re.sub(r'<figure class="band-draw">(?:(?!</figure>).)*?(?:kb-the-dark-side-downwash)(?:(?!</figure>).)*</figure>',
                 "", src, flags=re.S)
    if 'data-kb="kb-the-dark-side-brazil"' in src:
        return src
    fig = '<figure class="band-draw">%s%s</figure>' % (kb_figure("kb-the-dark-side-brazil", "", "1200", "340", False),
                                                        v4_darkside.BRAZIL_CAPS)
    i = src.find("What pilots say went wrong in Brazil")
    j = src.find("</section>", i) if i >= 0 else -1
    return src[:j] + fig + src[j:] if j >= 0 else src


def main(args):
    rels = args or sorted(os.path.relpath(os.path.join(d, f), V4).replace(os.sep, "/")
                          for d, _, fs in os.walk(V4) for f in fs if f.endswith(".html"))
    n = {"titles": 0, "kb folds": 0, "globes": 0, "topics": 0, "nav": 0, "kb figures": 0}
    for rel in rels:
        fp = os.path.join(V4, rel)
        src = open(fp, encoding="utf-8").read()
        out = facts(rel, icon(rel, next_step(rel, nav(rel, src))))
        if rel.startswith("episodes/"):
            out = titles(out)
            n["titles"] += out != src
            g = episode_globe(rel, out)
            n["globes"] += g != out
            out = episode_tags(episode_video(episode_extras(rel, g)))
        if rel == "404.html":
            out = not_found(out)
        if rel == "knowledge-base.html":
            out = kb_index_art(out)
        if rel.startswith("destinations/"):
            out = trip_dials(trip_paths(out))
        if rel.startswith("tags/"):
            t = topic_empty_desc(topic_stats_trim(topic_feat_art(topic_feat_marks(topic_page(rel, out)))))
            n["topics"] += t != out
            out = t
        if rel.startswith("knowledge-base/"):
            before = out
            out = kb_fold(out)
            if rel == "knowledge-base/the-dark-side.html":
                out = dark_side(out)
            import v4_lens
            out = v4_lens.legends(rel, out)
            fg = kb_figures(out, "../" * rel.count("/"))
            n["kb figures"] += fg.count("<!--/kb-->") if fg != out else 0
            out = fg
            n["kb folds"] += out.count('class="v4-fold k-more"') if out != before else 0
        n["nav"] += 'class="nav-links v4-nav"' in out and 'class="nav-links v4-nav"' not in src
        if out != src:
            open(fp, "w", encoding="utf-8").write(out)
    print("v4 pass: " + ", ".join("%s %d" % kv for kv in n.items()))


if __name__ == "__main__":
    main(sys.argv[1:])
