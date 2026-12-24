#!/usr/bin/env python3
"""The library page kept up to date with the episodes (owner, 17 Dec 2026, chat 34: "how come we have only 55 guests
mentioned when there are clearly wayy more"; and the episodes that show a "46 Resources" card on the library when
they have a picture of their own).

prototypes/v4/library-e1.html came from the immersion chat's preview (28 Oct 2026, tools/v4_library_e1.py) with its
episodes written in; nothing added them since, so the six episodes of chat 33 (81 to 86) were missing, eight
episodes had no still, and the guests stopped at 55 (a guest of a two-guest episode was left out). This rewrites,
from episode-meta.json, every part of the page that is counted from the episodes:

  - the data (v4l-data): an entry for each episode not on the page yet (the films keep their own band), every
    entry's still and face position from tools/data/library-stills.json, and the ridge (x by date, t0 to the
    newest; h the length against the longest; the years) worked out again;
  - the hero's totals and the ridge's column count; the five shelves (count, hours, mini ridge, newest);
  - the guests: everyone with an episode on the page, each of a two-guest episode on their own, with the count of
    their episodes; the host last, as before;
  - the topics (the 14 most used tags) and the rows (newest first, the undated last).

Run without changes to the episodes it writes the page as it is (the check: python3 tools/v4_library_refresh.py
--check prints any part that would change). Runs in tools/v4_build.py before tools/v4_library_live.py. The stills
for new episodes are made with tools/library_stills.py --missing (from the YouTube thumbnail, or the episode's
own artwork when it has no video).

    python3 tools/v4_library_refresh.py [--check]
"""
import datetime as D
import html
import json
import os
import re
import sys
from collections import Counter

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V4 = os.path.join(ROOT, "prototypes", "v4")
PAGE = os.environ.get("LIB_PAGE") or os.path.join(V4, "library-e1.html")
META = os.path.join(ROOT, "episode-meta.json")
REC = os.path.join(ROOT, "tools", "data", "library-stills.json")
STILLS = os.path.join(V4, "img", "library", "stills")
HOST = "Aninder Singh"
# one person under two names (owner, 17 Dec 2026: Heli Schrempf and Helmut Schrempf are the same person): the
# library lists them once, under the name on the right; written into the data ("ga") so a press finds both. The
# map is shared with the podcast's wall of names (tools/v4_guests.py; audit 22 Dec 2026, 2.7)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v4_guests import ALIAS, names as guest_names  # noqa: E402
from v4_titles import library_title  # noqa: E402  (one clean title per episode, audit 2.6)
E = lambda t: html.escape(t, quote=True)  # noqa: E731
STOP = set("a an and the of to in on for with by at from is are was be it its this that as or but not you your we our i "
           "my me he she they them their his her what how why when who which do does did can will just so if about into "
           "out up over more most all also than then there here have has had been".split())


def date(lab):
    return D.datetime.strptime(lab, "%d %B %Y").date()


def hm(mins):
    return "%dh %02dm" % divmod(mins, 60)


def mins(lab):
    """'1h 12m', '73 min', '01:12:30' -> minutes"""
    lab = (lab or "").strip()
    m = re.match(r"(?:(\d+)\s*h)?\s*(?:(\d+)\s*m)", lab)
    if m and (m.group(1) or m.group(2)):
        return int(m.group(1) or 0) * 60 + int(m.group(2) or 0)
    m = re.match(r"(\d+):(\d+):(\d+)$", lab)
    if m:
        return int(m.group(1)) * 60 + int(m.group(2)) + (1 if int(m.group(3)) >= 30 else 0)
    m = re.match(r"(\d+):(\d+)$", lab)
    if m:
        return int(m.group(1)) + (1 if int(m.group(2)) >= 30 else 0)
    return 0


def short(title):
    """the row's title: the part before the first colon, as the preview's titles were (When ...: ... -> When ...);
    a new entry now takes tools/v4_titles.py library_title(), which keeps this rule and makes it clean (audit 2.6)"""
    t = re.split(r"\s*[:|]\s+", title, maxsplit=1)[0].strip()
    return t if len(t) >= 4 else title


def still(slug):
    return os.path.exists(os.path.join(STILLS, "s", slug + ".webp"))


def face(slug, rec):
    """fx: where the face sits across the wide (4:3) still; fy: [top, eyes, chin] down the portrait one"""
    r = rec.get(slug, {})
    fx = None
    if r.get("used"):
        x0, y0, s = r["used"]
        W, H = r.get("size", [1280, 720])
        wh = int(min(H, s * 1.15)); ww = int(wh * 4 / 3); cx = x0 + s / 2
        wx0 = int(min(max(cx - ww / 2, 0), W - ww))
        fx = round((cx - wx0) / ww, 3)
    return fx, r.get("pface")


