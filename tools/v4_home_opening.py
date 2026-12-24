#!/usr/bin/env python3
"""
The home page's opening (owner, 24 Oct 2026: "do it", then "put it on main V4 hero image"): design F2, the season
route over a giant place name with the wing cut out in front of it, and E's move through the cloud between places.

Its source is the sample the owner reviews, prototypes/v4/samples/opening/index.html. This copies that sample into the
v4 home page in place of the old hero (the footage, the ridge drawing and the headline):

  - its photo layers into prototypes/v4/img/opening/ (only the files that differ are written), and each place's
    photograph in smaller copies beside them, the copy a screen takes chosen by the page and the script alike
    (ground_copies, ground_tiers);
  - its hero markup between marks in prototypes/v4/index.html, the page links made the home page's own;
  - its styles fenced to #held (every rule scoped, its classes on <html> renamed op-*, its keyframes op-*), so the
    site's styles and the opening's leave each other alone; the sample's own header, body and font rules stay out;
  - its script, the photo paths under img/opening/.

Run it by hand after a change to the sample (like tools/v4_opening.py); the build keeps what it wrote. Idempotent.

    python3 tools/v4_home_opening.py
"""
import os
import re
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V4 = os.path.join(ROOT, "prototypes", "v4")
SRC = os.path.join(V4, "samples", "opening")
PAGE = os.path.join(V4, "index.html")
IMG = os.path.join(V4, "img", "opening")
MARK = ("<!-- v4-home-opening: tools/v4_home_opening.py -->", "<!-- /v4-home-opening -->")
HEAD = ("<!-- v4-home-opening-head -->", "<!-- /v4-home-opening-head -->")
TAIL = ("<!-- v4-home-opening-script -->", "<!-- /v4-home-opening-script -->")
MEDIA = (".webp", ".jpg", ".png", ".mp4", ".webm")
# each place's photograph in smaller copies (audit 22 Dec 2026, 3.10, rounds 2 to 4 repair): see ground_copies()
COPY_W = (800, 1280, 1920)     # a copy only where the photograph is wider
COPY_Q = 80                    # WebP quality of a copy
SLACK = 1.15                   # a copy serves while the photograph is drawn at most 15% wider than the copy
PHONE_MAX = 860                # the opening's phone and tablet layout: up to 860px, its stage at least 560px tall
STAGE_MIN = (560, 680)         # the stage's least height: phone and tablet layout, wider (max(100svh,560px); 680px)
HTML_CLASSES = ("js", "arrive", "fine", "gl", "gl-on")        # the classes the opening puts on <html>
KEYFRAMES = ("settle", "glide-away", "glide", "draw", "rise", "bump")
SKIP = re.compile(r"^(\*|html|body|a|img|button|:root|\.nav\b|\.nav-|\.cta\b|\.menu\b|\.band\b|\.figs\b|\.logo\b)")


def split_rules(css):
    """Top-level blocks: (prelude, body) for rules, ('@...', inner) for at-rules with a block."""
    out, i, n = [], 0, len(css)
    while i < n:
        j = css.find("{", i)
        if j < 0:
            break
        pre = css[i:j].strip()
        depth, k = 1, j + 1
        while depth:
            if css[k] == "{":
                depth += 1
            elif css[k] == "}":
                depth -= 1
            k += 1
        out.append((pre, css[j + 1:k - 1]))
        i = k
    return out


def scope_selector(sel):
    sel = sel.strip()
    if SKIP.match(sel):
        return None
    # a qualifier on <html> first: .js, .arrive, .fine, .gl, .gl-on, html:not(.js)
    m = re.match(r"^(html)?((?::not\(\.(?:%s)\)|\.(?:%s))+)(?=[\s>+~]|$)" % ("|".join(HTML_CLASSES), "|".join(HTML_CLASSES)), sel)
    if m and m.group(2):
        q = re.sub(r"\.(%s)\b" % "|".join(re.escape(c) for c in HTML_CLASSES), r".op-\1", m.group(2))
        rest = sel[m.end():].strip()
        if rest.startswith(".held") or rest.startswith(".auto"):
            return "html" + q + " " + scope_selector(rest)
        return "html" + q + " #held" + (" " + rest if rest else "")
    if sel.startswith(".held"):
        return "#held" + sel[len(".held"):]
    if sel.startswith(".auto"):                      # the autoplay class sits on the opening itself
        return "#held" + sel
    return "#held " + sel


