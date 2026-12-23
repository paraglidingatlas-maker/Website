#!/usr/bin/env python3
"""
A Share button on every photo and film (the owner's standing rule, 12 Nov 2026; audit 22 Dec 2026, 1.15): the
photographs the trip galleries (tools/v4_ux.py) and the breakers (tools/v4_breakers.py) do not reach.

  - India: the eight terrain cards of the flight (.v4i-fl-card) and "Bir Billing In Pictures" (.v4i-fl-row-g): each
    figure takes the id photo-<file name> and a Share button at the end of its caption, as Kenya's gallery has;
  - Norway: each film card (.nw-film) gets the site's play mark (the YouTube-style rounded rectangle, never round)
    and a Share button beside its title; a filmed episode shares its YouTube link, one without a film its page;
  - About: the glacier still of the opening and the founder's portrait;
  - Partners: the opening photograph (Coupe Icare), OverOslo and the portrait beside the trust rules;
  - the podcast: the host's portrait (its Share under it, the portrait fading out at its edges).
A photo shares the page's own link, page#photo-<name>, which opens on it (the photo carries that id). The pages with
a Share button get v4-share.css and v4-share.js between tools/v4_ux.py's own marks.

Runs in tools/v4_build.py after tools/v4_breakers.py, when every page here is written; a second run writes the same
bytes (a button already there is written again in its place). The pages it reaches are not translated, so the
words it adds (the titles) need no translations.

    python3 tools/v4_photo_share.py
"""
import hashlib
import html
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V4 = os.path.join(ROOT, "prototypes", "v4")
SHARE_MARK = ("<!--v4u-share-->", "<!--/v4u-share-->")
# the site's play mark (owner, 12 Nov 2026: the YouTube-style rounded rectangle of the galleries, never round)
PLAY = ('<span class="nw-play" aria-hidden="true"><svg viewBox="0 0 10 10" aria-hidden="true"><path d="M2 1.2v7.6c0 .5.5.8.9.5l5.9-3.8'
        'c.4-.2.4-.8 0-1L2.9.7C2.5.4 2 .7 2 1.2z"/></svg></span>')


def ver(name):
    return hashlib.md5(open(os.path.join(V4, name), "rb").read()).hexdigest()[:8]


def share_head(rel, src):
    """v4-share.css and v4-share.js in the head (the same block tools/v4_ux.py writes)."""
    up = "../" * rel.count("/")
    head = ('<link rel="stylesheet" href="%sv4-share.css?v=%s"><script defer src="%sv4-share.js?v=%s"></script>'
            % (up, ver("v4-share.css"), up, ver("v4-share.js")))
    if SHARE_MARK[0] in src:
        i = src.index(SHARE_MARK[0])
        j = src.index(SHARE_MARK[1], i) + len(SHARE_MARK[1])
        return src[:i] + SHARE_MARK[0] + head + SHARE_MARK[1] + src[j:]
    k = src.index("</head>")
    return src[:k] + SHARE_MARK[0] + head + SHARE_MARK[1] + "\n" + src[k:]


def button(cls, url, title=None):
    t = ' data-share-title="%s"' % html.escape(title, quote=True) if title else ""
    return '<button type="button" class="%s" data-share data-share-url="%s"%s></button>' % (cls, url, t)


def strip(block, cls):
    """the block without the button this pass put in it before (so a second run writes the same bytes)"""
    return re.sub(r'<button type="button" class="%s" data-share[^>]*></button>' % re.escape(cls), "", block)


def stem(block):
    m = re.search(r'<img [^>]*\bsrc="[^"]*/([\w-]+)\.\w+"', block)
    return m.group(1) if m else None


def with_id(tag, pid):
    tag = re.sub(r'\sid="photo-[\w-]+"', "", tag)
    return tag[:-1] + ' id="%s">' % pid


def figures_with_caption(src, fig_re, cls):
    """figures whose caption ends with a Share button, and the figure with the id it shares"""
    def one(m):
        tag, body = m.group(1), strip(m.group(2), cls)
        s = stem(body)
        if not s or "</figcaption>" not in body:
            return m.group(0)
        b = re.search(r"<figcaption><b>(.*?)</b>", body)
        title = html.unescape(re.sub(r"<[^>]+>", "", b.group(1))) if b else None
        body = body.replace("</figcaption>", button(cls, "#photo-" + s, title) + "</figcaption>", 1)
        return with_id(tag, "photo-" + s) + body + "</figure>"
    return re.sub(fig_re, one, src, flags=re.S)


def india(src):
    src = figures_with_caption(src, r'(<figure class="v4i-fl-card"[^>]*>)(.*?)</figure>', "v4sh-cap")
    k = src.find('<div class="v4i-fl-row-g">')
    if k >= 0:
        e = src.index("</section>", k)
        src = src[:k] + figures_with_caption(src[k:e], r"(<figure>|<figure [^>]*>)(.*?)</figure>", "v4sh-cap") + src[e:]
    return src


