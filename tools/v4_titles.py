#!/usr/bin/env python3
"""
Clean titles everywhere (audit 22 Dec 2026, 2.6): one display title for an episode, read from episode-meta.json by
its slug, wherever the site lists episodes. display(title, guest, shown):

  - " :" becomes ":" ("Navigating Australia : Godfrey Wenness"), and a comma has its space ("Trimming,Performance");
  - a format label at the start goes, as the episode page's own heading drops it ("Snippet: A Reserve Parachute
    Trick ...", tools/v2_episode.py): one episode, one title;
  - emoji and a closing run of hashtags go ("Just another day in Paradise ✨😍 #oslo #paragliding #norway"); a
    hashtag that names something inside the title stays ("What is #CIVLRESIGN", "AMA #1");
  - a " | ..." YouTube suffix goes ("How to Fly With Your Dog | Explained by Shams"); a film with no guest keeps
    what follows it, which names the event, after a colon (or a middle dot when either part has a colon already);
  - when the guest's name is shown beside the title, on a line of its own (shown=True), a part of the title that only
    names the guest goes: ": Guest" at the end ("Navigating Australia : Godfrey Wenness"), "Guest: " at the start,
    ": with Guest", and ", by Guest", "with Guest" or "- Ft. Guest" at the end (as tools/v4_ux.py describe() does);
  - one capitalisation rule, title case: every word capitalised but a, an, the, and, but, or, nor, for, so, yet,
    as, at, by, in, of, off, on, per, to, up, via and vs, which are lower case unless they open the title or
    follow a colon; a word with a capital inside it (ENC, X-Alps, iPhone), a number, a web address, a word in
    brackets and a name particle (de, van, von) are left as written.

short(title, guest, shown, limit): the display title, or when it is longer than limit, its longest opening that
ends at a natural break (a colon, a pipe, a question mark, a dash): the strips never stop mid-phrase.

Where it applies (fill(), by each page's own markup; idempotent; tools/v4_build.py runs it after the passes):
  - the knowledge base pages' tiles (.ep-tile): the title, its data-title and the still's alt, and every tile
    prints its guest on a line of its own (.ep-tile-guest); the pop-ups' data (kbEpisodes "title");
  - the knowledge base hub's strips (.clb-face-t), short;
  - the library (library-live.html, published as library.html; and library-e1.html, its source): every entry's
    "t" and the rows (tools/v4_library_refresh.py writes the same);
  - the topic pages: the featured three and the rows, each with its guest under the title;
  - the episode pages' More From cards; the Atlas's lists (its guests are the headings);
  - the sitemap: its sky's episodes and its index without script, the guest kept in the title (audit 2.6, repair);
  - the podcast page's listener notes, the episode each was left on.

  - the home page's episode search: each episode's clean title, guest, length and series, as JSON beside the
    results' box (home_rows; episode-search.js draws its results from it, audit 3.8).

Not here, on purpose: an episode page's <title>, og:title, h1 and structured data, and the home page's search data
itself (episode-search-data.js, a live file): the switch holds the first to the live pages' own (tools/v2_check.py
parity), and they change with them.

    python3 tools/v4_titles.py "Navigating Australia : Godfrey Wenness" "Godfrey Wenness"
    python3 tools/v4_titles.py fill          write the titles into the pages
    python3 tools/v4_titles.py --check       TITLES: N to clean; exit 1 if a page shows a raw title
"""
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V4 = os.path.join(ROOT, "prototypes", "v4")
sys.path.insert(0, os.path.join(ROOT, "tools"))
from v4_guests import ALIAS, names  # noqa: E402

MINOR = {"a", "an", "the", "and", "but", "or", "nor", "for", "so", "yet", "as", "at", "by", "in", "of", "off", "on",
         "per", "to", "up", "via", "vs", "vs."}
PARTICLE = {"de", "del", "della", "di", "da", "du", "la", "le", "van", "von", "der", "den", "ter", "y"}
LIMIT = 50


def _word(w, start, last):
    """One word under the rule; start: it opens the title or follows a colon."""
    m = re.match(r"^([\"'(\[\u2018\u201c]*)(.*?)([\"'.,:;!?)\]\u2019\u201d]*)$", w)
    lead, core, trail = m.groups() if m else ("", w, "")
    if not core or not re.search(r"[A-Za-z\u00c0-\u024f]", core):
        return w
    if "(" in lead or "[" in lead:                       # (speedflyingschool.com), (whitepaper): as written
        return w
    if re.search(r"\d|\.\w|@|/", core) or re.search(r".[A-Z]", core.replace("-", "")) and not core.isupper() or core.isupper() and len(core) > 1:
        return w                                         # 8000ers, hochzwei.media, X-Alps, McLeod, ENC
    low = core.lower()
    if low in PARTICLE and core == low:
        return w
    if low in MINOR and not start and not last:
        return lead + low + trail
    parts = core.split("-")
    out = [parts[0][:1].upper() + parts[0][1:]]
    for p in parts[1:]:
        out.append(p if p.lower() in MINOR else p[:1].upper() + p[1:])
    return lead + "-".join(out) + trail