def scope_css(css):
    out = []
    for pre, body in split_rules(css):
        if pre.startswith("@keyframes"):
            name = pre.split()[1]
            out.append("@keyframes op-%s{%s}" % (name, body.strip()))
        elif pre.startswith("@media") or pre.startswith("@supports"):
            inner = scope_css(body)
            if inner:
                out.append("%s{%s}" % (pre, inner))
        else:
            sels = [scope_selector(s) for s in pre.split(",")]
            sels = [s for s in sels if s]
            if sels:
                body = re.sub(r"\s*\n\s*", "", body.strip())
                for k in KEYFRAMES:
                    body = re.sub(r"(animation(?:-name)?:[^;]*?)\b%s\b" % re.escape(k), r"\1op-%s" % k, body)
                out.append("%s{%s}" % (",".join(sels), body))
    return "".join(out)


def strip_comments(css):
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def site_edge(css):
    """The opening on the site's one left edge (audit 22 Dec 2026, 1.7: home-4, home-6, home-15, home-21, sw-8).
    The sample keeps its own gutter (16px on a phone, 5vw up to 72px); on the home page the headline, the giant
    place name, the route and the dock stand on the page's edge, --edge-x, like the logo above them and every
    section below (24px on a phone, 41px on a tablet, 70px at 1440, 72px wider)."""
    swaps = (
        # the opening's gutter is the page's edge
        ("--gutter:clamp(16px,5vw,72px)", "--gutter:var(--edge-x)"),
        # on a phone and a tablet the place name and the dock had 16px written in
        ("#held .w{left:calc(16px - .05em)}", "#held .w{left:calc(var(--gutter) - .05em)}"),
        ("margin:calc(64px + 74vw) 16px 0", "margin:calc(64px + 74vw) var(--gutter) 0"),
        # the pause button at the end of the line stays on the screen (its 44px tap area ran 17px past the line's
        # end, off the screen on a phone); the line stops where the button starts
        ("#held .play{display:none;position:absolute;right:-17px;", "#held .play{display:none;position:absolute;right:0;"),
        ("#held.auto .deck::after{content:\"\";position:absolute;top:-1px;left:0;width:calc(100% - 36px);",
         "#held.auto .deck::after{content:\"\";position:absolute;top:-1px;left:0;width:calc(100% - 44px);"),
    )
    for a, b in swaps:
        if css.count(a) != 1:
            raise SystemExit("v4_home_opening: the opening's edge rule moved (%r)" % a)
        css = css.replace(a, b)
    # the last place on the route (Panchgani) reads back from the end of the line, so its name never runs past the
    # line or off a phone's screen: its box runs from its marker to the line's end and the name ends there. It
    # shares the other names' line at every width (below 600px the name before it reads back from its own marker
    # to make the room: site_finish, audit 3.3).
    css += ("@media (max-width:860px){#held .tp.lt{right:0;width:auto}"
            "#held .tp.lt .tp-n{top:4px;left:auto;right:0;text-align:right;translate:none;margin:-8px -4px 0 0}}"
            # on that edge a phone's column is 16px narrower: the price's label ("From, per pilot") keeps its one
            # line (its column takes its own width), and the note beside the trip's button breaks before "6 places",
            # not before a lone last word
            "@media (max-width:559px){#held .trip{grid-template-columns:minmax(0,1fr) minmax(0,1fr) auto}}"
            "#held .t-go small{text-wrap:pretty}"
            # a figure and its unit stay on one line in every language ("2 400 m" in French broke at 390px; audit 2.12)
            "#held .trip dd b{white-space:nowrap}")
    return css


def site_buttons(css):
    """The opening's buttons as the site's (audit 22 Dec 2026, 1.5): the lines button's label sits inside its two
    lines (it had .2rem at each end, so the lines ended on the label), and the solid button's slanted colour keeps
    its foot on the edge and leans out at the top right, or, where the button ends on the right edge (the trip's
    button beside the readout, wider than a phone), keeps its top right corner on that edge."""
    swaps = (
        ("#held .btn-lines{padding:.95rem .2rem;", "#held .btn-lines{padding:.95rem 1.1rem;"),
        ("#held .btn-solid::before{content:\"\";position:absolute;inset:0;background:var(--orange);transform:skewX(-8deg);",
         "#held .btn-solid::before{content:\"\";position:absolute;inset:0;background:var(--orange);transform:skewX(-8deg);transform-origin:0 100%;"),
    )
    for a, b in swaps:
        if css.count(a) != 1:
            raise SystemExit("v4_home_opening: the opening's button rule moved (%r)" % a)
        css = css.replace(a, b)
    return css + "@media (min-width:861px){#held .t-go .btn-solid::before{transform-origin:100% 0}}"


