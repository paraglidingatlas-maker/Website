#!/usr/bin/env python3
"""
One count for each thing the site counts (audit 22 Dec 2026, 2.1). The pages said 92, 86 or 78 episodes,
"Twenty topics" over 13, a topic 28 on the topics page and 30 on its own, and the knowledge base's pop-ups
"5 of 7" on a page of 8. Every count below is read from the data on each build, never typed, and fill()
writes it into every page that states it (tools/v4_build.py runs it after the page passes).

  episodes    the numbered episodes: the entries of episode-meta.json with an episode number. 86 on
              23 Dec 2026, the figure the owner gave on 17 Nov 2026 (tools/data/v4_facts.json)
  listed      what the library lists (library-live.html, published as library.html): every entry but those in
              its film strip, so the numbered episodes, the competition films and a clip (92). The library and
              the loading screen count their own list (tools/v4_library_refresh.py, tools/v4_loader.py)
  films       films and reels: the entries with no transcript to come (13)
  guests      the library's guests, one name each (tools/v4_guests.py), the host included (73)
  series      the series (13)
  topics      the topic pages, tags on THRESHOLD entries or more (generate_tag_pages.py) (54), each with the
              entries its own page lists
  kb_topics   the knowledge base's topics, the hub's tiles (13), and kb_eps, the distinct episodes their pages
              are built from (81)
  pinned      the episodes with a pin on the Atlas globe (globe-episodes.js) (78)
  trips       the destinations, the places of the trip data (tools/v4_expeditions.py PLACES, which Enquire and
              Every Departure read too) (6)

What "conversations" counts is the owner's to decide (plan 2.1, [Owner yes]): with the competition films and the
clip, as the library counts (listed), or the numbered episodes only. CONVERSATIONS says which; until the owner
answers it is the numbered episodes, the owner's figure of 17 Nov, on every page but the library, which counts
its own list.

    python3 tools/v4_counts.py            the counts
    python3 tools/v4_counts.py fill       write them into the pages (idempotent)
    python3 tools/v4_counts.py --check    COUNTS: N disagreements; exit 1 if a page states another number
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V4 = os.path.join(ROOT, "prototypes", "v4")
sys.path.insert(0, os.path.join(ROOT, "tools"))

CONVERSATIONS = "episodes"     # or "listed": the owner's answer to plan 2.1 goes here
THRESHOLD = 3                  # generate_tag_pages.THRESHOLD: a tag gets its own page from three entries

WORDS = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
         "seventeen eighteen nineteen").split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
WORD_RX = (r"(?:(?:Twenty|Thirty|Forty|Fifty|Sixty|Seventy|Eighty|Ninety)(?:-(?:one|two|three|four|five|six|seven|eight|"
           r"nine))?|One|Two|Three|Four|Five|Six|Seven|Eight|Nine|Ten|Eleven|Twelve|Thirteen|Fourteen|Fifteen|Sixteen|"
           r"Seventeen|Eighteen|Nineteen)")


def words(n):
    """86 -> 'eighty-six' (the site writes a count that opens a sentence in words)."""
    if n < 20:
        return WORDS[n]
    if n < 100:
        return TENS[n // 10] + ("" if n % 10 == 0 else "-" + WORDS[n % 10])
    return str(n)


def read(rel):
    with open(os.path.join(V4, rel), encoding="utf-8") as fh:
        return fh.read()


def meta():
    with open(os.path.join(ROOT, "episode-meta.json"), encoding="utf-8") as fh:
        return json.load(fh)


def slug(name):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", name.lower())).strip("-")


def library_eps():
    """The entries the library lists (its v4l-data), as tools/v4_library_refresh.py writes them."""
    m = re.search(r'<script type="application/json" id="v4l-data">(.*?)</script>', read("library-live.html"), re.S)
    return json.loads(m.group(1))["eps"]


def library_slugs():
    """What the library lists once tools/v4_library_refresh.py has run (it adds every entry of episode-meta.json
    it does not have yet, but the films of its film strip), so this count does not wait for that step."""
    s = read("library-live.html")
    films = set(re.findall(r'<a class="v4l-film[^"]*" href="episodes/([^".]+)\.html"', s))
    have = [e["s"] for e in library_eps()]
    return have + [e["slug"] for e in meta() if e["slug"] not in have and e["slug"] not in films]


def topic_entries():
    """{topic page slug: the episode slugs its own list holds}."""
    out = {}
    d = os.path.join(V4, "tags")
    for f in sorted(os.listdir(d)):
        if f.endswith(".html"):
            s = open(os.path.join(d, f), encoding="utf-8").read()
            out[f[:-5]] = re.findall(r'<li class="tg-ep[^"]*"[^>]*>\s*<a class="tg-ep-link" href="\.\./episodes/([a-z0-9-]+)\.html"', s)
    return out


def kb_pages():
    """{knowledge base topic page: its episodes (the kbEpisodes list the page's tiles open)}, as the hub links them."""
    hub = read("knowledge-base.html")
    out = {}
    for rel in re.findall(r'<a class="clb-topic" href="(knowledge-base/[a-z0-9-]+\.html)"', hub):
        m = re.search(r'<script type="application/json" id="kbEpisodes">(.*?)</script>', read(rel), re.S)
        out[rel] = json.loads(m.group(1)) if m else []
    return out


def pinned():
    with open(os.path.join(ROOT, "globe-episodes.js"), encoding="utf-8") as fh:
        src = fh.read()
    return json.loads(src[src.index("{"):src.rindex("}") + 1])


def trips():
    """The destinations: the places of the trip data (tools/v4_expeditions.py PLACES)."""
    import v4_expeditions
    return len(v4_expeditions.PLACES)


def conversation_slugs():
    """The entries "conversations" counts (CONVERSATIONS): the numbered episodes, or what the library lists."""
    if CONVERSATIONS == "listed":
        return library_slugs()
    return [e["slug"] for e in meta() if (e.get("epno") or "").strip()]


def episodes():
    """The numbered episodes (episode-meta.json alone: the cheap count the page passes and the checks call)."""
    return sum(1 for e in meta() if (e.get("epno") or "").strip())


def conversations():
    """What "conversations" counts (CONVERSATIONS), without reading the rest."""
    return len(conversation_slugs())


_C = None


def counts():
    global _C
    if _C is not None:
        return _C
    M = meta()
    lib = library_eps()
    from v4_library_refresh import guest_list
    kb = kb_pages()
    tags = {}
    for e in M:
        for t in e.get("tags") or []:
            tags.setdefault(slug(t), set()).add(e["slug"])
    C = {
        "episodes": episodes(),
        "listed": len(library_slugs()),
        "films": sum(1 for e in M if e.get("transcript_expected") is False),
        "guests": len(guest_list(lib)),
        "series": len({e.get("series") for e in M if e.get("series")}),
        "topics": sum(1 for v in tags.values() if len(v) >= THRESHOLD),
        "per_topic": {t: len(v) for t, v in tags.items() if len(v) >= THRESHOLD},
        "kb_topics": len(kb),
        "kb_eps": len({e["slug"] for eps in kb.values() for e in eps}),
        "pinned": len(pinned()),
        "trips": trips(),
    }
    C["conversations"] = C[CONVERSATIONS]
    _C = C
    return C


# ------------------------------------------------------------------------------------------------ the pages
def rules():
    """(page, pattern, replacement): every place a page states a count. A pattern that no longer matches is
    reported, so a reworded page cannot slip out of the count unseen."""
    C = counts()
    ep, conv = str(C["episodes"]), str(C["conversations"])
    return [
        # the home page's and the podcast's descriptions (meta, og, JSON-LD)
        ("index.html", r"(Paragliding podcast with )\d+( interviews)", r"\g<1>%s\2" % ep),
        ("fly-options.html", r"(Paragliding podcast with )\d+( interviews)", r"\g<1>%s\2" % ep),
        ("podcast.html", r"(The Paragliding Atlas podcast: )\d+( interviews)", r"\g<1>%s\2" % ep),
        ("404.html", r"(there are )\d+( episodes and a knowledge base)", r"\g<1>%s\2" % ep),
        ("sitemap.html", r"(<p class=\"sky-stat\">)\d+( series &middot; )\d+( episodes)",
         r"\g<1>%d\g<2>%s\3" % (C["series"], ep)),
        # the destinations, from the trip data (it said 5 once Norway made six; audit 2.1 and 2.2, repair)
        ("sitemap.html", r"(<p class=\"sky-stat\">\d+ series &middot; \d+ episodes &middot; )\d+( destinations)",
         r"\g<1>%d\2" % C["trips"]),
        ("sitemap.html", r'("label": "Trips", "kind": "section", "url": "[^"]*", "sub": ")\d+( destinations")',
         r"\g<1>%d\2" % C["trips"]),
        ("sitemap.html", r'("sub": ")\d+( series, )\d+( episodes")', r"\g<1>%d\g<2>%s\3" % (C["series"], ep)),
        ("sitemap.html", r"(<div class=\"sky-row sky-g\"><h2>)\d+( topics</h2>)", r"\g<1>%d\2" % C["topics"]),
        ("sitemap.html", r"(<h2>The )\d+( series</h2>)", r"\g<1>%d\2" % C["series"]),
        # the conversations (CONVERSATIONS)
        ("enquire.html", r"(The episode library has )\d+( conversations)", r"\g<1>%s\2" % conv),
        ("book.html", r"(The episode library has )\d+( conversations)", r"\g<1>%s\2" % conv),
        ("mission.html", WORD_RX + r"( conversations(?: with designers| is a lot of ground))",
         lambda m: words(C["conversations"]).capitalize() + m.group(1)),
        ("tags.html", r"(<p class=\"kit-intro\">)\d+( subjects across )\d+( conversations\.)",
         r"\g<1>%d\g<2>%s\3" % (C["topics"], conv)),
        # the knowledge base hub: the podcast's count in its description, which the switch holds to the live page's
        # but for the owner's corrections (tools/v2_check.py owner_fixed); its own topics and the episodes their
        # pages are built from in the hero
        ("knowledge-base.html", r"(Paragliding knowledge base from )\d+( podcast interviews)", r"\g<1>%s\2" % ep),
        ("knowledge-base.html", r"(<p>)" + WORD_RX + r"( topics, built from )\d+( long-form interviews)",
         lambda m: "%s%s%s%d%s" % (m.group(1), words(C["kb_topics"]).capitalize(), m.group(2), C["kb_eps"], m.group(3))),
        # the Atlas: the pinned episodes of all of them (tools/v4_atlas.py writes the same)
        ("knowledge-base/encyclopedia/atlas.html", r"\b\d+( of the )\d+( conversations on the Paragliding Atlas podcast, each pinned)",
         r"%d\g<1>%s\2" % (C["pinned"], conv)),
        ("knowledge-base/encyclopedia/atlas.html", r"(<p class=\"atl-lead\">)\d+( of the show(?:&#x27;|')s )\d+( conversations, each pinned)",
         r"\g<1>%d\g<2>%s\3" % (C["pinned"], conv)),
    ]


def kb_hub_tiles(src):
    """The hub's topic tiles: each one's number is the episodes its own page is built from."""
    kb = kb_pages()

    def tile(m):
        n = len(kb.get(m.group(2), []))
        return m.group(1) + str(n) + m.group(3) if n else m.group(0)
    return re.sub(r'(<a class="clb-topic" href="(knowledge-base/[a-z0-9-]+\.html)"><span>[^<]*</span><b>)\d+(</b>)', tile, src)


def kb_popups(src):
    """A knowledge base page's pop-ups say "In series: 5 of 8": the episode's place, by date, among the episodes
    on this page (its kbEpisodes, the list its tiles open), so the pop-up and the page count the same 8."""
    m = re.search(r'(<script type="application/json" id="kbEpisodes">)(.*?)(</script>)', src, re.S)
    if not m:
        return src
    eps = json.loads(m.group(2))
    by = {e["slug"]: e for e in meta()}
    order = sorted(range(len(eps)), key=lambda i: ((by.get(eps[i]["slug"]) or {}).get("published") or "9999", i))
    place = {i: k + 1 for k, i in enumerate(order)}
    it = iter(range(len(eps)))
    body = re.sub(r'"pos": (?:\d+|null), "nser": \d+',
                  lambda _m: '"pos": %d, "nser": %d' % (place[next(it)], len(eps)), m.group(2))
    return src[:m.start(2)] + body + src[m.end(2):]


LEAD = re.compile(r'(<p class="sub">)(' + WORD_RX + r') conversations([.:,])( ?)(\w?)')


def kb_lead(src, n):
    """A knowledge base page's lead sentence opens with its count in words (tools/kb_editorial.py's "sub": "Six
    conversations. A reserve designer ..."): the number of its episodes, the kbEpisodes list its "N conversations"
    and "The N Conversations" count (Know Your Equipment said "Six" over 8, Living The Dream "Five" over 6; audit 2.1,
    repair). Where the count changes and a colon opened a list of who speaks, it becomes a full stop, so the list reads
    as some of them, not all."""
    def lead(m):
        new = words(n).capitalize()
        if new == m.group(2):
            return m.group(0)
        sep, nxt = m.group(3), m.group(5)
        if sep == ":":
            sep, nxt = ".", nxt.upper()
        return m.group(1) + new + " conversations" + sep + m.group(4) + nxt
    return LEAD.sub(lead, src, count=1)


def fill(write=True):
    """Every rule on its page; returns the disagreements found (page, what it said, what it says now)."""
    out, missing = [], []
    pages = {}
    for rel, pat, rep in rules():
        s = pages.get(rel)
        if s is None:
            if not os.path.exists(os.path.join(V4, rel)):
                missing.append((rel, pat))
                continue
            s = pages[rel] = read(rel)
        if not re.search(pat, s):
            missing.append((rel, pat))
            continue
        new = re.sub(pat, rep, s)
        for a, b in zip(re.finditer(pat, s), re.finditer(pat, new)):
            if a.group(0) != b.group(0):
                out.append((rel, a.group(0), b.group(0)))
        pages[rel] = new
    hub = pages.get("knowledge-base.html") or read("knowledge-base.html")
    new = kb_hub_tiles(hub)
    if new != hub:
        out.append(("knowledge-base.html", "a topic tile's number", "the episodes its page is built from"))
    pages["knowledge-base.html"] = new
    for rel, eps in kb_pages().items():
        s = pages.get(rel) or read(rel)
        new = kb_popups(s)
        if new != s:
            out.append((rel, "the pop-ups' In series", "N of the page's %d episodes" % len(eps)))
        lead = kb_lead(new, len(eps))
        if lead != new:
            out.append((rel, "the lead's count", "%s conversations" % words(len(eps)).capitalize()))
        pages[rel] = lead
    if write:
        for rel, s in pages.items():
            if s != read(rel):
                with open(os.path.join(V4, rel), "w", encoding="utf-8") as fh:
                    fh.write(s)
    return out, missing


def main(args):
    C = counts()
    if not args:
        for k, v in C.items():
            if k != "per_topic":
                print("%-13s %s" % (k, v))
        print("conversations = %s (CONVERSATIONS; the owner's to decide, plan 2.1)" % CONVERSATIONS)
        return 0
    if args[0] == "fill":
        out, missing = fill(write=True)
        for rel, a, b in out:
            print("  %s: %s -> %s" % (rel, a, b))
        for rel, pat in missing:
            print("  NOT FOUND %s: %s" % (rel, pat))
        print("v4 counts: %d episodes, %d conversations, %d topics, %d knowledge base topics from %d episodes, "
              "%d pinned; %d changed, %d not found" % (C["episodes"], C["conversations"], C["topics"], C["kb_topics"],
                                                         C["kb_eps"], C["pinned"], len(out), len(missing)))
        return 1 if missing else 0
    if args[0] == "--check":
        out, missing = fill(write=False)
        for rel, a, b in out:
            print("  %s: %s  ->  %s" % (rel, a, b))
        for rel, pat in missing:
            print("  NOT FOUND %s: %s" % (rel, pat))
        print("COUNTS: %d disagreements" % (len(out) + len(missing)))
        return 1 if out or missing else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