def words(e):
    bag = " ".join([c.get("title", "") for c in e.get("chapters") or []] + [e.get("summary") or ""]).lower()
    out = []
    for w in re.findall(r"[a-z0-9]+", bag):
        if w not in STOP and w not in out:
            out.append(w)
    return " ".join(out)


def entry(e, sx, rec):
    g = (e.get("guest") or "").strip()
    n = (e.get("epno") or "").replace("Episode ", "").strip()
    fx, fy = face(e["slug"], rec)
    q = e.get("quote") or ""
    if isinstance(q, dict):
        q = q.get("text", "")
    x = dict(s=e["slug"], t=library_title(e["title"], g), g=g, sh=sx.get(e.get("series"), 4), d=e.get("published_label") or "",
             x=-1, h=0, m=mins(e.get("duration_label")), q=q, k=list(e.get("tags") or []),
             i=e["slug"] if still(e["slug"]) else "", n=n, a="", c="", cl=0,
             p=(g.split()[0] if g and "&" not in g else "them"), f=words(e))
    if fx is not None:
        x["fx"] = fx
    if fy:
        x["fy"] = fy
    x["as"] = 0
    return x


def main():
    check = "--check" in sys.argv
    s = open(PAGE, encoding="utf-8").read()
    orig = s
    meta = json.load(open(META))
    rec = json.load(open(REC)) if os.path.exists(REC) else {}
    m = re.search(r'(<script type="application/json" id="v4l-data">)(.*?)(</script>)', s, re.S)
    d = json.loads(m.group(2))
    sx = d["sx"]
    films = set(re.findall(r'<a class="v4l-film[^"]*" href="episodes/([^".]+)\.html"', s))
    have = {e["s"] for e in d["eps"]}
    for e in ([] if "--noadd" in sys.argv else meta):          # the episodes the page does not have yet
        if e["slug"] not in have and e["slug"] not in films:
            d["eps"].append(entry(e, sx, rec))
    eps = d["eps"]
    for e in eps:                                    # one name per guest on every line the library prints (audit 2.7,
        if e["g"]:                                   # repair): "Beni Kalin & Heli Schrempf" under tiles that say
            e["g"] = " & ".join(guest_names(e["g"]))  # Beni Kälin and Helmut Schrempf (tools/v4_guests.py ALIAS)
    for e in eps:                                    # a still made since: the entry takes it, and its face
        if not e["i"] and still(e["s"]):
            e["i"] = e["s"]
            fx, fy = face(e["s"], rec)
            if fx is not None:
                e["fx"] = fx
            if fy:
                e["fy"] = fy
    # the ridge: by date, t0 the first, t1 the newest; as tall as long against the longest
    dated = sorted([e for e in eps if e["d"]], key=lambda e: (date(e["d"]), int(e["n"]) if e["n"].isdigit() else 0))
    undated = [e for e in eps if not e["d"]]
    t0, t1 = date(dated[0]["d"]), date(dated[-1]["d"])
    span = (t1 - t0).days
    top = max(e["m"] for e in eps) or 1
    for e in dated:
        e["x"] = round((date(e["d"]) - t0).days / span, 4)
    for e in eps:
        e["h"] = round(e["m"] / top, 3) if e["m"] else (0.0 if e["d"] else 0)
        if not e["d"]:
            e["x"] = -1
    d["eps"] = eps = dated + undated
    d["ga"] = {a.lower(): b.lower() for a, b in ALIAS.items()}
    d["t0"], d["t1"] = t0.isoformat(), t1.isoformat()
    d["yrs"] = [[t0.year, 0.0]] + [[y, round((D.date(y, 1, 1) - t0).days / span, 4)] for y in range(t0.year + 1, t1.year + 1)]
    s = s[:m.start(2)] + json.dumps(d, ensure_ascii=False, separators=(", ", ": ")) + s[m.end(2):] if False else \
        s[:m.start(2)] + raw_dump(m.group(2), d) + s[m.end(2):]

    N, ND = len(eps), len(dated)
    tot = hm(sum(e["m"] for e in eps))
    yrs = "%d to %d" % (t0.year, t1.year)

    def sub(pat, rep, count=1):
        nonlocal s
        s2, k = re.subn(pat, rep, s, count=count)
        assert k == count or count == 0, (pat, k)
        s = s2
    sub(r'(<span class="v4l-sro" aria-hidden="true">)\d+ conversations · [^<]*(</span>)', r"\g<1>%d conversations · %s\2" % (N, tot))
    sub(r'(<p class="v4l1-sum">)[^<]*(</p>)', r"\g<1>%s &middot; %d conversations\2" % (tot, N))
    sub(r'(<p class="v4l1-count"><b>)[^<]*(</b><span>of pilots talking<i>)\d+ conversations<em>[^<]*(</em>)',
        r"\g<1>%s\g<2>%d conversations<em>%s\3" % (tot, N, yrs))
    sub(r'(<p class="v4l1-ridge-k">)\d+( columns)', r"\g<1>%d\2" % ND)
    sub(r'(aria-label="The ridge: )\d+( conversations by date)', r"\g<1>%d\2" % ND)
    for k in range(5):
        on = [e for e in eps if e["sh"] == k]
        sub(r'(<button class="v4l1-ki" type="button" data-sh="%d">[^<]*<small>)\d+(</small>)' % k, r"\g<1>%d\2" % len(on))
        sub(r'<button class="v4l-si" type="button" data-sh="%d".*?</button>' % k, lambda _m, k=k, on=on: shelf(k, on, d, s), 1)
    if ".v4l-g-ini{" not in s:
        sub(r"(<style>\n\.v4l\{--lb:)", lambda _m: _m.group(1), 1)
        i = s.index("</style>", s.index("<style>\n.v4l{--lb:"))
        s = s[:i] + INI_CSS + "\n" + s[i:]
    sub(r'<div class="v4l-guests">.*?</div><script>', lambda _m: '<div class="v4l-guests">%s</div><script>' % guests(eps, orig, rec), 1)
    ng = len(guest_list(eps))
    sub(r'data-all="All \d+ guests" data-few="Fewer guests">All \d+ guests', 'data-all="All %d guests" data-few="Fewer guests">All %d guests' % (ng, ng))
    sub(r'<div class="v4l-topics">.*?</div>', lambda _m: '<div class="v4l-topics">%s</div>' % topics(eps), 1)
    # (the link as tools/v4_pass.py next_arrow writes it, the arrow on its word, audit 22 Dec 2026, 9.7; or as before)
    sub(r'(<a class="v4-next-a" href="tags.html">(?:<span class="v4-nw">Topics&nbsp;<i aria-hidden="true">&rarr;</i></span>|'
        r'Topics <i aria-hidden="true">&rarr;</i>)</a>)(?:<div class="v4l-next-t">.*?</div>)?',
        lambda _m: _m.group(1) + next_topics(eps), 1)
    sub(r'(<span class="v4l-hn">All )\d+( Conversations</span>)', r"\g<1>%d\2" % N)
    sub(r'<div class="v4l-list">.*?</div><button class="v4l-more" type="button">Show \d+ more</button>',
        lambda _m: '<div class="v4l-list">%s</div><button class="v4l-more" type="button">Show %d more</button>'
        % ("".join(row(e, d) for e in list(reversed(dated)) + undated), min(24, max(0, N - 24))), 1)
    sub(r"(Clear the filter to see all )\d+", r"\g<1>%d" % N)

    if check:
        if s == orig:
            print("library-e1.html: up to date")
        else:
            import difflib
            for ln in difflib.unified_diff(re.split(r"(?<=>)", orig), re.split(r"(?<=>)", s), lineterm="", n=0):
                print(ln[:220])
        return
    if s != orig:
        open(PAGE, "w", encoding="utf-8").write(s)
    print("library-e1.html: %d conversations (%d dated), %d guests, %s%s" % (N, ND, ng, tot, "" if s != orig else ", unchanged"))