def youtube(slug):
    """the episode's film on YouTube, from its v4 page's own Watch link, or None"""
    p = os.path.join(V4, "episodes", slug + ".html")
    if not os.path.exists(p):
        return None
    m = re.search(r'href="(https://www\.youtube\.com/watch\?v=[\w-]+)"', open(p, encoding="utf-8").read())
    return m.group(1) if m else None


def norway(src):
    def one(m):
        block = m.group(0)
        a = re.search(r'<a class="nw-film" href="([^"]+)">(.*?)</a>', block, re.S)
        if not a:
            return block
        href, inner = a.group(1), a.group(2)
        pic = re.search(r'<span class="nw-film-pic">.*?<img [^>]*>(</span>)', inner, re.S)
        if pic:     # written before: the picture back as the generator wrote it
            img = re.search(r"<img [^>]*>", pic.group(0)).group(0)
            inner = inner[:pic.start()] + img + inner[pic.end():]
        slug = os.path.basename(href)[:-5]
        t = re.search(r"<span>(.*?)</span>", inner)
        title = html.unescape(t.group(1)) if t else None
        inner = re.sub(r"(<img [^>]*>)", lambda i: '<span class="nw-film-pic">' + PLAY + i.group(1) + "</span>", inner, count=1)
        share = button("v4sh-cap nw-share", youtube(slug) or href, title)
        return '<div class="nw-film-w"><a class="nw-film" href="%s">%s</a>%s</div>' % (href, inner, share)
    src = re.sub(r'<div class="nw-film-w">.*?</div>|<a class="nw-film" href="[^"]+">.*?</a>', one, src, flags=re.S)
    return src


def overlay(src, open_re, cls, pid=None, title=None, url=None):
    """a Share button over the photograph's corner (the block that holds the picture is open_re's element)"""
    m = re.search(open_re, src)
    if not m:
        return src
    tag = m.group(0)
    end = src.index("</picture>", m.end()) + len("</picture>")
    inner = strip(src[m.end():end], cls)
    after = src[end:]
    after = re.sub(r'^\s*<button type="button" class="%s" data-share[^>]*></button>' % re.escape(cls), "", after)
    s = pid or "photo-" + (stem(inner) or "photo")
    new_tag = with_id(tag, s) if pid is not False else tag
    return src[:m.start()] + new_tag + inner + button(cls, url or "#" + s, title) + after


def after_block(src, photo_re, cls, title=None):
    """the photograph's block takes the id photo-<name>, and the Share button follows the block (positioned by the
    page: for a photograph behind words, where a button in the photo's own corner would sit under them)"""
    m = re.search(photo_re, src)
    if not m:
        return src
    end = src.index("</picture>", m.end())
    s = stem(src[m.end():end])
    if not s:
        return src
    src = src[:m.start()] + with_id(m.group(0), "photo-" + s) + src[m.end():]
    close = src.index("</div>", src.index("</picture>", m.start())) + len("</div>")
    rest = re.sub(r'^<button type="button" class="%s" data-share[^>]*></button>' % re.escape(cls), "", src[close:])
    return src[:close] + button(cls, "#photo-" + s, title) + rest


def about(src):
    src = overlay(src, r'<div class="kit-hero-media"[^>]*>', "v4sh-ph", title="Flying above a glacier")
    src = overlay(src, r'<div class="v2-person-pic"[^>]*>', "v4sh-ph", title="Aninder Singh, founder of Paragliding Atlas")
    return src


def partners(src):
    src = after_block(src, r'<div class="pw-hero-photo"[^>]*>', "v4sh-ph pw-hero-share",
                      title="Meeting the people who build the gear, Coupe Icare")
    src = overlay(src, r'<div class="pw-air-photo"[^>]*>', "v4sh-ph pw-air-share", title="OverOslo, June 2025: above the festival crowd")
    src = overlay(src, r'<figure class="pw-portrait"[^>]*>', "v4sh-ph", title="Aninder Singh")
    return src


def podcast(src):
    # the host's portrait fades out at its edges (a vignette, a mask on its own block, which would fade a button inside
    # it too): its Share follows the block and is laid over the portrait's lower right by v4-share.css, on the small
    # dark glass About and Partners use (under the portrait it floated alone between the sections; audit 1.15 repair).
    # The first version's button, under the portrait, goes.
    src = re.sub(r'(<div class="v2-host-photo"[^>]*>.*?</picture></div>)<button type="button" class="v4sh-cap v2-host-share"'
                 r' data-share[^>]*></button>', r"\1", src, count=1, flags=re.S)
    return after_block(src, r'<div class="v2-host-photo"[^>]*>', "v4sh-ph v2-host-share",
                       title="Aninder Singh, host of the Paragliding Atlas podcast")


PAGES = {"destinations/india.html": india, "destinations/norway.html": norway, "about.html": about, "partners.html": partners,
         "podcast.html": podcast}


def main():
    for rel, fn in PAGES.items():
        p = os.path.join(V4, rel)
        src = open(p, encoding="utf-8").read()
        out = fn(src)
        if "data-share" in out:
            out = share_head(rel, out)
        if out != src:
            with open(p, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(out)
    print("v4_photo_share: Share on the photographs of %d pages" % len(PAGES))


if __name__ == "__main__":
    main()
