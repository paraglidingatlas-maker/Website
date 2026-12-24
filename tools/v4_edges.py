#!/usr/bin/env python3
"""
One left edge (audit 22 Dec 2026, 1.8 and 1.9; sw-8): every heading starts where the logo starts.

On one page of each kind (PAGES), at 390, 820 and 1440 px wide, the left of the first letter of every h1 and h2 on
the page is compared with the left of the logo in the header. More than 2 px either way is a miss. Left out:
headings in the menu, the footer, a dialog or anything hidden or off the screen; a centred heading (text-align
center: a deliberate centred column); a heading in a sideways rail (a card's title); and a heading inside one of
the deliberate columns in ALLOW (cards, an article's reading column, a framed sheet), each with its reason. The
page is read as a visitor who asked for less motion sees it, so no scroll-in is half way through its move.

    python3 tools/v4_edges.py                      # every page in PAGES; exit 1 on a miss
    python3 tools/v4_edges.py about.html media.html
    python3 tools/v4_edges.py --every about.html   # every heading's offset, the allowed ones too
    python3 tools/v4_edges.py --base http://127.0.0.1:8831/prototypes/v4/

Needs the preview server (python3 -m http.server 8765 at the repo root; tools/v4_gates.py starts one), as
tools/v2_check.py does, and Playwright's Chromium. Run by tools/v4_gates.py (not with --quick).
"""
import argparse
import sys

BASE = "http://127.0.0.1:8765/prototypes/v4/"
WIDTHS = ((390, 844), (820, 1180), (1440, 900))
TOL = 2
# one page of each kind, the five that share a template only once
PAGES = [
    "index.html", "destinations/india.html", "destinations/kenya.html", "destinations/panchgani.html",
    "destinations/norway.html", "expeditions.html", "enquire.html", "about.html", "mission.html", "media.html",
    "media-srs-tapalpa-2026.html", "media-coupe-icare-2026.html", "record-attempt.html", "srs-2027-calendar.html",
    "partners.html", "podcast.html", "library-live.html", "episodes/aljaz-valic-777-paraglidings-slovenian-mavericks.html",
    "tags.html", "tags/accidents.html", "knowledge-base.html", "knowledge-base/meteorology.html",
    "knowledge-base/flight-mechanics.html", "sitemap.html", "privacy-policy.html", "404.html",
]
# Deliberate columns: a heading inside one of these is not held to the logo's edge, from the width given up. Each is a
# frame whose own edge is on the page's edge (a card, a band's box) or a column that stands beside another on purpose.
ALLOW = {
    ".cta-card": ("the booking card: its words inside the card's frame, the frame on the edge", 0),
    ".v4-call": ("the home's booking band: its words padded inside its box (audit 1.2)", 0),
    ".v2-nl": ("the newsletter panel: its words inside the panel, the right-hand column on a wide screen", 0),
    ".enq-quick": ("Enquire's quick-contact card: its words inside the card", 0),
    ".kit-panel": ("a panel's title, inside its panel (the 404's doors)", 0),
    ".tg-ep": ("a topic's episode cards: each title inside its card, the cards in a grid", 0),
    ".cd-side": ("an episode's side boxes: each title inside its box", 0),
    ".cd-center": ("an episode's transcript: the middle column, beside the chapters, on a wide screen", 1100),
    ".cal-sheet": ("the calendar's pages: each month's name with its page, under it or beside it", 0),
    ".clb-how-bub": ("the knowledge base's how-to bubble: a card", 0),
    ".clb-station": ("the knowledge base's levels: each title beside its altitude and number, the altitude on the edge "
                     "(one altimeter since Round 8, 8.8: the level's own; the fixed rail is gone)", 761),
    ".pol-body": ("a policy or essay page's reading column, beside its contents list on a wide screen", 1100),
    ".v2-host-copy": ("the podcast's host: his words beside his portrait on a wide screen", 1000),
    ".v4l-find-in > :nth-child(2)": ("the library's finder: faces and topics in its right-hand column on a wide screen", 901),
    ".pw-chapter": ("Partners' flight line: each chapter's words beside its node, the node on the edge", 0),
    ".pw-contact-in": ("Partners' close: the form card, its words inside its frame", 0),
    ".ex-name": ("Expeditions' giant place names: hung .04em left so the letter, not its box, meets the edge", 0),
    ".wr-cut": ("the speed record's giant Kerio Valley: Kerio hung .055em left so its K, not its box, meets the edge "
                "(audit 6.7)", 0),
}