def site_finish(css):
    """The opening's finish (audit 22 Dec 2026, round 3).

    3.2 On a phone and a tablet the site's description (the kicker) stands right above the headline, as on a laptop,
        so the first screen says what the site is (it came last, under the trip, off the first screen). The swipe
        hint has 8px more room under the months. The dock starts higher by what this adds, so the trip's button stays
        on the first screen (the owner's phone opening, 27 Oct: the route, the headline and the trip's title, dates
        and button on the photo's foot).
    3.3 The season line: every place's name on one line (below 600px Kenya's name reads back from its marker, which
        leaves Panchgani's the end of the line and no row of its own); the months 6px further under the ticks, so
        the chosen place's orange ring never reaches its month; below 600px the quarter months in three letters
        (Apr, Jul, Oct, Jan with its 2028, Apr) where fourteen single letters were, from 600px every month in three.
    3.4 The pause at the end of the trip's line is a control you can see: a 30px outlined square (not round: paused,
        it shows a play sign, and the site has no round play buttons), its tap area still 44px. The line, its
        progress and the skip stop 12px short of it.
    3.5 A date range never breaks inside itself ("3 to 12 / Nov 2027" did on a phone): the dates break only after a
        separator, and their lines are balanced. CSS only, so the translated pages keep their segments."""
    return css + (
        # 3.2
        "@media (max-width:860px){#held .op-kicker{order:3;margin:1.1rem 0 0}#held h1{margin-top:.45rem}"
        "#held .swipe{margin-top:calc(.1rem + 8px)}"
        "#held .dock{margin-top:max(calc(64px + 52vw),calc(max(100svh,560px) - 452px))}}"
        "@media (max-width:860px) and (max-height:720px){"
        "#held .dock{margin-top:max(calc(64px + 48vw),calc(max(100svh,560px) - 432px))}}"
        # 3.3
        "#held .route{height:82px}#held .rt-m{top:68px}"
        "@media (max-width:860px){#held .route{height:76px}#held .rt-m{top:64px}}"
        "@media (min-width:600px) and (max-width:860px){#held .rt-m{letter-spacing:.04em}#held .rt-m .l{display:inline}}"
        "@media (max-width:599px){#held .tp-n{letter-spacing:.04em}"
        "#held .tp:has(+input+.tp.lt) .tp-n{left:auto;right:50%;translate:none;text-align:right;margin-right:-4px}"
        "#held .rt-m li{visibility:hidden}#held .rt-m li.q{visibility:visible}"
        "#held .rt-m li.q{color:var(--gray-light)}#held .rt-m li.q .l,#held .rt-m li.q em{display:inline}}"
        # on a narrow phone the names a little smaller, Kenya's ending just short of its marker: one line, never touching
        "@media (max-width:419px){#held .tp-n{font-size:.66rem;letter-spacing:.02em}"
        "#held .tp:has(+input+.tp.lt) .tp-n{margin-right:-2px}}"
        "@media (max-width:359px){#held .tp-n{font-size:.6rem;letter-spacing:0}}"
        # 3.4
        "#held .play{top:-16px;width:30px;height:30px;border:1px solid color-mix(in srgb,var(--white) 42%,transparent);"
        "border-radius:7px;background:color-mix(in srgb,var(--bg) 30%,transparent);"
        "color:color-mix(in srgb,var(--white) 86%,transparent);"
        "transition:color .3s var(--ease),border-color .3s var(--ease),transform .3s var(--ease)}"
        "#held .play::before{content:\"\";position:absolute;inset:-8px}"
        "#held .play:hover,#held .play:focus-visible{color:var(--white);border-color:color-mix(in srgb,var(--white) 86%,transparent)}"
        "#held.auto .deck::after,#held.auto .deck::before,#held .skip{width:calc(100% - 42px)}"
        # 3.5
        # (text-wrap is the shorthand of the wrap mode as well: written before white-space, so nowrap holds)
        "#held .f-dates dd{text-wrap:balance;white-space:nowrap}#held .f-dates dd small{white-space:normal}"
        "#held .f-fly dd{text-wrap:balance}"   # "a cloudbase of 3 to / 3.6 km" no more
        # (a separator a line may break before, never after: the dot holds to the range it opens, so no line ends
        # on a lone dot; India's four ranges two to a line on a phone, spring's and autumn's; audit 3.5, repair)
        "@media (max-width:860px){#held .br::before{content:\" \\00b7\\00a0\";white-space:normal}"
        "#held .f-dates dd.four .br:nth-of-type(2){display:block}#held .f-dates dd.four .br:nth-of-type(2)::before{content:none}}"
        # 3.4, repair: on a phone the headline keeps 12px over the trip's line and its pause (the y of "Glory" touched
        # the pause's top edge), and the dock starts 12px higher, so the trip's button keeps its place on screen one
        "@media (max-width:600px){#held h1{margin-bottom:12px}"
        "#held .dock{margin-top:max(calc(64px + 52vw - 12px),calc(max(100svh,560px) - 464px))}}"
        "@media (max-width:600px) and (max-height:720px){"
        "#held .dock{margin-top:max(calc(64px + 48vw - 12px),calc(max(100svh,560px) - 444px))}}"
        # 2.3 and 2.9 (known_facts): a price still to come, "Price" over "To follow", in the quiet grey of a note and
        # upright (the italic "Coming soon" looked like a placeholder); a trip with no launch given yet lends the
        # launch's column to "You fly", and its price stays in the price's column, so the price never moves as the
        # places change
        "#held .tbf{display:inline-block;margin-top:.1rem;font:500 .95rem/1.2 var(--font-body);color:var(--gray-light)}"
        "@media (min-width:1201px){#held .trip.no-launch .f-fly{grid-column:span 2}}"
        "@media (min-width:861px) and (max-width:1200px){#held .trip.no-launch .f-from{grid-column:5}}"
        "@media (max-width:860px){#held .tbf{font-size:.85rem}}")