def raw_dump(old, d):
    """the data as the preview wrote it: json.dumps defaults (", " and ": ", unicode kept)"""
    return json.dumps(d, ensure_ascii=False, separators=(",", ":"))


SHELF_SUB = None


def shelf(k, on, d, page):
    old = re.search(r'<button class="v4l-si" type="button" data-sh="%d".*?</button>' % k, page, re.S).group(0)
    sub = re.search(r'<i(?: class="v4-dots")?>((?:(?!</i>).)*)</i><em class="v4l-si-new"', old).group(1)
    # the shelf's series as pieces with a dot between them that never ends or starts a line, a series never parted
    # (.v4-dots; audit 22 Dec 2026, 7.7: "· Resources, Tools and Tips" began a line, "Brand / Stories" parted)
    parts = re.findall(r"<span>([^<]*)</span>", sub) or [p.strip() for p in sub.split(" · ")]
    sub = '<i class="v4-dots">%s</i>' % " ".join("<span>%s</span>" % p for p in parts)
    name = d["shelves"][k]
    num = [e for e in on if e["n"].isdigit() and e["i"]]
    new = max(num, key=lambda e: int(e["n"])) if num else None
    rects = "".join('<rect x="%.1f" y="%d" width="1" height="%d"/>' % (2 + e["x"] * 146, 25 - max(2, round(e["h"] * 24)), max(2, round(e["h"] * 24)))
                    for e in on if e["x"] >= 0)
    tot = sum(e["m"] for e in on)
    out = '<button class="v4l-si" type="button" data-sh="%d"%s><em class="v4l-si-no">%02d</em>' % (
        k, ' data-bd="img/library/stills/w/%s.webp"' % new["i"] if new else "", k + 1)
    out += ('<span class="v4l-si-st"><img src="img/library/stills/t/%s.webp" alt="" width="416" height="234" loading="lazy" decoding="async"></span>' % new["i"]) if new else ""
    out += '<span class="v4l-si-tx"><b>%s</b><span class="v4l-si-sub">%s' % (E(name), sub)
    if new:
        out += '<em class="v4l-si-new" aria-hidden="true">Newest · Ep %s · %s<small>%s · %s</small></em>' % (new["n"], E(new["t"].strip()), E(new["g"]), new["d"])
    out += '</span></span><svg class="v4l-si-rg" viewBox="0 0 150 26" aria-hidden="true"><line x1="0" y1="25.5" x2="150" y2="25.5"/>%s</svg>' % rects
    out += '<span class="v4l-si-ro"><b>%d</b> conversations<i>%s</i></span><span class="v4l-si-go" aria-hidden="true">&rarr;</span></button>' % (len(on), hm(tot))
    return out