def caps(t):
    toks = t.split(" ")
    idx = [i for i, w in enumerate(toks) if re.search(r"[A-Za-z\u00c0-\u024f0-9]", w)]
    out, start = [], True
    for i, w in enumerate(toks):
        # the last word of the title, or of a phrase that a colon closes ("to Do So: Sebastian Ospina ..."), is capitalised
        out.append(_word(w, start, bool(idx) and i == idx[-1] or w.endswith(":")) if w else w)
        if w:
            start = w.endswith((":", "?", "!")) or w in ("|", "\u00b7")
    return " ".join(out)


def guest_names(guest):
    """Every way a guest line names its guests: the line itself, under the site's one name for each guest and under
    their other spellings ("Beni Kalin & Heli Schrempf" in a title whose guest line now reads "Beni Kälin & Helmut
    Schrempf", audit 2.7), each guest, each guest's other spelling."""
    out = []
    g = (guest or "").strip()
    if g:
        parts = names(g)
        rev = {}
        for a, b in ALIAS.items():
            rev.setdefault(b, []).append(a)
        out += [g, " & ".join(parts), " & ".join(rev.get(p, [p])[0] for p in parts)]
        for n in parts:
            out.append(n)
            out += rev.get(n, [])
    return sorted(set(out), key=len, reverse=True)


LABEL = re.compile(r"^(?:snippet|trailer|teaser|bonus|short)\s*[:|]\s*", re.I)    # as tools/v2_episode.py
EMOJI = re.compile("[\u2600-\u27bf\ufe0f\u200d\U0001f000-\U0001faff]")


def display(title, guest="", shown=True):
    t = EMOJI.sub(" ", html.unescape(title or ""))
    t = re.sub(r"(?:\s+#[a-z][\w-]*)+\s*$", "", t)            # a closing run of lower-case hashtags
    t = re.sub(r"\s+", " ", t).strip()
    t = LABEL.sub("", t)
    t = re.sub(r",(?=[A-Za-z])", ", ", t)
    t = re.sub(r"\s+:\s*", ": ", t)
    if " | " in t:
        head, tail = t.split(" | ", 1)
        if (guest or "").strip():
            t = head.strip()
        else:
            t = head.strip() + (" \u00b7 " if ":" in head or ":" in tail else ": ") + tail.strip()
    if shown:
        gn = guest_names(guest)

        def only_guest(part):
            part = part.strip()
            return any(part == n or re.fullmatch(r"(?i)(?:with|by|ft\.?|feat\.?)\s+" + re.escape(n), part) for n in gn)
        keep = [x for x in t.split(": ") if not only_guest(x)]
        if keep:
            t = ": ".join(keep)
        for n in gn:      # "..., by Urs Haari", "... With Yvonne Dathe", "... - Ft. Dr Matt Wilkes" at the end
            u = re.sub(r"(?i)\s*,?\s*(?:-\s*)?(?:a talk with|explained by|ft\.?|feat\.?|with|by)\s+" + re.escape(n) + r"$", "", t)
            if u != t and len(u) >= 8:
                t = u
                break
    return caps(t)


def short(title, guest="", shown=True, limit=LIMIT):
    """The display title, or its longest opening that ends at a natural break and keeps within limit, so long as
    that opening says more than the guest's name or one word; else the whole title, which the strip's CSS clamps
    to two lines (an ellipsis, never a cut that looks complete)."""
    t = display(title, guest, shown)
    if len(t) <= limit:
        return t
    gn = set(guest_names(guest))
    best = ""
    for m in re.finditer(r": | \u00b7 |\? | \u2013 | - ", t):
        head = t[:m.start() + (1 if m.group(0).startswith("?") else 0)]
        if 12 <= len(head) <= limit and len(head) > len(best) and head not in gn and len(head.split()) >= 2:
            best = head
    return best or t