def known_facts(held):
    """A fact still to come is not shown as a fact (audit 22 Dec 2026, 2.3 and 2.9, the round's repair). The sample
    writes the owner's missing facts as "Coming soon" in the fact's own place:

      - a launch nobody has given yet (Kazakhstan, Peru, Panchgani) read "LAUNCH Coming soon", as if the trip were
        about to launch: the column goes, and "You fly" takes its room (the trip carries "no-launch"; site_finish
        keeps the price in its column on a laptop and a tablet);
      - a price still to come (Panchgani) read "FROM Coming soon": it reads "Price" over "To follow", the site's one
        way of saying a price is not set yet ("Price to follow" where it stands alone, as in the trips' bars)."""
    tbd = '<dd><span class="tbd">Coming soon</span></dd>'
    launch = re.compile(r'\s*<div class="f-launch"[^>]*><dt>Launch</dt>' + re.escape(tbd) + r'</div>')
    price = re.compile(r'<div class="f-from"( style="[^"]*")><dt>From<span class="pp">, per pilot</span></dt>' + re.escape(tbd) + r'</div>')
    out = []
    for part in re.split(r'(<article class="trip[^"]*"[^>]*>.*?</article>)', held, flags=re.S):
        if part.startswith('<article class="trip'):
            part, k = launch.subn("", part)
            if k:
                part = part.replace('<article class="trip', '<article class="trip no-launch', 1)
            part = price.sub(r'<div class="f-from"\1><dt>Price</dt><dd><span class="tbf">To follow</span></dd></div>', part)
        out.append(part)
    out = "".join(out)
    if "Coming soon</span></dd>" in out:
        raise SystemExit("v4_home_opening: a trip fact still reads Coming soon in a way known_facts does not know")
    return out


def quarter_months(held):
    """The quarter months on the season's line (January, April, July, October) carry class "q": a phone shows them,
    in three letters, and leaves the others as ticks (audit 3.3). The line's months are locale words at build
    (tools/v4_i18n.py), the class stays."""
    out, n = re.subn(r'<li>((?:J<span class="l">an|A<span class="l">pr|J<span class="l">ul|O<span class="l">ct)</span>)',
                     r'<li class="q">\1', held)
    if n < 4:
        raise SystemExit("v4_home_opening: the season line's months are not where they were (%d quarter months)" % n)
    return out


def hold_on_card(js):
    """The route's own move holds while the trip card is read (audit 3.4, home-21): a mouse resting on the card, or
    the keyboard inside it, stops the line filling, and it fills on from there when they leave. A click on the
    pause sign gives the focus no hold (only keyboard focus holds), so play goes on at once."""
    a = "var going = !paused && !trans && !busy && !drag && onScreen && !document.hidden;"
    anchor = "  /* a click on the line: it fills to the end in a moment, then the next place flies in (paused or not) */\n"
    if js.count(a) != 1 or js.count(anchor) != 1:
        raise SystemExit("v4_home_opening: the route's play-on moved")
    js = js.replace(a, a.replace("!paused && ", "!paused && !holding && "))
    return js.replace(anchor, (
        "  /* the trip card holds the place while it is read: a mouse resting on it, or the keyboard inside it */\n"
        "  var deckEl = held.querySelector('.deck'), hovering = false, keyIn = false, holding = false;\n"
        "  function hold() { holding = hovering || keyIn; kick(); }\n"
        "  if (deckEl) {\n"
        "    deckEl.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse' || e.pointerType === 'pen') { hovering = true; hold(); } });\n"
        "    deckEl.addEventListener('pointerleave', function () { hovering = false; hold(); });\n"
        "    deckEl.addEventListener('focusin', function (e) { try { keyIn = e.target.matches(':focus-visible'); } catch (x) { keyIn = false; } hold(); });\n"
        "    deckEl.addEventListener('focusout', function (e) { if (!deckEl.contains(e.relatedTarget)) { keyIn = false; hold(); } });\n"
        "  }\n") + anchor, 1)


