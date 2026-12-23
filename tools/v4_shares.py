#!/usr/bin/env python3
"""
A Share button on every photo and film (the owner's standing rule, 12 Nov 2026; audit 22 Dec 2026, 1.15).

On one page of each kind (the pages tools/v4_edges.py reads), at 1440 px wide, every photograph in the page's
content (an <img> drawn 280 px wide or more, or a film: [data-vid]) must have a Share button ([data-share]) in its
block: the figure, frame, card or list item it sits in, or the element that holds its picture. Left out: the header,
the footer, the menu, a dialog that is shut, anything hidden or off the page, a drawing (an SVG, not a photograph),
and the places in ALLOW, each with its reason (the art-directed backgrounds of an opening, which the owner keeps
clear of buttons, and the like). The page is read as a visitor who asked for less motion sees it.

    python3 tools/v4_shares.py                      # every page in tools/v4_edges.py's list; exit 1 on a miss
    python3 tools/v4_shares.py about.html media.html
    python3 tools/v4_shares.py --base http://127.0.0.1:8831/prototypes/v4/

Needs the preview server (python3 -m http.server 8765 at the repo root; tools/v4_gates.py starts one) and
Playwright's Chromium. Run by tools/v4_gates.py (not with --quick).
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v4_edges import BASE, PAGES     # noqa: E402  (one page of each kind, read on the same server)

MIN_W = 280
# where a photograph has no Share button on purpose, each with its reason
ALLOW = {
    "#held": "the home's opening: art-directed backgrounds (the plan, home-12: no buttons over them)",
    ".kit-hero:not(.v2-split) .kit-hero-media": "a page's opening photograph, behind its title: an art-directed background",
    ".khero-stage, .gf-lead-media, .pg-hero": "a trip's or a comp's opening photograph, behind its title: an art-directed background",
    ".ex-sky-ph": "Expeditions' opening skies, behind the two trips' names: art-directed backgrounds",
    ".e-cam, .e-poster, .e-reach-band, .e-fr": "the Media page's opening pull-back (its shot and the four posters), a band's backdrop and the "
                                               "delivery frames' drawings",
    ".v4-bg": "a page's moving background (Mission's film), behind its words",
    ".ep2-hero, .cd-player": "an episode's film: the Share is under its Watch and Listen row",
    ".srh": "the speed record's opening film: its frames, behind the words",
    ".md-list": "a film in the reel's list: it plays in the frame above, whose Share shares it",
    ".md-ph, .gf-ph": "a still in a grid that opens in the viewer, which has its Share (and the credit)",
    ".kfly-slide": "a trip's overview slides: each is shared from its step's words (tools/v4_ux.py)",
    ".v4i-fl-map, .v4i-ridge-pin": "the trip's 3D flight: the terrain drawn from elevation data, not a photograph",
    ".lb-lead": "the home's listening band: an episode's audio player (audio keeps its own controls; the episode's page shares it)",
    ".nx-card, .ep2-card-art, .v4-feat-art, .v4l-fm-im, .lib-card, .tg-ep, .v2-ep-card, .nx-row, .sl-row, .kit-card, .ep-tile, .v4-latest":
        "a card that opens an episode or a trip: the card is the link, the page it opens shares it",
    ".v4l-stills, .v4l-row, .v4l-guest, .v4l1-hero": "the library's rows and faces: links to the episodes",
    ".cal-open-sheet": "the calendar's cover in the opening: a link to its pages, each of which has its Share",
    ".clb-station, .k-lens, .kfig, .bf-fig": "the knowledge base's drawings and stills: figures that teach, opened from their topic",
    ".gr-podium, .gr-bg": "the podium's backdrop: a texture behind the results",
    ".nf": "the 404 page's picture",
}

MEASURE = r"""([allow, minW]) => {
  const main = document.querySelector('#v4-main') || document.querySelector('main') || document.body;
  const W = document.documentElement.clientWidth, out = [];
  const hidden = e => { for (let a = e; a && a !== document.body; a = a.parentElement) {
      const c = getComputedStyle(a);
      if (c.display === 'none' || c.visibility === 'hidden' || a.hidden) return true;
      if (a.tagName === 'DIALOG' && !a.open) return true; }
    return false; };
  const scope = e => e.closest('figure, .v4br, [data-share-box], .gxa-f, .kfly-step, li, .md-main, .ev-ch, .gffv, .gfv, article, .nw-film-w, .gt-c, .pw-hero, .pw-air-photo, .wr-plate-img')
    || (e.parentElement && e.parentElement.tagName === 'PICTURE' ? e.parentElement.parentElement : e.parentElement);
  const els = [...main.querySelectorAll('img, [data-vid]')];
  const targets = new Set([...document.querySelectorAll('[data-share-url^="#"]')].map(b => decodeURIComponent(b.getAttribute('data-share-url').slice(1))));
  for (const e of els) {
    if (e.closest('nav, footer, .v4-menu, .v4ld, template')) continue;
    if (hidden(e)) continue;
    const b = e.getBoundingClientRect();
    if (e.tagName === 'IMG' && (b.width < minW || b.height < 120)) continue;
    if (e.tagName === 'IMG' && /\.svg(\?|$)/.test(e.currentSrc || e.src || '')) continue;     // a drawing, not a photograph
    if (b.width < 2 || b.height < 2) continue;
    let why = '';
    for (const [sel, reason] of allow) if (e.closest(sel)) { why = reason; break; }
    const s = scope(e);
    // shared: a Share button in its block, or one anywhere that names it (data-share-url="#<id>" of the photo's block
    // or of anything around it: a portrait whose Share sits under it, a breaker sharing its gallery frame)
    let named = false;
    for (let a = e; a && a !== document.body && !named; a = a.parentElement) if (a.id && targets.has(a.id)) named = true;
    const ok = !!(s && s.querySelector('[data-share]')) || named;
    const src = e.tagName === 'IMG' ? (e.currentSrc || e.src || '').split('/').pop().split('?')[0] : 'film ' + e.getAttribute('data-vid');
    const box = s ? (s.tagName.toLowerCase() + (s.id ? '#' + s.id : '') + (typeof s.className === 'string' && s.className ? '.' + s.className.trim().split(/\s+/).slice(0, 2).join('.') : '')) : '';
    out.push({ src: src.slice(0, 60), w: Math.round(b.width), box, ok, why });
  }
  return out;
}"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pages", nargs="*")
    ap.add_argument("--base", default=BASE)
    ap.add_argument("--every", action="store_true", help="print every photograph, the shared and allowed ones too")
    a = ap.parse_args()
    pages = a.pages or PAGES
    from playwright.sync_api import sync_playwright
    misses = 0
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", service_workers="block")
        pg = ctx.new_page()
        pg.add_init_script("try { sessionStorage.setItem('v4ld', '1') } catch (e) {}")
        for page in pages:
            try:
                pg.goto(a.base + page, wait_until="load", timeout=60000)
            except Exception as e:     # noqa: BLE001  (a page that does not load is a miss of its own)
                print("FAIL  %s  did not load: %s" % (page, str(e).splitlines()[0][:100]))
                misses += 1
                continue
            pg.wait_for_timeout(300)
            rows = pg.evaluate(MEASURE, [list(ALLOW.items()), MIN_W])
            bad = [r for r in rows if not r["ok"] and not r["why"]]
            misses += len(bad)
            for r in rows if a.every else bad:
                flag = "MISS" if r in bad else ("  ok" if r["ok"] else "  - ")
                print("%s  %-40s %-42s %4dpx  in %s%s" % (flag, page[:40], r["src"][:42], r["w"], r["box"][:40],
                                                          ("   (" + r["why"] + ")") if r["why"] and not r["ok"] else ""))
        ctx.close()
        b.close()
    print("SHARES: %d photograph%s or film%s without a Share button on %d pages" % (misses, "" if misses == 1 else "s",
                                                                                  "" if misses == 1 else "s", len(pages)))
    sys.exit(1 if misses else 0)


if __name__ == "__main__":
    main()
