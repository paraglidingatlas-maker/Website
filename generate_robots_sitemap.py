"""Generate sitemap.xml for the whole site.

robots.txt is written by generate_llms_txt.py, which owns it alongside llms.txt.
Two generators writing one file is how that file ends up depending on run order.

The site had neither. sitemap.html is a human facing graph; crawlers need the
XML. Run after adding or removing pages:  python3 generate_robots_sitemap.py
"""
import os
import sys
_R = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _R)
import site_config as _cfg  # single source of truth for the site address
import datetime, glob, os

BASE = _cfg.BASE   # see site_config.py and MIGRATION.md
SKIP = ("prototypes/", "templates/")

def priority(p):
    if p == "index.html": return "1.0"
    if p in ("podcast.html", "knowledge-base.html", "library.html", "about.html"): return "0.9"
    if p.startswith("knowledge-base/"): return "0.7"
    if p == "sitemap.html": return "0.4"
    return "0.6"                       # episode pages

def freq(p):
    return "weekly" if p in ("index.html", "podcast.html", "library.html") else "monthly"

def indexable(p):
    """Skip anything that tells crawlers not to index it. Redirect stubs carry
    noindex, and advertising them in the sitemap is a contradiction."""
    try:
        h = open(p, encoding="utf-8", errors="replace").read(4000)
    except OSError:
        return False
    return "noindex" not in h

pages = sorted(p.replace(os.sep, "/") for p in glob.glob("**/*.html", recursive=True)
               if not p.replace(os.sep, "/").startswith(SKIP) and indexable(p))

# lastmod is the date of the last real change, not the file's mtime. The mtime
# changed on every build and every fresh checkout, so all 177 dates said "today"
# and sitemap.xml churned daily; search engines discount a lastmod like that.
# Source: the page's last commit, as for dateModified in inject_site_schema.py,
# so the two agree. A page with uncommitted changes (dateModified lines ignored,
# since those are build churn, not content) or with no history yet is dated
# today: that is the date it will carry once committed, so a rebuild after the
# commit writes the same file.
import subprocess

def _git(*args):
    try:
        r = subprocess.run(["git", *args], capture_output=True, text=True, check=True)
        return r.stdout
    except (OSError, subprocess.CalledProcessError):
        return None

_TODAY = datetime.date.today().isoformat()
# --numstat, not --name-only: git (2.43) applies -I to the patch and to --numstat but not to --name-only, so a page
# whose only change was its dateModified line counted as changed, was dated today on the build's second run, and
# failed the deploy's drift check (chat 31, 9 Dec 2026)
_dirty = _git("diff", "--numstat", "-I", '"dateModified"', "HEAD", "--")
_dirty = set(ln.split("\t", 2)[2] for ln in _dirty.splitlines() if ln.count("\t") >= 2) if _dirty is not None else None

def lastmod(p):
    if _dirty is None:                      # not a git checkout: old behaviour
        return datetime.date.fromtimestamp(os.path.getmtime(p)).isoformat()
    if p in _dirty:
        return _TODAY
    d = (_git("log", "-1", "--format=%cs", "--", p) or "").strip()
    return d or _TODAY                      # untracked: new page, dated today

rows = []
for p in pages:
    ts = lastmod(p)
    rows.append("  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n"
                "    <changefreq>%s</changefreq>\n    <priority>%s</priority>\n  </url>"
                % (_cfg.public_url(p), ts, freq(p), priority(p)))

with open("sitemap.xml", "w", encoding="utf-8") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "\n".join(rows) + "\n</urlset>\n")