def fit(title, guest="", shown=True, limit=72):
    """The display title in at most limit characters, cut where a reader expects a cut: at a natural break (short()),
    else after its last whole word, with an ellipsis; never inside a word (the home search's rows on a phone)."""
    t = short(title, guest, shown, limit)
    if len(t) <= limit:
        return t
    return t[:limit - 1].rsplit(" ", 1)[0].rstrip(" ,:;&\u00b7-\u2013") + "\u2026"


def library_title(title, guest=""):
    """The library's row title (its preview's short titles, made by one rule): the display title without the guest
    (the row prints the guest under it, so a part that only names the guest goes, at the start too), cut after its
    first phrase, the part before the first colon, when that phrase has three words or more; the rows clamp at two
    lines, so nothing is cut mid-phrase."""
    g = (guest or "").strip()
    d = display(title, g, shown=bool(g))
    gn = set(guest_names(g))
    parts = [p for p in d.split(": ") if p.strip() not in gn] or [d]
    out = parts[0]
    for p in parts[1:]:
        if len(out.split()) >= 3:
            break
        out += ": " + p
    return caps(out)


# ------------------------------------------------------------------------------------------------ the pages
def meta():
    with open(os.path.join(ROOT, "episode-meta.json"), encoding="utf-8") as fh:
        return {e["slug"]: e for e in json.load(fh)}


def esc(s):
    return html.escape(s, quote=False)


def attr(s):
    return html.escape(s, quote=True)


def kb_page(src, M):
    """A knowledge base page: its tiles and its pop-ups' data."""
    def tile(m):
        a, body = m.group(1), m.group(2)
        s = re.search(r'href="\.\./episodes/([a-z0-9-]+)\.html"', a)
        e = M.get(s.group(1)) if s else None
        if not e:
            return m.group(0)
        g = (e.get("guest") or "").strip()
        t = display(e["title"], g, shown=bool(g))
        a = re.sub(r'data-title="[^"]*"', 'data-title="%s"' % attr(t), a)
        a = re.sub(r'data-guest="[^"]*"', 'data-guest="%s"' % attr(g), a) if 'data-guest="' in a else a
        body = re.sub(r'alt="Episode still: [^"]*"', 'alt="Episode still: %s"' % attr(t), body)
        inner = '<span class="ep-tile-title">%s</span>%s' % (esc(t), ('<span class="ep-tile-guest">%s</span>' % esc(g)) if g else "")
        body = re.sub(r'<span class="ep-tile-body">.*?</span>(\s*<span class="ep-foot")',
                      lambda _m: '<span class="ep-tile-body">%s</span>%s' % (inner, _m.group(1)), body, count=1, flags=re.S)
        return a + body + "</a>"
    src = re.sub(r'(<a class="ep-tile[^"]*"[^>]*>)(.*?)</a>', tile, src, flags=re.S)
    m = re.search(r'(<script type="application/json" id="kbEpisodes">)(.*?)(</script>)', src, re.S)
    if m:
        def one(x):
            slug = x.group(2)
            e = M.get(slug)
            if not e:
                return x.group(0)
            t = display(e["title"], e.get("guest") or "", shown=bool((e.get("guest") or "").strip()))
            return x.group(1) + json.dumps(t, ensure_ascii=False) + x.group(3)
        body = re.sub(r'("slug": "([a-z0-9-]+)", "page": "[^"]*", "title": )"(?:[^"\\]|\\.)*"(,)',
                      lambda x: one(x), m.group(2))
        src = src[:m.start(2)] + body + src[m.end(2):]
    return src


def kb_hub(src, M):
    """The hub's strips: the short title, which never stops mid-phrase (the strip shows no guest line)."""
    def face(m):
        e = M.get(m.group(2))
        if not e:
            return m.group(0)
        return m.group(1) + esc(short(e["title"], e.get("guest") or "", shown=False)) + m.group(3)
    return re.sub(r'(<a class="clb-face" href="episodes/([a-z0-9-]+)\.html">.*?<span class="clb-face-t">)[^<]*(</span>)',
                  face, src, flags=re.S)