def next_only(js):
    """The places' photographs load one place ahead (audit 3.10, sw-22, home-m2): on an idle moment once a place
    shows, the next one in the season's order (its still and its WebGL textures); any other place loads when it is
    asked for (a name pointed at, a swipe, a key), as it always could. It fetched all five places at once on the
    first idle moment, about 1.2 MB the first screen never shows."""
    swaps = (
        ("if (reduce) { window.addEventListener('load', function () { idle(function () { ORDER.forEach(warm); }); }); return; }",
         "if (reduce) { window.addEventListener('load', function () { idle(ahead); }); return; }"),
        ("if (!g) { idle(function () { ORDER.forEach(warm); }); return; }", "if (!g) { idle(ahead); return; }"),
        ("idle(function () { ORDER.forEach(function (k) { warm(k); g.load(k, function () {}); }); });", "idle(ahead);"),
        ("if (!g.ok) { idle(function () { ORDER.forEach(warm); }); return; }", "if (!g.ok) { idle(ahead); return; }"),
        ("    if (GL) GL.done(to);\n", "    if (GL) GL.done(to);\n    idle(ahead);\n"),
    )
    for a, b in swaps:
        if js.count(a) != 1:
            raise SystemExit("v4_home_opening: the places' warming moved (%r)" % a)
        js = js.replace(a, b)
    anchor = "  function warm(key) {\n"
    if js.count(anchor) != 1:
        raise SystemExit("v4_home_opening: warm() moved")
    return js.replace(anchor, (
        "  /* one place ahead: the next in the season's order, its still and its textures (any other loads when asked for) */\n"
        "  function ahead() {\n"
        "    var k = ORDER[(ORDER.indexOf(active) + 1) % ORDER.length];\n"
        "    warm(k);\n"
        "    if (GL) GL.load(k, function () {});\n"
        "  }\n") + anchor, 1)


def first_frame(css):
    """The opening's first frame is already the mountain (audit 3.10): a 40px copy of India's photograph, blurred,
    inline under it, in the same grade and place, until the photograph itself arrives."""
    from PIL import Image, ImageFilter
    import base64
    import io
    im = Image.open(os.path.join(IMG, "india-ground.webp")).convert("RGB")
    small = im.resize((40, round(40 * im.height / im.width)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.6))
    buf = io.BytesIO()
    small.save(buf, "WEBP", quality=50, method=6)
    uri = "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")
    return css + ('#held .scene[data-dest="india"] .ground::before{content:"";position:absolute;inset:0;z-index:-1;'
                  'background:url(%s) var(--gx) var(--gy)/cover no-repeat;filter:saturate(.95) brightness(var(--dim))}' % uri)


def px(v):
    return "%gpx" % round(v, 1)


def ground_copies():
    """Each place's photograph in smaller copies, 800, 1280 and 1920px wide where the photograph is wider (audit 22 Dec
    2026, 3.10, rounds 2 to 4 repair: every screen fetched the 1,600px India photograph, 351 KB, phones included), as
    <stem>-<width>.webp in img/opening/, made from the sample's own file (its JPEG where it has one, so a WebP is not
    encoded twice). A copy that exists at its size is left alone, so a second run writes nothing; a photograph that
    changes shape gets new copies (delete the copies to remake them after a same-size change).
    Returns {photograph's WebP name: [(width, copy name)]}, narrowest first."""
    from PIL import Image
    out = {}
    for f in sorted(os.listdir(SRC)):
        m = re.match(r"(.+-ground)\.webp$", f)
        if not m:
            continue
        stem = m.group(1)
        best = stem + ".jpg" if os.path.exists(os.path.join(SRC, stem + ".jpg")) else f
        with Image.open(os.path.join(SRC, best)) as im:
            im = im.convert("RGB")
            for w in COPY_W:
                # never larger than the photograph, nor one no screen would take (ground_tiers: Panchgani's wide
                # photograph is drawn at least 1,111px wide, so it has no 800)
                if w >= im.width or STAGE_MIN[0] * im.width / im.height > w * SLACK:
                    continue
                h = round(im.height * w / im.width)
                name, ok = "%s-%d.webp" % (stem, w), False
                p = os.path.join(IMG, name)
                if os.path.exists(p):
                    with Image.open(p) as c:
                        ok = c.size == (w, h)
                if not ok:
                    im.resize((w, h), Image.LANCZOS).save(p, "WEBP", quality=COPY_Q, method=6)
                out.setdefault(f, []).append((w, name))
    return out


