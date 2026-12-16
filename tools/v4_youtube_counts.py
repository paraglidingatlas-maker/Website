#!/usr/bin/env python3
"""
The Media page's YouTube numbers ("One joint post, two audiences": subscribers and views), kept up to date
(owner, 16 Dec 2026: "add a rule to update this number weekly, do yourself without asking for any permission").

Reads the channel's own public About page (https://www.youtube.com/@ParaglidingAtlas/about), the two fields
YouTube prints for the channel itself: subscriberCountText (YouTube rounds it, e.g. "2.28K subscribers") and
viewCountText (exact, e.g. "322,216 views"). Nothing is estimated: the subscriber figure is shown as YouTube
shows it, with the date it was read.

Writes the line in tools/v4_media.py (the source; the build keeps it) and in prototypes/v4/media.html (the built
page), so a clean build and the page agree. Prints what changed; exits 0 with "no change" if the numbers are the
same, and 2 without writing anything if the page could not be read or parsed.

    python3 tools/v4_youtube_counts.py            # fetch and write
    python3 tools/v4_youtube_counts.py --dry-run  # fetch and print only
"""
import datetime as dt
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = [os.path.join(ROOT, "tools", "v4_media.py"), os.path.join(ROOT, "prototypes", "v4", "media.html")]
URL = "https://www.youtube.com/@ParaglidingAtlas/about"
LINE = re.compile(r'<dl class="e-base">.*?</dl>')


def fetch():
    req = urllib.request.Request(URL, headers={"Accept-Language": "en-US,en;q=0.9",
                                               "User-Agent": "Mozilla/5.0 (site stats updater)"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read().decode("utf-8", "replace")


def parse(page):
    subs = re.search(r'"subscriberCountText":"([0-9][0-9.,]*[KM]?) subscribers"', page)
    views = re.search(r'"viewCountText":"([0-9][0-9,]*) views"', page)
    if not subs or not views:
        return None
    return subs.group(1), views.group(1)


def render(subs, views, day):
    when = "%d %s %d" % (day.day, day.strftime("%b"), day.year)
    return ('<dl class="e-base"><div><dt>YouTube subscribers</dt><dd>%s <small>(%s)</small></dd></div>'
            '<div><dt>YouTube views</dt><dd>%s <small>all videos</small></dd></div></dl>' % (subs, when, views))


def main():
    dry = "--dry-run" in sys.argv
    try:
        got = parse(fetch())
    except Exception as e:  # network or YouTube refusal: leave the page as it is
        print("youtube counts: could not read the channel page (%s); nothing written" % e)
        return 2
    if not got:
        print("youtube counts: the channel page had no subscriber/view fields; nothing written")
        return 2
    subs, views = got
    print("youtube counts: %s subscribers, %s views" % (subs, views))
    changed = []
    for path in FILES:
        src = open(path, encoding="utf-8").read()
        m = LINE.search(src)
        if not m:
            print("youtube counts: no e-base line in %s" % os.path.relpath(path, ROOT))
            return 2
        old = m.group(0)
        old_nums = re.findall(r"<dd>([^<]*?) <small>", old)
        if old_nums == [subs, views]:
            continue
        new = render(subs, views, dt.date.today())
        changed.append(os.path.relpath(path, ROOT))
        if not dry:
            open(path, "w", encoding="utf-8").write(src.replace(old, new, 1))
    print("youtube counts: %s" % (("updated " + ", ".join(changed)) if changed else "no change"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