def guest_list(eps):
    """[(name, [entries with a still])], the most episodes first, then by name; the host last"""
    import unicodedata
    fold = lambda n: "".join(c for c in unicodedata.normalize("NFKD", n) if not unicodedata.combining(c)).lower()  # noqa: E731
    gs, spell = {}, {}
    for e in eps:
        if not e["g"] or not e["i"]:
            continue
        for n in guest_names(e["g"]):     # one name per guest; Finsterwalder & Charly is one, not two (2.7)
            k = fold(n)          # one person spelt two ways (Beni Kälin, Beni Kalin): one guest, the accented spelling
            if k not in spell or (n != k and spell[k] == k) or sum(1 for c in n if ord(c) > 127) > sum(1 for c in spell[k] if ord(c) > 127):
                spell[k] = n
            gs.setdefault(k, []).append(e)
    gs = {spell[k]: es for k, es in gs.items()}
    out = sorted(((n, es) for n, es in gs.items() if n != HOST), key=lambda kv: (-len(kv[1]), kv[0]))
    if HOST in gs:
        out.append((HOST, gs[HOST]))
    return out


INI_CSS = ('.v4l-g-ini{display:flex;align-items:center;justify-content:center;background:linear-gradient(160deg,#2a2b31,#18191d)}'
           '.v4l-g-ini b{font-family:var(--font-display,inherit);font-weight:600;font-size:clamp(1.1rem,2.4vw,1.6rem);letter-spacing:.04em;color:#ff7517}')


def guests(eps, page="", rec=None):
    """the tiles of Who Is Talking: a head crop of the guest (tools/library_heads.py: from a one-guest episode's portrait
    still, or set by hand on the thumbnail), or, for every guest without a photo of their own, their initials on the
    site's dark card (audit 22 Dec 2026, 7.7)"""
    import library_heads
    rec = rec or {}
    hand = library_heads.load_hand()
    # a guest already on the page keeps the episode whose picture was chosen for them there
    kept = {html.unescape(n): s for n, s in re.findall(
        r'data-g="([^"]+)"[^>]*><span class="v4l-g-im"><img src="img/library/stills/[sh]/([^."]+?)(?:--[a-z0-9-]+)?\.webp', page)}
    out = []
    for i, (n, es) in enumerate(guest_list(eps)):
        pic = library_heads.pick(n, es, rec, hand, kept.get(n))
        more = i >= 10
        cls, idx = (" v4l-g-more", ' style="--i:%d"' % (i - 10)) if more else ("", "")
        n_ = ('<small class="v4l-g-n" aria-hidden="true">&times;%d</small>' % len(es)) if len(es) > 1 else ""
        if not pic:
            ini = "".join(w[0] for w in re.findall(r"[A-Za-zÀ-ÿ]+", n)[:2]).upper()
            out.append('<button class="v4l-g%s" type="button" data-g="%s"%s><span class="v4l-g-im v4l-g-ini"><b aria-hidden="true">%s</b>%s</span>'
                       '<span class="v4l-g-nm">%s</span></button>' % (cls, E(n), idx, E(ini), n_, E(n)))
            continue
        w, h = Image.open(os.path.join(V4, pic)).size
        out.append('<button class="v4l-g%s" type="button" data-g="%s"%s%s><span class="v4l-g-im"><img src="%s" alt="" '
                   'loading="lazy" decoding="async" width="%d" height="%d">%s</span><span class="v4l-g-nm">%s</span></button>'
                   % (cls, E(n), ' data-host="1"' if n == HOST else "", idx, pic, w, h, n_, E(n)))
    return "".join(out)