def ground_tiers(name):
    """Which copy of a place's photograph a screen takes: [((max width, max height), copy name)], narrowest first, each
    screen box inside the next (the rest take the photograph itself). The photograph covers the opening's stage, the
    width of the screen and its height (at least 560px tall up to 860px wide, 680px wider), so it is drawn
    max(width, height x its shape) wide; a copy serves while that is at most 15% wider than the copy (India's 1280
    copy drawn 1,440px wide is hard to tell from the photograph: 34.7 dB). The copies count the screen's CSS pixels,
    not its device pixels: the photograph lies under the dim, the mist and the words, and a laptop's sharp screen has
    always had the 1,600px photograph on a 2,880px canvas. On a phone held upright that is the 1280 copy (the 1,600px
    file was drawn about 1,270px wide there), a phone on its side the 800, a laptop up to 1,472 by 981px the 1280, a
    wider screen the photograph, or Kenya's 1920.
    tools/v4_departures_next.py gives Every Departure's cards the same copies, so a place's photograph comes once."""
    from PIL import Image
    with Image.open(os.path.join(IMG, name)) as im:
        a = im.width / im.height
    stem = name[:-len(".webp")]
    ws = sorted(int(m.group(1)) for m in (re.match(re.escape(stem) + r"-(\d+)\.webp$", f) for f in os.listdir(IMG)) if m)
    out = []
    for w in ws:
        mw, mh = w * SLACK, w * SLACK / a
        if STAGE_MIN[0] * a > mw:          # even the phone's shortest stage draws it wider: this copy never serves
            continue
        if STAGE_MIN[1] * a > mw:          # the wider layout's stage would: phones and tablets only
            mw = min(mw, PHONE_MAX)
        box = (round(mw, 1), round(mh, 1))
        if out and (box[0] < out[-1][0][0] or box[1] < out[-1][0][1]):
            raise SystemExit("v4_home_opening: %s: a copy's screens are not inside the next one's" % name)
        out.append((box, "%s-%d.webp" % (stem, w)))
    return out


def tier_media(box):
    return "(max-width: %s) and (max-height: %s)" % (px(box[0]), px(box[1]))


def ground_sources(name, path, attr="srcset"):
    """A place's photograph's copies as <source>s, narrowest first, for a <picture> before its own file (path: the
    folder as the page writes it; attr: data-v4-srcset for a picture that waits)."""
    return "".join('<source media="%s" %s="%s%s" type="image/webp">' % (tier_media(box), attr, path, c)
                   for box, c in ground_tiers(name))


def ground_pictures(held):
    """Every place's photograph in the opening as a <picture>: its copies (ground_sources), then the WebP and JPEG it had,
    so the browser fetches one file, the one its screen takes. The script draws the same file (groundOf)."""
    def one(m):
        inner = m.group(2)
        f = re.search(r'(?:src|srcset)="img/opening/([\w.-]+-ground)\.(?:webp|jpg)"', inner)
        tags = ground_sources(f.group(1) + ".webp", "img/opening/") if f else ""
        if not tags:
            return m.group(0)
        inner = "<picture>" + tags + inner[len("<picture>"):] if inner.startswith("<picture>") else "<picture>" + tags + inner + "</picture>"
        return m.group(1) + inner + m.group(3)
    out, n = re.subn(r'(<div class="layer ground" aria-hidden="true">)(.*?)(</div>)', one, held)
    if n != 5:
        raise SystemExit("v4_home_opening: %d photographs in the opening, not 5" % n)
    return out


def ground_preloads(name):
    """The opening place's photograph fetched first, as before, but the copy the screen takes (ground_tiers): one
    preload per file, each for the screens that take it and no other, so a screen preloads one. (Not imagesrcset: a
    width-described set is taken at the screen's device pixels, so a phone would preload the largest, and the
    switch-over, tools/v2_switch.py, rewrites href and srcset but not imagesrcset.)"""
    def link(f, media):
        return ('<link rel="preload" as="image" href="img/opening/%s" type="image/webp" media="%s" fetchpriority="high">'
                % (f, media))
    out, prev = [], None
    for box, f in ground_tiers(name):
        if prev is None:
            media = tier_media(box)
        else:            # inside this box and outside the one before
            media = ("(min-width: %s) and (max-width: %s) and (max-height: %s), (max-width: %s) and (min-height: %s) and"
                     " (max-height: %s)" % (px(prev[0] + .1), px(box[0]), px(box[1]), px(box[0]), px(prev[1] + .1),
                                            px(box[1])))
        out.append(link(f, media))
        prev = box
    out.append(link(name, "(min-width: %s), (min-height: %s)" % (px(prev[0] + .1), px(prev[1] + .1)) if prev else "all"))
    return "".join(out)


def ground_loader(js):
    """The script draws the copy of a place's photograph the page fetched (ground_pictures): the file the browser chose
    for the place's <img>, or, before it has chosen (a place not yet shown), the first of its sources whose media the
    screen matches, as the browser would; the folder only before a bare name (the copies' paths carry theirs)."""
    a = "var list = [d.ground, "
    b = "function img(src) {"
    if js.count(a) != 1 or js.count(b) != 1:
        raise SystemExit("v4_home_opening: the script's photo loader moved")
    js = js.replace(a, "var list = [groundOf(key), ")
    return js.replace(b, "function groundOf(key) {\n"
                      "      var g = scenes[key] && scenes[key].querySelector('.ground'), im = g && g.querySelector('img');\n"
                      "      if (im && im.currentSrc) return im.currentSrc;\n"
                      "      var s = g ? g.querySelectorAll('source[media]') : [];\n"
                      "      for (var i = 0; i < s.length; i++) if (matchMedia(s[i].media).matches) return s[i].getAttribute('srcset');\n"
                      "      return DESTS[key].ground;\n"
                      "    }\n    " + b)