def library(src, M):
    """The library: every entry's title in its data and its row, library_title() of the episode's own title."""
    m = re.search(r'(<script type="application/json" id="v4l-data">)(.*?)(</script>)', src, re.S)
    if not m:
        return src
    T = {}
    for e in json.loads(m.group(2))["eps"]:
        x = M.get(e["s"])
        if x:
            T[e["s"]] = library_title(x["title"], e.get("g") or "")

    def entry(x):
        t = T.get(x.group(2))
        return x.group(1) + json.dumps(t, ensure_ascii=False) + x.group(3) if t else x.group(0)
    body = re.sub(r'(\{"s":\s*"([a-z0-9-]+)",\s*"t":\s*)"(?:[^"\\]|\\.)*"(,)', entry, m.group(2))
    src = src[:m.start(2)] + body + src[m.end(2):]

    def row(x):                                       # escaped as tools/v4_library_refresh.py row() escapes it
        t = T.get(x.group(2))
        return x.group(1) + html.escape(t, quote=True) + x.group(3) if t else x.group(0)
    src = re.sub(r'(<a class="v4l-row[^"]*" href="episodes/([a-z0-9-]+)\.html"(?:(?!</a>).)*?<span class="v4l-tt"><b>)[^<]*(</b>)',
                 row, src, flags=re.S)
    # a shelf's newest ("Newest · Ep 86 · <title><small>guest · date"): the same title, by its episode number
    by_n = {}
    for e in json.loads(m.group(2))["eps"]:
        if e.get("n") and e["s"] in T:
            by_n[e["n"]] = T[e["s"]]

    def new(x):
        t = by_n.get(x.group(2))
        return x.group(1) + x.group(2) + x.group(3) + html.escape(t, quote=True) + x.group(5) if t else x.group(0)
    return re.sub(r'(<em class="v4l-si-new" aria-hidden="true">Newest (?:·|&middot;) Ep )([^ <]+)( (?:·|&middot;) )([^<]*)(<small>)',
                  new, src)


def topic_page(src, M):
    """A topic page: the featured three and the rows, the title clean and the guest on a line under it."""
    def feat(x):
        e = M.get(x.group(2))
        if not e:
            return x.group(0)
        g = (e.get("guest") or "").strip()
        out = x.group(1) + esc(display(e["title"], g, shown=bool(g))) + "</span>"
        return out + ('<span class="v4-feat-g">%s</span>' % esc(g) if g else "")
    src = re.sub(r'(<a class="v4-feat" href="\.\./episodes/([a-z0-9-]+)\.html">(?:(?!</a>).)*?<span class="v4-feat-t">)[^<]*</span>'
                 r'(?:<span class="v4-feat-g">[^<]*</span>)?', feat, src, flags=re.S)

    def row(x):
        e = M.get(x.group(2))
        if not e:
            return x.group(0)
        g = (e.get("guest") or "").strip()
        out = x.group(1) + "<h2>%s</h2>" % esc(display(e["title"], g, shown=bool(g)))
        return out + ('\n        <span class="tg-ep-guest">%s</span>' % esc(g) if g else "")
    return re.sub(r'(<a class="tg-ep-link" href="\.\./episodes/([a-z0-9-]+)\.html">(?:(?!</a>).)*?)<h2>[^<]*</h2>'
                  r'(?:\n        <span class="tg-ep-guest">[^<]*</span>)?', row, src, flags=re.S)


def atlas(src, M):
    """The Atlas's list: each place's guests are its heading, so a title does not say the name again."""
    def li(x):
        e = M.get(x.group(2))
        if not e:
            return x.group(0)
        g = (e.get("guest") or "").strip()
        return x.group(1) + esc(display(e["title"], g, shown=bool(g))) + x.group(3)
    return re.sub(r'(<li><a href="\.\./\.\./episodes/([a-z0-9-]+)\.html">)[^<]*(</a></li>)', li, src)


def sitemap(src, M):
    """The sitemap: every episode in its sky (the SITEMAP_SKY tree the stars are named from) and in its index without
    script, under its display title; the sky names an episode by its title alone, so the guest stays in it ("How to
    Fly With Your Dog: Explained by Shams"). They were the raw titles: 32 " : ", 15 " | ", emoji and hashtags."""
    m = re.search(r"(window\.SITEMAP_SKY = )(\{.*?\})(;?\s*</script>)", src, re.S)
    if m:
        sky = json.loads(m.group(2))

        def walk(o):
            if isinstance(o, dict):
                if o.get("kind") == "episode":
                    mm = re.match(r"episodes/([a-z0-9-]+)\.html$", o.get("url") or "")
                    e = M.get(mm.group(1)) if mm else None
                    o["label"] = display(e["title"] if e else o["label"], "", shown=False)
                for c in o.get("children", []):
                    walk(c)
        walk(sky["tree"])
        src = src[:m.start(2)] + json.dumps(sky, ensure_ascii=False) + src[m.end(2):]

    def li(x):
        e = M.get(x.group(2))
        return x.group(1) + esc(display(e["title"] if e else html.unescape(x.group(3)), "", shown=False)) + x.group(4)
    return re.sub(r'(<li><a href="episodes/([a-z0-9-]+)\.html">)([^<]*)(</a></li>)', li, src)