def topics(eps):
    c = Counter(t for e in eps for t in e["k"] if t != "Paragliding")      # every episode is about paragliding
    return "".join('<button class="v4l-t" type="button" data-t="%s">%s <small>%d</small></button>' % (E(t), E(t), k)
                   for t, k in sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[:14])


def reels():
    """{slug: running time} for the highlight reels in the list: the times the Media page shows for the same films
    (tools/v4_media.py V, read from YouTube), as "6:53" (audit 22 Dec 2026, 7.7: the reels had no number and no length)"""
    from v4_media import V
    return {v[5]: v[3] for v in V.values() if v[5]}


REELS = None


def row(e, d):
    global REELS
    if REELS is None:
        REELS = reels()
    sh = d["shelves"][e["sh"]]
    if e["i"]:
        st = ('<img src="img/library/stills/t/{i}.webp" srcset="img/library/stills/u/{i}.webp 288w, img/library/stills/t/{i}.webp 416w" '
              'sizes="(max-width:700px) 128px, (max-width:1100px) 160px, 208px" alt="" loading="lazy" decoding="async" width="208" height="117">').format(i=e["i"])
    else:
        ser = next((k for k, v in d["sx"].items() if v == e["sh"]), "")
        st = '<span class="v4l-nost"><b>%s</b><i>%s</i></span>' % (e["n"], E(ser))
    reel = REELS.get(e["s"]) if not e["n"] else None
    no = e["n"] or ("Reel" if reel else "")
    ln = "%d min" % e["m"] if e["m"] and e["n"] else (reel or "")
    # the phone's line under the title: number and length, their dot never ending a line (.v4-dots), and the shelf on
    # a line of its own (audit 7.7; it was cut to "Lives i..." after them)
    tm = ('<span class="v4-dots">%s</span>' % " ".join("<span>%s</span>" % x for x in (no, ln) if x) if no or ln else "") + \
        '<span class="v4l-tm-sh">%s</span>' % sh
    return ('<a class="v4l-row" href="episodes/{s}.html" data-s="{s}"><span class="v4l-no">{n}</span><span class="v4l-dt">{dt}</span>'
            '<span class="v4l-st">{st}</span><span class="v4l-tt"><b>{t}</b><span>{g}</span><small class="v4l-tm">{tm}</small></span>'
            '<span class="v4l-sh">{sh}</span><span class="v4l-ln">{ln}</span><span class="v4l-go" aria-hidden="true">&rarr;</span></a>').format(
        s=e["s"], n=no, dt=e["d"] or "<i>date to supply</i>", st=st, t=E(e["t"]), g=E(e["g"] or ser_of(e, d)), tm=tm, sh=sh, ln=ln)


def next_topics(eps, k=4):
    """the closing "Topics" band's chips: the k most used topics that have a page of their own (tags/<slug>.html),
    with their count, as the finder's topic chips (audit 22 Dec 2026, 7.7)"""
    c = Counter(t for e in eps for t in e["k"] if t != "Paragliding")
    out = []
    for t, n in sorted(c.items(), key=lambda kv: (-kv[1], kv[0])):
        slug = re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", t.lower())).strip("-")
        if os.path.exists(os.path.join(V4, "tags", slug + ".html")):
            out.append('<a class="v4l-t" href="tags/%s.html">%s <small>%d</small></a>' % (slug, E(t), n))
        if len(out) == k:
            break
    return '<div class="v4l-next-t">%s</div>' % "".join(out)


def ser_of(e, d):
    return next((k for k, v in d["sx"].items() if v == e["sh"]), "")


if __name__ == "__main__":
    main()