def page_edge(js):
    """The place's giant name fits between the page's two edges (audit of 22 Dec 2026, rounds 2 to 4 repair:
    KAZAKHSTAN ran 18px past a 390px phone and 28px past an 820px tablet, its N cut; Panchgani, sized as Kazakhstan,
    with it). The sample sizes the name to its own gutter, 16px on a phone and 5vw up to 72px wider; on the home page
    the name stands on the page's edge (site_edge: 24px on a phone, 41px on a tablet, 70 to 72px wider), so the script
    reads that edge where the page lays it out, at the dock's left, and sizes the name to the room between the two."""
    a = "  function gutter() { return mobile ? 16 : Math.max(16, Math.min(72, W * 0.05)); }"
    if js.count(a) != 1:
        raise SystemExit("v4_home_opening: the script's gutter moved")
    return js.replace(a, "  function gutter() { var dk = held.querySelector('.dock'), l = dk ? dk.getBoundingClientRect().left : 0;"
                         " return l > 0 ? l : mobile ? 16 : Math.max(16, Math.min(72, W * 0.05)); }")


def rename_html_classes(js):
    return re.sub(r"(classList\.(?:add|remove|toggle|contains)\(')(%s)(')" % "|".join(re.escape(c) for c in HTML_CLASSES),
                  r"\1op-\2\3", js)