MEASURE = r"""([allow]) => {
  const logo = document.querySelector('.page-wrap > nav .wordmark, nav .wordmark');
  if (!logo) return { logo: null, rows: [] };
  const L = logo.getBoundingClientRect().left, W = document.documentElement.clientWidth, out = [];
  const hidden = e => { for (let a = e; a && a !== document.body; a = a.parentElement) {
      const c = getComputedStyle(a);
      if (c.display === 'none' || c.visibility === 'hidden' || +c.opacity === 0 || a.hidden) return true; }
    return false; };
  const rail = e => { for (let a = e.parentElement; a && a !== document.body; a = a.parentElement) {
      const c = getComputedStyle(a);
      if (/(auto|scroll)/.test(c.overflowX) && a.scrollWidth > a.clientWidth + 4) return true; }
    return false; };
  for (const h of document.querySelectorAll('h1, h2')) {
    if (h.closest('nav, footer, dialog, [aria-hidden="true"], .v4-menu, .v4ld, template')) continue;
    if (hidden(h)) continue;
    const r = document.createRange(); r.selectNodeContents(h);
    const rs = [...r.getClientRects()].filter(q => q.width > .5 && q.height > .5);
    if (!rs.length) continue;
    const box = h.getBoundingClientRect();
    if (box.width < 2 || box.height < 2) continue;
    const x = Math.min(...rs.map(q => q.left)), right = Math.max(...rs.map(q => q.right));
    if (right <= 0 || x >= W) continue;
    const text = (h.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 48);
    let why = '';
    if (/^(center|right|end)$/.test(getComputedStyle(h).textAlign)) why = 'centred';
    else if (rail(h)) why = 'in a sideways rail';
    else for (const [sel, [reason, from]] of allow) if (W >= from && h.closest(sel)) { why = reason; break; }
    out.push({ tag: h.tagName.toLowerCase(), text, x: Math.round(x * 10) / 10, d: Math.round((x - L) * 10) / 10, why,
               cls: (h.className && typeof h.className === 'string' ? '.' + h.className.trim().split(/\s+/).join('.') : '') });
  }
  return { logo: Math.round(L * 10) / 10, rows: out };
}"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pages", nargs="*")
    ap.add_argument("--base", default=BASE)
    ap.add_argument("--every", action="store_true", help="print every heading, the allowed ones too")
    a = ap.parse_args()
    pages = a.pages or PAGES
    from playwright.sync_api import sync_playwright
    misses = 0
    with sync_playwright() as p:
        b = p.chromium.launch()
        for w, h in WIDTHS:
            ctx = b.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce", service_workers="block",
                                is_mobile=w < 800, has_touch=w < 1000)
            pg = ctx.new_page()
            for page in pages:
                try:
                    pg.goto(a.base + page, wait_until="load", timeout=60000)
                except Exception as e:     # noqa: BLE001  (a page that does not load is a miss of its own)
                    print("FAIL  %4d  %s  did not load: %s" % (w, page, str(e).splitlines()[0][:100]))
                    misses += 1
                    continue
                pg.wait_for_timeout(300)
                res = pg.evaluate(MEASURE, [list(ALLOW.items())])
                if res["logo"] is None:
                    print("note  %4d  %s  no logo in a header: not measured" % (w, page))
                    continue
                bad = [r for r in res["rows"] if not r["why"] and abs(r["d"]) > TOL]
                misses += len(bad)
                if a.every:
                    for r in res["rows"]:
                        flag = "MISS" if r in bad else ("  ok" if not r["why"] else "  - ")
                        print("%s %4d  %-44s %s%-22s %+7.1f  %s%s" % (flag, w, page[:44], r["tag"], r["cls"][:22], r["d"],
                                                                    r["text"], ("   (" + r["why"] + ")") if r["why"] else ""))
                elif bad:
                    for r in bad:
                        print("MISS  %4d  %s  %s%s at %+.1f px from the logo: %s" % (w, page, r["tag"], r["cls"][:30], r["d"], r["text"]))
            ctx.close()
        b.close()
    print("EDGES: %d miss%s on %d pages at %s px" % (misses, "" if misses == 1 else "es", len(pages),
                                                     ", ".join(str(w) for w, _ in WIDTHS)))
    sys.exit(1 if misses else 0)


if __name__ == "__main__":
    main()