def podcast(src, M):
    """The podcast page's listener notes name the episode each was left on: its display title, the one its tile, row
    and topic card carry ("Watch this Before you Buy a Paragliding Harness | A Talk with Zsolt Ero" three times, and
    "Beni Kalin & Heli Schrempf" beside a wall that names Beni Kälin and Helmut Schrempf; audit 2.6, repair). The
    page's saved feed rows are tools/v4_ux.py's (feed_rows)."""
    def ep(x):
        e = M.get(x.group(2))
        if not e:
            return x.group(0)
        g = (e.get("guest") or "").strip()
        return x.group(1) + esc(display(e["title"], g, shown=bool(g))) + x.group(3)
    return re.sub(r'(<a class="v2-testi-ep" href="episodes/([a-z0-9-]+)\.html">)[^<]*(</a>)', ep, src)


HOME_MARK = ("<!--v4-ep-rows-->", "<!--/v4-ep-rows-->")


def home_rows(src, M):
    """The home page's episode search (episode-search.js, audit 3.8): each episode's clean title, its guest (as the
    site names them, tools/v4_guests.py), its length and its series, and for a long title the shorter one a phone
    shows (fit()), as JSON between marks after the results' box, so a result is a row with the still, the title, the
    guest and the length, and a guest or a series finds it."""
    anchor = '<div class="ep-search-results" id="epSearchResults"></div>'
    if anchor not in src:
        return src
    rows = {}
    for slug, e in M.items():
        g = shown = (e.get("guest") or "").strip()
        for a, b in ALIAS.items():
            shown = re.sub(r"(?<![\w])%s(?![\w])" % re.escape(a), b, shown)
        rows[slug] = [display(e["title"], g, shown=bool(g)), shown, (e.get("duration_label") or "").strip(),
                      (e.get("series") or "").strip()]
        ph = fit(e["title"], g, shown=bool(g))          # a phone's row: cut at a break, never mid-word (audit 3.8, repair)
        if ph != rows[slug][0]:
            rows[slug].append(ph)
    data = json.dumps(rows, ensure_ascii=False, separators=(",", ":"), sort_keys=True).replace("</", "<\\/")
    block = HOME_MARK[0] + '<script type="application/json" id="epRows">' + data + "</script>" + HOME_MARK[1]
    if HOME_MARK[0] in src:
        return re.sub(re.escape(HOME_MARK[0]) + r".*?" + re.escape(HOME_MARK[1]), lambda _: block, src, count=1, flags=re.S)
    return src.replace(anchor, anchor + block, 1)


def pages():
    out = [("index.html", home_rows)]
    kb = os.path.join(V4, "knowledge-base")
    out += [("knowledge-base/" + f, kb_page) for f in sorted(os.listdir(kb)) if f.endswith(".html")]
    out.append(("knowledge-base.html", kb_hub))
    out += [(p, library) for p in ("library-live.html", "library-e1.html")]
    tg = os.path.join(V4, "tags")
    out += [("tags/" + f, topic_page) for f in sorted(os.listdir(tg)) if f.endswith(".html")]
    out.append(("knowledge-base/encyclopedia/atlas.html", atlas))
    out.append(("sitemap.html", sitemap))
    out.append(("podcast.html", podcast))
    return out


def fill(write=True):
    M = meta()
    changed = []
    for rel, fn in pages():
        p = os.path.join(V4, rel)
        if not os.path.exists(p):
            continue
        s = open(p, encoding="utf-8").read()
        new = fn(s, M)
        if new != s:
            changed.append(rel)
            if write:
                open(p, "w", encoding="utf-8").write(new)
    return changed


def main(args):
    if args and args[0] == "fill":
        ch = fill(True)
        print("v4 titles: %d pages written%s" % (len(ch), (": " + ", ".join(ch[:8]) + (" ..." if len(ch) > 8 else "")) if ch else ""))
        return 0
    if args and args[0] == "--check":
        ch = fill(False)
        for rel in ch:
            print("  " + rel)
        print("TITLES: %d to clean" % len(ch))
        return 1 if ch else 0
    if args:
        print(display(args[0], args[1] if len(args) > 1 else "", True))
        print(short(args[0], args[1] if len(args) > 1 else "", False))
        return 0
    M = meta()
    for e in M.values():
        g = e.get("guest") or ""
        d = display(e["title"], g, bool(g.strip()))
        if d != e["title"]:
            print("%-70s -> %s" % (e["title"][:70], d))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