def main():
    src = open(os.path.join(SRC, "index.html"), encoding="utf-8").read()
    head_js = re.search(r"<script>\n(/\* One arrival.*?)</script>", src, re.S).group(1)
    css = re.search(r"<style>\n(.*?)</style>", src, re.S).group(1)
    root = re.search(r":root\{(.*?)\}", css, re.S).group(1)
    held = re.search(r'(<header class="held" id="held">.*?</header>)', src, re.S).group(1)
    main_js = re.search(r"<script>\n(\(function \(\) \{.*?)</script>\n</body>", src, re.S).group(1)

    # the photo layers
    os.makedirs(IMG, exist_ok=True)
    names = sorted(f for f in os.listdir(SRC) if f.endswith(MEDIA) and f != "atlas-logo-white.png")
    for f in names:
        a, b = os.path.join(SRC, f), os.path.join(IMG, f)
        if not os.path.exists(b) or open(a, "rb").read() != open(b, "rb").read():
            shutil.copyfile(a, b)
    copies = [c for cs in ground_copies().values() for _, c in cs]
    for f in os.listdir(IMG):
        if f not in names and f not in copies:
            os.remove(os.path.join(IMG, f))

    # the markup: the home page's own links and photo paths
    held = held.replace('href="../../', 'href="')
    held = re.sub(r'((?:src|srcset)=")([\w.-]+\.(?:webp|jpg|png))"', r'\1img/opening/\2"', held)
    held = ground_pictures(held)
    held = held.replace('<a href="#listen" class="btn-lines">', '<a href="#listen" class="btn-lines" data-hover>')
    # the site styles every .kicker outside its heroes in grey; the opening's stays its own
    held = held.replace('class="kicker"', 'class="op-kicker"')
    held = quarter_months(held)
    held = known_facts(held)
    # a place not showing fetches nothing of its own until it is warmed (audit 3.10): Kenya's shadow copy of its wing
    # was the one picture of a hidden place without loading="lazy", so it came with every visit
    held = re.sub(r'(<div class="layer shadow" aria-hidden="true"><img (?![^>]*loading=)(?![^>]*fetchpriority)[^>]*?)(>)',
                  lambda m: m.group(1) + ' loading="lazy"' + m.group(2) if 'india-' not in m.group(1) else m.group(0), held)

    # the styles, fenced to the opening; its tokens on #held so the site's own stay as they are. Its own spacing scale
    # goes (audit 22 Dec 2026, 10.7: one set of spacing tokens): it spaces with the site's --sp-1 to --sp-3, which are
    # its own values, and its one step the site lacks, 2.5rem, is the site's --sp-4 and --sp-1 together, the same space
    root = re.sub(r"--sp-\d\s*:\s*[^;]+;\s*", "", root)
    tokens = "#held{%s}" % re.sub(r"\s*\n\s*", "", root.strip())
    base = ("#held,#held *{box-sizing:border-box}#held{color:var(--white);font-family:var(--font-body);-webkit-font-smoothing:antialiased}"
            "#held a{color:inherit;text-decoration:none}#held img{display:block;max-width:none}#held button{font:inherit;color:inherit}"
            "#held h1,#held h2,#held p,#held dl,#held dd,#held fieldset{margin:0}#held fieldset{border:0;padding:0;min-width:0}"
            # the site's solid button is an orange box slanted 10 degrees; the opening's slants only its colour, 8 degrees
            "#held .btn-solid,#held .btn-solid:hover{transform:none;background:none}"
            # the site's header lies over the photograph, as in the sample (it pins as the page scrolls, as everywhere)
            ".page-wrap:has(>#v4-main>#held)>nav:not(.v2-nav-pinned){position:absolute;top:0;left:0;right:0;z-index:40}")
    scoped = first_frame(site_finish(site_buttons(site_edge(tokens + base + scope_css(strip_comments(css)).replace("#held .kicker", "#held .op-kicker")))))
    if "var(--sp-5)" in scoped:
        raise SystemExit("v4_home_opening: the opening uses a 4rem step the site's scale does not have")
    scoped = scoped.replace("var(--sp-4)", "calc(var(--sp-4) + var(--sp-1))")

    # the script: photo paths under img/opening/, its classes on <html> renamed
    js = ground_loader(page_edge(next_only(hold_on_card(rename_html_classes(main_js)))))
    if "(function () {\n  'use strict';" not in js:
        raise SystemExit("v4_home_opening: the script's start changed")
    # the folder from the page's own photo, whose src the switch-over rewrites (live: assets/v4/img/opening/);
    # a fixed 'img/opening/' 404'd on the live home (27 Oct)
    js = js.replace("'use strict';", "'use strict';\n  var OP = (function () { var i = document.querySelector('#held img[src*=\"opening/\"]');"
                    " return i ? i.getAttribute('src').replace(/[^\\/]*$/, '') : 'img/opening/'; })();", 1)
    for a, b in (("i.src = src;", "i.src = (/\\//.test(src) ? '' : OP) + src;"), ("so.src = s;", "so.src = OP + s;")):
        if js.count(a) != 1:
            raise SystemExit("v4_home_opening: the script's loader changed (%r)" % a)
        js = js.replace(a, b)
    js = js.replace("'f-arrived'", "'v4-op-arrived'")
    # the shader's own grain goes (owner, 28 Oct 2026, the grain rework: no grain on the home opening; v2.css GRAIN
    # keeps it only in the reading light behind long text)
    if ".045;'" not in js:
        raise SystemExit("v4_home_opening: the shader grain line moved")
    js = js.replace("-.5)*.045;'", "-.5)*0.;'", 1)
    head = rename_html_classes(head_js).replace("'f-arrived'", "'v4-op-arrived'")

    page = open(PAGE, encoding="utf-8").read()
    block = MARK[0] + "\n" + held + "\n" + MARK[1]
    if MARK[0] in page:
        page = re.sub(re.escape(MARK[0]) + r".*?" + re.escape(MARK[1]), lambda m: block, page, flags=re.S)
    else:
        m = re.search(r'(<div class="flightline" aria-hidden="true"><i></i></div>\n)?<header class="kit-hero v2-home-hero">.*?</header>', page, re.S)
        if not m:
            raise SystemExit("v4_home_opening: the home page's hero is not where it was")
        page = page[:m.start()] + block + page[m.end():]
    # the place that opens is India (since 14 Dec): its photograph and its wing are what the first screen waits for
    # (the wing is the largest paint), so they are fetched first; Kenya's photograph was preloaded and not shown
    # (its photograph the copy the screen takes, ground_preloads: audit 3.10, rounds 2 to 4 repair)
    headblock = (HEAD[0] + ground_preloads("india-ground.webp") +
                 '<link rel="preload" as="image" href="img/opening/india-wing.webp" type="image/webp" fetchpriority="high">'
                 "<script>" + head + "</script><style>" + scoped + "</style>" + HEAD[1])
    if HEAD[0] in page:
        page = re.sub(re.escape(HEAD[0]) + r".*?" + re.escape(HEAD[1]), lambda m: headblock, page, flags=re.S)
    else:
        page = page.replace("</head>", headblock + "\n</head>", 1)
    tail = TAIL[0] + "<script>\n" + js + "</script>" + TAIL[1]
    if TAIL[0] in page:
        page = re.sub(re.escape(TAIL[0]) + r".*?" + re.escape(TAIL[1]), lambda m: tail, page, flags=re.S)
    else:
        page = page.replace("</body>", tail + "\n</body>", 1)
    open(PAGE, "w", encoding="utf-8").write(page)
    print("v4 home opening: %d photo layers in img/opening/, the opening in index.html" % len(names))


if __name__ == "__main__":
    main()
