#!/usr/bin/env python3
"""
The awwwards-direction polish (owner, 20 Oct 2026): what the record page did
best, kept where it makes a page richer and never by taking motion away (the
owner turned down a pass that stilled the home page). One page at a time, each
page's own look in one <style> between <!--v4p:polish--> and <!--/v4p:polish-->
right before <!-- site-schema -->, so v2.css and every other page are as they
were. Rewritten whole each run, so the pass is idempotent.

  - podcast: the opening's three figures (100,000+ streams, 136 countries
    reached, 80+ expert insights) are solid in the display face, large and
    tabular, instead of thin outlined numerals; their labels in quiet small
    capitals. Every word and number is the page's own.
  - podcast, scroll (owner, 20 Oct 2026: "push it to the page directly"):
    three moments driven by the scroll alone, eased, nothing taken away:
    the guest names behind the opening slide sideways in rows, alternate
    rows the other way and each row at its own pace, as the opening scrolls
    away; the pull quote lights up word by word, dim to white in reading
    order, as it crosses the screen; and the globe turns with the scroll
    while it is in view, at most 6 degrees a frame so a jump to it does not
    spin it round (its own spin, drag, zoom and pins as before). The
    globe is the live globe.js, untouched: the page's own loader calls
    window.v4BeforeGlobe just before it loads globe.js, which notes the first
    orthographic projection the globe makes, and the scroll turns that; the
    globe's own spin draws it. With reduced motion or without JavaScript the
    page is as it was.
  - library (owner's roadmap, step 2, 20 Oct 2026): the opening's chart
    arrives once and settles (the bars grow from the baseline, the dots
    settle on them, then the longest episode's marker and its guide draw)
    and drifts up more slowly than the page as the opening scrolls away
    (never further than the room under it in the opening, so it never runs
    over the next section; fixed 21 Oct after the review found it did on a
    phone); on
    a desktop the series tiles lean towards the mouse in 3D with a soft light
    where it is, and glide back level. The tiles' drawings draw themselves in
    as before (v2-immersive.js). Reduced motion: the page as it was. Arriving
    with a series in the address, the page stays unseen for the instant it
    takes v2-library.js to open it on the list (at most 1.2 s). With a
    series chosen the list opens on the series' introduction (v2-library.js):
    its drawing, category, name, its question and knowledge base page (read
    here from the knowledge base page into window.V4_SX) and its figures.
  - knowledge base (roadmap step 3): on the hub, the climb in the opening
    keeps its route, dimmer, and a bright trace climbs it with the scroll with
    a glider at its tip, from 600 m to 4,000 m as the opening scrolls away;
    each level's big outlined number fills in orange while that level is in
    the middle of the screen; each level's row of episodes glides in from the
    side as it comes into view (on a phone it fades in, so the page never
    widens). On the 18 category pages: the opening's
    drawing drifts slower than the page and, on a desktop, leans towards the
    mouse; the questions glide open and closed, their answer fading up.
    Reduced motion: the pages as they were.
    And the look (owner, 20 Oct 2026, from a side-by-side preview): on the
    hub each level's number is solid white and larger with its altitude in
    orange, its series are larger panels with the question in readable grey,
    and its episodes are pictures with their titles under them, the pictures
    grey and dimmed as before until the pointer is on one; on the category
    pages the opening's drawing is larger behind a larger title on a wide
    screen (a drawing with its own words in it keeps its size, so they never
    meet the page's); on a tablet, where drawings ran under the opening's
    words before this pass too, the drawing draws smaller towards the right,
    clear of them; and the
    questions have more room, larger type and an answer column clear of the
    open question's orange edge; each answer is as large as its question
    (owner: small answers were hard to read), its sources at body size; the
    note under the questions' heading at body size and, on the hub, the
    episode titles at 16 px (reading text, from the owner's preview: the
    series' questions stay as they were).
  - topics (owner, 20 Oct 2026, from a preview: "the bigger picture will
    overlap with text so adjust accordingly"): on the 50 topic pages each
    episode's picture is larger in its own column, so it never meets the
    words (narrower on a narrow card; on a phone above the words, full
    width), grey and dimmed until the pointer is on the card (on a touch
    screen, while the card is mid-screen); the descriptions at 16 px and the
    titles a step larger. Sorting (the live tags-sort.js) glides each card on
    screen from its old place to its new one. On the Topics page the topics
    rise in a row at a time as they come into view, each trend line drawing
    left to right after its topic; the pointer on a topic makes its line glow
    and draw again; and the topic search glides the topics left to their new
    places instead of the grid jumping. Reduced motion: no motion, the look
    kept.
  - From the 21 Oct review of every page type (owner: "complete all"): on the
    podcast, the live feed's failure line (rss-feed.js, which promises an
    archive below that is not there) says so and points to the library; on
    home, a soft dark shadow behind the small orange line over the footage,
    so it reads on snow; on the topic pages, the phone chart's words at
    reading size; corrections in the text of every page that has them (an
    episode description that lost its maker's name, from its own title;
    Kenya's "It's"; topic pages that promised a full transcript for every
    conversation, now giving their own count); and About's India card takes
    a photograph not used elsewhere on the site (owner: no photograph
    twice).
  - About (owner, 21 Oct 2026, from side-by-side previews): the opening's
    figures (500+, 4, 10+) large and solid, counting up once (the real
    figure kept for screen readers and at the end, the width held so nothing
    moves); the origin story flies as on the live about.html: its drawing
    (read from the live page each run) across the page under the story's
    words, flown once as it comes into view, each step (the v4 page's own
    three) arriving as the line reaches it, at 16 px; the promises' words at
    16 px; Navigate, Aviate, Communicate as giant rows of pure type, each
    filling white from an outline as it reaches the middle of the screen;
    the trips lean towards the mouse with a soft light, as the library's
    tiles. The photo already comes closer with the scroll (v2.css).
  - Mission: On this page follows the reading (the section being read lit
    and marked current, the ones read marked, the line beside the list
    filling orange down to the reader); the verse's translation lights word
    by word as it crosses the screen, as the podcast's pull quote; the photo
    at the top comes closer as the page scrolls, its own slow drift kept.
    Reduced motion: no motion (On this page still follows the reading).

    python3 tools/v4_polish.py            # every page done so far

It runs in tools/v4_build.py after v4_ux.
"""
import os
import re

POD_JS = r"""(function () {
  /* the live feed (rss-feed.js, never edited) says on failure that "the saved archive is below instead", and
     nothing is below it: on v4 the line says so and points to the library, where every episode is */
  function fix() {
    var st = document.getElementById('liveFeedStatus');
    if (!st || !/saved archive is below/.test(st.textContent)) return;
    st.innerHTML = 'Could not reach the live feed right now. Every episode is in the <a href="library.html">library</a>.';
  }
  function watch() {
    var st = document.getElementById('liveFeedStatus'); if (!st) return;
    fix(); if (window.MutationObserver) new MutationObserver(fix).observe(st, { childList: true, characterData: true, subtree: true });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', watch); else watch();
})();
(function () {
  if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var proj = null;
  window.v4BeforeGlobe = function () {
    var d3 = window.d3; if (!d3 || !d3.geoOrthographic || d3.geoOrthographic.v4) return;
    var orig = d3.geoOrthographic;
    d3.geoOrthographic = function () { var p = orig.apply(this, arguments); if (!proj) proj = p; return p; };
    d3.geoOrthographic.v4 = 1;
  };
  function ready(f) { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', f); else f(); }
  ready(function () {
    var html = document.documentElement;
    /* the pull quote, a word at a time */
    var q = document.querySelector('.v2-pull p'), words = [];
    if (q && !q.querySelector('.v4w')) {
      var parts = q.textContent.split(/\s+/).filter(Boolean);
      q.textContent = '';
      parts.forEach(function (w, i) {
        var sp = document.createElement('span'); sp.className = 'v4w'; sp.textContent = w;
        q.appendChild(sp); if (i < parts.length - 1) q.appendChild(document.createTextNode(' '));
        words.push(sp);
      });
      html.classList.add('v4-scrub');
    }
    /* the guest names, in rows */
    var vp = document.querySelector('.v4-voices p'), names = vp ? [].slice.call(vp.children) : [], rowOf = [];
    function rows() {
      var tops = [];
      names.forEach(function (n) { var t = n.offsetTop; if (tops.indexOf(t) < 0) tops.push(t); });
      tops.sort(function (a, b) { return a - b; });
      rowOf = names.map(function (n) { return tops.indexOf(n.offsetTop); });
    }
    if (names.length) { html.classList.add('v4-rows'); rows(); }
    /* on a wide screen the wall is masked off behind the opening's words (src/v2.css): only names in its open right-hand
       part light up, in turn, about nine of them, so the sequence never pauses on a hidden name (audit 22 Dec 2026, 1.11) */
    function relight() {
      if (!names.length || !(window.matchMedia && window.matchMedia('(min-width: 1000px)').matches)) return;
      var wall = vp.parentNode, W = wall.clientWidth || 1, open = [];
      names.forEach(function (n) { n.classList.remove('is-lit'); n.style.removeProperty('--n'); if (n.offsetLeft / W >= .66) open.push(n); });
      var step = Math.max(1, Math.round(open.length / 9)), j = 0;
      for (var k = Math.min(1, open.length - 1); k < open.length; k += step) { open[k].classList.add('is-lit'); open[k].style.setProperty('--n', j++); }
      wall.style.setProperty('--lit', Math.max(1, j));
    }
    relight();
    var hero = document.querySelector('.v4-voices-hero'), map = document.getElementById('map');
    var lastY = window.scrollY, lit = -1, raf = 0;
    function tick() {
      raf = 0;
      var vh = window.innerHeight, y = window.scrollY;
      if (hero && names.length) {
        var hb = hero.getBoundingClientRect();
        if (hb.bottom > 0) {
          var p = Math.min(1, Math.max(0, -hb.top / Math.max(1, hb.height)));
          for (var i = 0; i < names.length; i++) {
            var r = rowOf[i], dir = r % 2 ? 1 : -1, sp = 130 + (r % 3) * 90;
            names[i].style.transform = 'translate3d(' + (dir * p * sp).toFixed(1) + 'px,0,0)';
          }
        }
      }
      if (words.length) {
        var qb = q.getBoundingClientRect();
        var t = Math.min(1, Math.max(0, (vh * 0.86 - qb.top) / (qb.height + vh * 0.36)));
        var n = Math.round(t * words.length);
        if (n !== lit) { for (var j = 0; j < words.length; j++) words[j].classList.toggle('on', j < n); lit = n; }
      }
      if (proj && map && !document.body.classList.contains('kb-modal-open')) {
        var mb = map.getBoundingClientRect();
        if (mb.bottom > 0 && mb.top < vh) { var rr = proj.rotate(), turn = Math.max(-6, Math.min(6, (y - lastY) * 0.09)); proj.rotate([rr[0] - turn, rr[1], rr[2] || 0]); }
      }
      lastY = y;
    }
    window.addEventListener('scroll', function () { if (!raf) raf = requestAnimationFrame(tick); }, { passive: true });
    window.addEventListener('resize', function () { if (names.length) { rows(); relight(); } if (!raf) raf = requestAnimationFrame(tick); });
    tick();
  });
})();"""

POD_LOADER = ('      s.src = SRC[i]; s.onload = s.onerror = function () { next(i + 1); };\n',
              '      s.src = SRC[i]; s.onload = s.onerror = function () {\n'
              '        if (/globe\\.js$/.test(SRC[i + 1] || "") && window.v4BeforeGlobe) window.v4BeforeGlobe();   // v4p: the scroll turns the globe\n'
              '        next(i + 1);\n'
              '      };\n')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V4 = os.path.join(ROOT, "prototypes", "v4")

LIB_JS = r"""(function () {
  /* arriving with a series (or #all) in the address: the page stays unseen for the moment it takes
     v2-library.js to put the list in view, so it opens on the list rather than flashing the top first;
     v2-library.js lifts this, and so does a timer, so the page can never stay unseen */
  if (/(?:^|[#&])s=|^#all$/.test(location.hash)) {
    var h0 = document.documentElement; h0.classList.add('v4-land');
    setTimeout(function () { h0.classList.remove('v4-land'); }, 1200);
  }
  if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var html = document.documentElement;
  html.classList.add('v4-grow');
  function ready(f) { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', f); else f(); }
  ready(function () {
    /* the chart drifts up more slowly than the page as the opening scrolls away, never further than the room
       left under it in the opening, so it never runs over the next section's heading (on a phone that room is
       small and the chart barely moves) */
    var chart = document.querySelector('.dk-tg-library'), box = chart && (chart.closest('header, section') || chart.parentNode);
    var raf = 0, cur = 0, room = 0;
    function measure() {
      if (!chart) return;
      room = Math.max(0, box.getBoundingClientRect().bottom - (chart.getBoundingClientRect().bottom - cur) - 8);
    }
    function tick() {
      raf = 0; if (!chart) return;
      cur = Math.min(Math.min(window.scrollY, window.innerHeight) * 0.22, room);
      chart.style.transform = 'translate3d(0,' + cur.toFixed(1) + 'px,0)';
    }
    measure();
    window.addEventListener('load', function () { measure(); tick(); });
    window.addEventListener('resize', function () { measure(); if (!raf) raf = requestAnimationFrame(tick); });
    window.addEventListener('scroll', function () { if (!raf) raf = requestAnimationFrame(tick); }, { passive: true });
    /* the series tiles lean towards the mouse, with a soft light on them */
    if (!(window.matchMedia && matchMedia('(hover: hover) and (pointer: fine)').matches)) return;
    html.classList.add('v4-tilt');
    document.addEventListener('pointermove', function (e) {
      if (e.pointerType !== 'mouse') return;
      var t = e.target.closest && e.target.closest('.v2-tiles .tile'); if (!t) return;
      var s = t.querySelector('.shot'); if (!s) return;
      var r = s.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
      if (x < 0 || x > 1 || y < 0 || y > 1) return;
      s.style.setProperty('--ry', ((x - 0.5) * 10).toFixed(2) + 'deg');
      s.style.setProperty('--rx', ((0.5 - y) * 8).toFixed(2) + 'deg');
      s.style.setProperty('--mx', (x * 100).toFixed(1) + '%');
      s.style.setProperty('--my', (y * 100).toFixed(1) + '%');
    }, { passive: true });
    document.addEventListener('pointerout', function (e) {
      var t = e.target.closest && e.target.closest('.v2-tiles .tile');
      if (!t || (e.relatedTarget && t.contains(e.relatedTarget))) return;
      var s = t.querySelector('.shot'); if (s) { s.style.removeProperty('--rx'); s.style.removeProperty('--ry'); }
    });
  });
})();"""

KB_HUB_CSS = (
    # visual (owner, 20 Oct 2026: "go ahead with all", the pictures lit only on hover)
    # the level numbers solid and larger, the altitude beside them in orange
    "html body .clb-idx{color:var(--white);-webkit-text-stroke:0;font-size:clamp(3rem,7vw,5.5rem)}"
    "html body .clb-alt b{color:var(--orange);font-weight:700;font-size:clamp(1.05rem,1.9vw,1.35rem)}"
    # the series panels: larger, the series in white, its question readable under it
    "html body .clb-topics{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr));gap:.8rem}"
    "html body .clb-topics .clb-topic{position:relative;z-index:1;display:grid;grid-template-columns:minmax(0,1fr) auto;align-content:start;"
    "gap:.55rem 1rem;min-height:6.5rem;padding:1.15rem 1.3rem;border-radius:10px;border:1px solid var(--line);background:var(--card);"
    "font-family:var(--font-display);font-weight:600;font-size:1.05rem;color:var(--white)}"
    "html body .clb-topics .clb-topic:hover{border-color:var(--live)}"
    "html body .clb-topics .clb-topic b{font-size:1rem}"
    "html body .clb-topics .clb-topic .v4-q{font-family:var(--font-body);font-weight:400;font-size:.95rem;line-height:1.45;color:var(--gray-light)}"
    # the episodes: a picture with its title under it; the picture keeps its grey until the pointer is on it
    "html body .clb-strip{grid-auto-columns:minmax(200px,1fr);gap:1rem}"
    "html body .clb-strip:has(> .clb-face:only-child){grid-auto-columns:minmax(200px,260px)}"
    "html body .clb-face{aspect-ratio:auto;overflow:visible;background:none;border:0;border-radius:0}"
    "html body .clb-face img{aspect-ratio:16/9;height:auto;border-radius:8px;border:1px solid var(--edge)}"
    "html body .clb-face:hover img{transform:none}"
    "html body .clb-face .clb-face-t{position:static;background:none;border:0;padding:.65rem .1rem 0;font-size:1rem;line-height:1.35;"
    "color:var(--gray-light);display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;transition:color .3s var(--ease)}"
    "html body .clb-face:is(:hover,:focus-visible) .clb-face-t{color:var(--white)}"
    "@media (max-width:760px){html body .clb-strip{grid-auto-columns:minmax(180px,64vw)}}"
    # the trace: the route stays, dimmer; a bright copy climbs it with the scroll, a glider at its tip
    "html.v4-kbm .v4-climb-line{opacity:.32}"
    "html.v4-kbm .v4-climb .v4p-trace{fill:none;stroke:var(--orange);stroke-width:2;stroke-linecap:round;stroke-linejoin:round}"
    "html.v4-kbm .v4-climb .v4p-glider{fill:var(--orange);filter:drop-shadow(0 0 6px rgba(255,117,23,.8))}"
    # the level numbers: an outline until their level is in the middle of the screen, then filled in orange
    "html.v4-kbm .clb-idx{transition:color .6s var(--ease),-webkit-text-stroke-color .6s var(--ease)}"
    "html.v4-kbm .clb-station.v4p-on .clb-idx{color:var(--orange);-webkit-text-stroke-color:var(--orange)}"
    # the episode rows glide in from the side as they come into view
    "html.v4-kbm .clb-strip{transition:transform .9s var(--ease),opacity .9s var(--ease)}"
    "html.v4-kbm .clb-strip:not(.v4p-in){opacity:0}"
    "@media (min-width:900px){html.v4-kbm .clb-strip:not(.v4p-in){transform:translateX(48px)}}"
)
KB_HUB_JS = r"""(function () {
  if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  if (!('IntersectionObserver' in window)) return;
  var html = document.documentElement; html.classList.add('v4-kbm');
  function ready(f) { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', f); else f(); }
  ready(function () {
    var NS = 'http://www.w3.org/2000/svg';
    var line = document.querySelector('.v4-climb .v4-climb-line'), hero = document.querySelector('.clb-hero'), trace = null, glider = null, L = 0;
    if (line && line.getTotalLength) {
      L = line.getTotalLength();
      trace = document.createElementNS(NS, 'path'); trace.setAttribute('d', line.getAttribute('d')); trace.setAttribute('class', 'v4p-trace');
      trace.style.strokeDasharray = L; line.parentNode.insertBefore(trace, line.nextSibling);
      glider = document.createElementNS(NS, 'circle'); glider.setAttribute('r', '5'); glider.setAttribute('class', 'v4p-glider');
      line.parentNode.insertBefore(glider, trace.nextSibling);
    }
    var raf = 0;
    function tick() {
      raf = 0; if (!trace || !hero) return;
      var p = Math.min(1, Math.max(0, window.scrollY / Math.max(1, hero.offsetHeight * 0.85)));
      p = 0.04 + p * 0.96;
      trace.style.strokeDashoffset = (L * (1 - p)).toFixed(1);
      var pt = line.getPointAtLength(L * p); glider.setAttribute('cx', pt.x.toFixed(1)); glider.setAttribute('cy', pt.y.toFixed(1));
    }
    window.addEventListener('scroll', function () { if (!raf) raf = requestAnimationFrame(tick); }, { passive: true });
    tick();
    var mid = new IntersectionObserver(function (es) { es.forEach(function (e) { e.target.classList.toggle('v4p-on', e.isIntersecting); }); },
      { rootMargin: '-42% 0px -42% 0px' });
    document.querySelectorAll('.clb-station').forEach(function (st) { mid.observe(st); });
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('v4p-in'); io.unobserve(e.target); } }); },
      { rootMargin: '0px 0px -12% 0px' });
    document.querySelectorAll('.clb-strip').forEach(function (st) { io.observe(st); });
  });
})();"""

KB_CAT_CSS = (
    # visual: the opening more like a poster, the drawing larger behind a larger title
    "html body .k-hero{overflow:hidden}"
    "@media (min-width:1200px){html body .k-hero-media:not(:has(text)){transform:scale(1.28);transform-origin:88% 50%}"
    "html body .k-hero-copy h1{font-size:clamp(2.6rem,4.6vw,4.4rem);max-width:15ch}}"
    # on a tablet the drawing ran under the opening's words (it did before this pass too): it draws smaller,
    # towards the right, clear of them
    "@media (min-width:761px) and (max-width:1199px){html body .k-hero-media{transform:scale(.72);transform-origin:100% 50%}}"
    "@media (min-width:1200px) and (max-width:1439px){html body .k-hero-media:has(text){transform:scale(.86);transform-origin:100% 50%}}"
    # the questions: more room, larger questions, a readable answer clear of the open question's orange edge
    "html body .faq-r summary{padding:1.35rem 0;font-size:clamp(1.08rem,1.5vw,1.3rem);line-height:1.35}"
    "html body .faq-r details[open]{padding-left:1.5rem;margin-left:-1.625rem}"
    # the answer larger than the page's body (owner, 20 Oct 2026: small answers were hard to read), its colour,
    # weight and face kept; about 1.1rem, a step under its question (audit 22 Dec 2026, 8.6: at the question's
    # size a long answer read as a second heading); the sources under it at the page's body size
    "html body[data-v2] .faq .faq-r details p{font-size:clamp(1rem,.55vw + .8rem,1.1rem);line-height:1.7;max-width:46rem}"
    # the rule between questions runs to 92% before it fades, and an open question shows its orange left edge:
    # the faded rule was a border-image, which painted every side of the box, the left one grey (audit 8.6)
    "html body .faq-r details{border-image:linear-gradient(90deg,var(--line),var(--line) 92%,transparent) 1}"
    "html body .faq-r details[open]{border-image:none;border-top-color:transparent;border-left:2px solid var(--orange);"
    "background:linear-gradient(90deg,var(--line),var(--line) 92%,transparent) border-box 0 0/100% 1px no-repeat}"
    "html body .faq-r details[open]:last-child{border-bottom-color:transparent;"
    "background:linear-gradient(90deg,var(--line),var(--line) 92%,transparent) border-box 0 0/100% 1px no-repeat,"
    "linear-gradient(90deg,var(--line),var(--line) 92%,transparent) border-box 0 100%/100% 1px no-repeat}"
    "html body .faq-r details .src{font-size:var(--fs-body)}html body .faq-r details .src span{font-size:inherit}"
    "html body .faq-r details .src{display:inline-block;margin-bottom:1.3rem}"
    # the note under the questions' heading at the page's body size (owner, 20 Oct 2026: reading text, approved)
    "html body .faq .faq-l p{font-size:var(--fs-body);line-height:1.65;color:var(--gray-light)}"
    "@media (max-width:760px){html body .faq-r details[open]{margin-left:0;padding-left:1rem}"
    "html body .faq-r details .src{display:block;margin:0 0 .5rem}html body .faq-r details .src + .src{margin-left:0}"
    "html body .faq-r details .src:last-of-type{margin-bottom:1.3rem}}"
    "html.v4-kbc .k-hero-media{perspective:1200px}"
    "html.v4-kbc .k-hero-media>:is(svg,canvas){transform:translate3d(0,var(--py,0px),0) rotateX(var(--rx,0deg)) rotateY(var(--ry,0deg));"
    "transition:transform .9s var(--ease);will-change:transform}"
    "html.v4-kbc .faq-r details{overflow:hidden}"
)
KB_CAT_JS = r"""(function () {
  if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var html = document.documentElement; html.classList.add('v4-kbc');
  function ready(f) { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', f); else f(); }
  ready(function () {
    /* the hero drawing (or the encyclopedia's moving wing): drifts slower than the page, and on a desktop leans towards the mouse */
    var media = document.querySelector('.k-hero-media'), art = media && media.querySelector(':scope > svg, :scope > canvas'), raf = 0;
    function tick() {
      raf = 0; if (!art) return;
      var y = Math.min(window.scrollY, window.innerHeight);
      art.style.setProperty('--py', (y * 0.25).toFixed(1) + 'px');
    }
    if (art) {
      window.addEventListener('scroll', function () { if (!raf) raf = requestAnimationFrame(tick); }, { passive: true });
      if (window.matchMedia && matchMedia('(hover: hover) and (pointer: fine)').matches) {
        var hero = document.querySelector('.k-hero');
        hero.addEventListener('pointermove', function (e) {
          if (e.pointerType !== 'mouse') return;
          var r = hero.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - 0.5, yy = (e.clientY - r.top) / r.height - 0.5;
          art.style.setProperty('--ry', (x * 6).toFixed(2) + 'deg'); art.style.setProperty('--rx', (-yy * 4).toFixed(2) + 'deg');
        });
        hero.addEventListener('pointerleave', function () { art.style.removeProperty('--rx'); art.style.removeProperty('--ry'); });
      }
    }
    /* the questions glide open and closed */
    var EASE = 'cubic-bezier(.2,.8,.2,1)';
    document.querySelectorAll('.faq-r details').forEach(function (d) {
      var sum = d.querySelector('summary'); if (!sum || !d.animate) return;
      var anim = null;
      sum.addEventListener('click', function (e) {
        e.preventDefault();
        if (anim) anim.cancel();
        var start = d.offsetHeight;
        if (d.open) {
          var end = sum.offsetHeight;
          anim = d.animate({ height: [start + 'px', end + 'px'] }, { duration: 380, easing: EASE });
          anim.onfinish = function () { d.open = false; anim = null; d.style.height = ''; };
        } else {
          d.style.height = start + 'px'; d.open = true;
          var full = d.scrollHeight; d.style.height = '';
          anim = d.animate({ height: [start + 'px', full + 'px'] }, { duration: 460, easing: EASE });
          anim.onfinish = function () { anim = null; };
          var kids = [].slice.call(d.children).filter(function (k) { return k !== sum; });
          kids.forEach(function (k, i) { k.animate({ opacity: [0, 1], transform: ['translateY(6px)', 'none'] }, { duration: 420, delay: 80 + i * 40, easing: EASE, fill: 'backwards' }); });
        }
      });
    });
  });
})();"""

TG_CSS = (
    # the pictures larger (owner, 20 Oct 2026, from the preview), in their own column so they never meet the
    # words; the column narrows on a narrow card and on a phone the picture goes above the words, full width
    "html body .tg-v2 .tg-ep{container-type:inline-size}"
    "html body .tg-v2 .tg-ep-link{grid-template-columns:15rem minmax(0,1fr);column-gap:1.4rem}"
    "@container (max-width:36rem){html body .tg-v2 .tg-ep-link{grid-template-columns:12rem minmax(0,1fr);column-gap:1.1rem}}"
    "@container (max-width:30rem){html body .tg-v2 .tg-ep-link{grid-template-columns:minmax(0,1fr)}"
    "html body .tg-v2 .tg-thumb{grid-row:auto;grid-column:1/-1;margin-bottom:1rem}html body .tg-v2 .tg-ep p{grid-column:1/-1;margin-top:0}}"
    # grey and dimmed until the pointer is on the card (on a touch screen, while it is mid-screen), then in colour
    "html body .tg-v2 .tg-thumb{border-radius:8px}"
    "html body .tg-v2 .tg-thumb img{opacity:1;filter:grayscale(1) brightness(.68);transition:filter .5s var(--ease),transform .9s var(--ease)}"
    "html body .tg-v2 .tg-ep:is(:hover,:focus-within,.v4-lit) .tg-thumb img{filter:none;transform:scale(1.04)}"
    # reading text at 16 px, the titles a step larger
    "html body .tg-v2 .tg-ep p{font-size:1rem;line-height:1.65}"
    "html body .tg-v2 .tg-ep h2{font-size:1.12rem;line-height:1.35}"
    "@media (prefers-reduced-motion:reduce){html body .tg-v2 .tg-ep .tg-thumb img{transform:none}}"
    # on a phone the chart draws at about half its size, so its words were about 5 px: larger in the drawing
    "@media (max-width:600px){html body .dk.v4-tg-log :is(.sub,.val){font-size:21px}}"
)
TG_JS = r"""(function () {
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var EASE = 'cubic-bezier(.2,.8,.2,1)';
  function ready(f) { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', f); else f(); }
  ready(function () {
    var list = document.querySelector('.tg-list'); if (!list) return;
    /* a touch screen has no pointer to rest on a card: the card mid-screen shows its picture in colour */
    if (window.matchMedia && matchMedia('(hover: none)').matches && window.IntersectionObserver) {
      var io = new IntersectionObserver(function (es) {
        es.forEach(function (e) { e.target.classList.toggle('v4-lit', e.isIntersecting); });
      }, { rootMargin: '-40% 0px -40% 0px' });
      list.querySelectorAll('.tg-ep').forEach(function (li) { io.observe(li); });
    }
    if (reduce || !list.animate) return;
    /* sorting (the live tags-sort.js reorders the cards): each card on screen glides from where it was to
       where it is now, on top of its own rise; one from far away fades in on its way */
    var first = null;
    document.addEventListener('click', function (e) {
      if (!e.target.closest || !e.target.closest('.tg-sort button')) return;
      first = new Map();
      list.querySelectorAll('.tg-ep').forEach(function (li) { first.set(li, li.getBoundingClientRect()); });
      requestAnimationFrame(glide);
    }, true);
    function glide() {
      var f = first, vh = window.innerHeight, k = 0; first = null; if (!f) return;
      list.querySelectorAll('.tg-ep').forEach(function (li) {
        var o = f.get(li), r = li.getBoundingClientRect();
        if (!o || r.bottom < -80 || r.top > vh + 80) return;
        var dx = o.left - r.left, dy = o.top - r.top, far = Math.abs(dy) > vh * 0.9;
        if (Math.abs(dx) < 1 && Math.abs(dy) < 1) return;
        if (far) dy = (dy < 0 ? -1 : 1) * vh * 0.35;
        if (li.v4g) li.v4g.cancel();
        var kf = { transform: ['translate(' + dx.toFixed(1) + 'px,' + dy.toFixed(1) + 'px)', 'translate(0,0)'] };
        if (far) kf.opacity = [0, 1];
        li.v4g = li.animate(kf, { duration: 720, delay: Math.min(k++, 8) * 28, easing: EASE, fill: 'backwards', composite: 'add' });
      });
    }
  });
})();"""

TG_HUB_CSS = (
    # the topics rise in as they come into view (TG_HUB_JS), their trend lines drawing left to right after them
    "html.v4-tgh .tg-cloud .tg-tile:not(.v4-in){opacity:0}"
    # on the pointer the trend line glows and draws again, its last point grows
    "html body[data-v2=\"tg\"] .tg-tile .tg-spark{transition:filter .4s var(--ease)}"
    "html body[data-v2=\"tg\"] .tg-tile:is(:hover,:focus-visible) .tg-spark{filter:drop-shadow(0 0 4px rgba(255,117,23,.55))}"
    "html body[data-v2=\"tg\"] .tg-tile .tg-sp-d{transform-box:fill-box;transform-origin:50% 50%;transition:transform .4s var(--ease)}"
    "html body[data-v2=\"tg\"] .tg-tile:is(:hover,:focus-visible) .tg-sp-d{transform:scale(1.7)}"
    "#tgNone{transition:opacity .4s var(--ease)}"
)
TG_HUB_JS = r"""(function () {
  if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  if (!window.IntersectionObserver || !document.documentElement.animate) return;
  var html = document.documentElement, EASE = 'cubic-bezier(.2,.8,.2,1)';
  html.classList.add('v4-tgh');
  function ready(f) { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', f); else f(); }
  var WIPE = ['inset(-6px 100% -6px 0)', 'inset(-6px -6px -6px 0)'];
  function draw(t, delay, ms) {
    var sp = t.querySelector('.tg-spark'); if (!sp) return;
    if (sp.v4d) sp.v4d.cancel();
    sp.v4d = sp.animate({ clipPath: WIPE }, { duration: ms, delay: delay, easing: EASE, fill: 'backwards' });
  }
  ready(function () {
    var cloud = document.getElementById('tgCloud');
    if (!cloud) { html.classList.remove('v4-tgh'); return; }
    var tiles = [].slice.call(cloud.querySelectorAll('.tg-tile'));
    function show(t, i) {
      t.classList.add('v4-in');
      t.animate({ opacity: [0, 1], transform: ['translateY(18px)', 'none'] }, { duration: 650, delay: i * 30, easing: EASE, fill: 'backwards' });
      draw(t, i * 30 + 240, 1000);
    }
    /* each topic rises in as it comes into view, a row at a time */
    var io = new IntersectionObserver(function (es) {
      var k = 0;
      es.filter(function (e) { return e.isIntersecting; })
        .sort(function (a, b) { return tiles.indexOf(a.target) - tiles.indexOf(b.target); })
        .forEach(function (e) { io.unobserve(e.target); if (!e.target.classList.contains('v4-in')) show(e.target, Math.min(k++, 10)); });
    }, { rootMargin: '0px 0px -6% 0px' });
    tiles.forEach(function (t) { io.observe(t); });
    window.addEventListener('beforeprint', function () { tiles.forEach(function (t) { t.classList.add('v4-in'); }); });
    /* the pointer on a topic draws its trend line again */
    tiles.forEach(function (t) {
      t.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse' && t.classList.contains('v4-in')) draw(t, 0, 800); });
    });
    /* the topic search (its own script hides what does not match): the topics left glide to their new
       places and those that come back rise in, instead of the grid jumping */
    var find = document.getElementById('tgFind'), none = document.getElementById('tgNone');
    if (!find) return;
    document.addEventListener('input', function (e) {
      if (e.target !== find) return;
      var f = new Map(), wasNone = none && !none.hidden;
      tiles.forEach(function (t) { if (!t.hidden) f.set(t, t.getBoundingClientRect()); });
      requestAnimationFrame(function () {
        var k = 0;
        tiles.forEach(function (t) {
          if (t.hidden) return;
          var o = f.get(t);
          if (t.v4g) t.v4g.cancel();
          if (!o) {
            t.classList.add('v4-in');
            t.v4g = t.animate({ opacity: [0, 1], transform: ['scale(.94)', 'none'] }, { duration: 460, delay: Math.min(k++, 10) * 25, easing: EASE, fill: 'backwards' });
            return;
          }
          var r = t.getBoundingClientRect(), dx = o.left - r.left, dy = o.top - r.top;
          if (Math.abs(dx) < 1 && Math.abs(dy) < 1) return;
          t.v4g = t.animate({ transform: ['translate(' + dx.toFixed(1) + 'px,' + dy.toFixed(1) + 'px)', 'none'] }, { duration: 560, easing: EASE });
        });
        if (none && !none.hidden && !wasNone) none.animate({ opacity: [0, 1], transform: ['translateY(8px)', 'none'] }, { duration: 420, easing: EASE });
      });
    }, true);
  });
})();"""

ABOUT_CSS = (
    # the opening's three figures large and solid, as on the podcast page; with motion they fade in once, one after
    # another (audit 22 Dec 2026, 9.6: they counted up from 0, through figures that are not true)
    "html body .kit-hero .kit-stats{gap:var(--sp-3) clamp(2.2rem,5vw,4rem)}"
    "html body .kit-hero .kit-stat b{font-family:var(--font-display);font-weight:700;font-size:clamp(2rem,4.2vw,3.25rem);line-height:1;"
    "letter-spacing:-.02em;font-variant-numeric:tabular-nums}"
    "html body .kit-hero .kit-stat span{color:var(--gray-light);margin-top:.55rem}"
    "@keyframes v4p-stat{from{opacity:0;transform:translateY(10px)}}"
    "html.v4-fly .kit-hero .kit-stat{animation:v4p-stat .8s var(--ease) .3s both}"
    "html.v4-fly .kit-hero .kit-stat:nth-child(2){animation-delay:.42s}html.v4-fly .kit-hero .kit-stat:nth-child(3){animation-delay:.54s}"
    # the origin story: its words alone in the grid, the flight under them across the page
    "html body .v2-origin-grid{grid-template-columns:minmax(0,1fr);max-width:46rem}"
    # the flight, as the live About page draws it (about.html's own rules, the steps at 16 px)
    ".v2-origin .ab2-flight{margin:clamp(2.5rem,6vw,4.5rem) 0 0}"
    # the strip fades in at its left end, out at its right and into the ground at its foot (audit 22 Dec 2026, 1.10,
    # about-6: the ridge stopped in straight lines at both ends and along its foot)
    ".ab2-track{display:block;width:100%;height:auto;overflow:visible;-webkit-mask-image:linear-gradient(90deg,transparent,#000 6%,#000 94%,transparent),linear-gradient(180deg,#000 78%,transparent);-webkit-mask-composite:source-in;mask-image:linear-gradient(90deg,transparent,#000 6%,#000 94%,transparent),linear-gradient(180deg,#000 78%,transparent);mask-composite:intersect}"
    ".ab2-track path,.ab2-track rect,.ab2-track circle{fill:none;vector-effect:non-scaling-stroke}"
    ".ab2-alt path{stroke:var(--line);stroke-dasharray:2 8}"
    ".ab2-ridge{stroke:var(--edge-hi);stroke-width:1.2}"
    ".ab2-track .ab2-ridge-fill{fill:var(--card);stroke:none;opacity:.6}"
    ".ab2-line{stroke:var(--orange);stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}"
    ".ab2-future{stroke:var(--orange);stroke-width:1.4;stroke-dasharray:3 7;opacity:.55}"
    ".ab2-drop{stroke:var(--edge);stroke-dasharray:2 5}"
    ".ab2-track .ab2-mark{fill:var(--bg);stroke:var(--orange);stroke-width:1.6}"
    ".ab2-wing path,.ab2-wing circle{stroke:var(--white);stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}"
    ".ab2-track .ab2-wing circle{fill:var(--white)}"
    ".ab2-log{list-style:none;margin:1.4rem 0 0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(1.2rem,3vw,2.5rem)}"
    ".ab2-log li{border-top:1px solid;border-image:linear-gradient(90deg,var(--orange),var(--line) 45%,transparent) 1;padding-top:1rem}"
    ".ab2-tag{display:block;font-family:var(--font-display);font-weight:700;font-size:var(--fs-h4);color:var(--orange);margin-bottom:.45rem}"
    ".ab2-log p{color:var(--gray-light);font-size:1rem;line-height:1.65;margin:0;max-width:30rem}"
    "@media (max-width:600px){.ab2-log{grid-template-columns:1fr;gap:1.4rem}}"
    # flown once as it comes up the screen: the line draws in 1.4 s, each waypoint and its step arrive when the line
    # reaches them (ABOUT_JS works the times out from the line itself; these are the same times, near enough, for
    # before it has), the wing and the way ahead at its end (audit 22 Dec 2026, 9.5: 2.6 s, and the steps on a fixed
    # clock, ahead of the line)
    "html.v4-fly .ab2-line{stroke-dasharray:var(--L,none);stroke-dashoffset:0;transition:stroke-dashoffset 1.4s cubic-bezier(.45,0,.2,1) .2s}"
    "html.v4-fly :is(.ab2-way,.ab2-wing,.ab2-future){transition:opacity .45s var(--ease)}"
    "html.v4-fly .ab2-way{transition-delay:var(--d)}html.v4-fly :is(.ab2-wing,.ab2-future){transition-delay:1.6s}"
    "html.v4-fly .ab2-log li{transition:opacity .6s var(--ease),transform .6s var(--ease)}"
    "html.v4-fly .ab2-log li:nth-child(1){transition-delay:.2s}html.v4-fly .ab2-log li:nth-child(2){transition-delay:.9s}"
    "html.v4-fly .ab2-log li:nth-child(3){transition-delay:1.6s}"
    # each step under its waypoint: three equal columns with no gap between them put their middles at 1/6, 1/2 and
    # 5/6 of the flight's width, where the diamonds are (x 200, 596 and 1000 of 1200); the words centred under the
    # diamond, the rule's orange piece under it, the diamond's own dashed drop a little brighter
    ".ab2-drop{stroke:var(--edge-hi)}"
    "@media (min-width:601px){html body .ab2-log{column-gap:0}"
    "html body .ab2-log li{position:relative;text-align:center;padding:1rem clamp(.75rem,2vw,1.75rem) 0;"
    "border-image:linear-gradient(90deg,transparent,var(--line) 20%,var(--line) 80%,transparent) 1}"
    "html body .ab2-log li::before{content:\"\";position:absolute;left:50%;top:-1px;width:2.5rem;height:1px;margin-left:-1.25rem;background:var(--orange)}"
    "html body .ab2-log p{margin:0 auto}}"
    "html.v4-fly .ab2-flight:not(.in) .ab2-line{stroke-dashoffset:var(--L,0)}"
    "html.v4-fly .ab2-flight:not(.in) :is(.ab2-way,.ab2-wing,.ab2-future){opacity:0}"
    "html.v4-fly .ab2-flight:not(.in) .ab2-log li{opacity:0;transform:translateY(12px)}"
    # the promises' words at 16 px (reading text)
    "html body .v2-promise p{font-size:1rem;line-height:1.65}"
    # Navigate, Aviate, Communicate: giant rows, pure type; with motion each fills white as it reaches the
    # middle of the screen (ABOUT_JS), outlined until then
    "html body .v4-nac{list-style:none;margin:var(--sp-5) 0 0;padding:0}"
    "html body .v4-nac li{display:grid;grid-template-columns:clamp(2.5rem,5vw,4rem) minmax(0,1fr);align-items:center;"
    "padding:clamp(.6rem,1.4vw,1rem) 0;border-top:1px solid var(--line)}"
    "html body .v4-nac li:last-child{border-bottom:1px solid var(--line)}"
    "html body .v4-nac small{font-family:var(--font-display);font-weight:600;font-size:.9rem;letter-spacing:.1em;color:var(--orange)}"
    "html body .v4-nac b{font-family:var(--font-display);font-weight:800;font-size:clamp(2.2rem,8vw,7.4rem);line-height:1;"
    "letter-spacing:-.03em;color:var(--white)}"
    "html.v4-nacm .v4-nac b{color:transparent;-webkit-text-stroke:1px var(--edge-hi);"
    "transition:color .6s var(--ease),-webkit-text-stroke-color .6s var(--ease)}"
    "html.v4-nacm .v4-nac small{color:var(--gray);transition:color .6s var(--ease)}"
    "html.v4-nacm .v4-nac li.on b{color:var(--white);-webkit-text-stroke-color:transparent}"
    "html.v4-nacm .v4-nac li.on small{color:var(--orange)}"
    # the trips lean towards the mouse, a soft light where it is (as the library's tiles)
    "html.v4-tilt .v2-tours .kit-card-media{position:relative;transform:perspective(800px) translateY(var(--ty,0px)) "
    "rotateX(var(--rx,0deg)) rotateY(var(--ry,0deg));transition:transform .6s var(--ease)}"
    "html.v4-tilt .v2-tours .kit-card:is(:hover,:focus-visible) .kit-card-media{--ty:-4px;transition:transform .18s var(--ease)}"
    "html.v4-tilt .v2-tours .kit-card-media::after{content:\"\";position:absolute;inset:0;pointer-events:none;opacity:0;"
    "background:radial-gradient(60% 60% at var(--mx,50%) var(--my,50%),rgba(246,244,244,.14),transparent 70%);transition:opacity .4s var(--ease)}"
    "html.v4-tilt .v2-tours .kit-card:hover .kit-card-media::after{opacity:1}"
    # (audit 22 Dec 2026, 9.6) the founder's photograph as wide as the page on a phone (it stopped at 260px), its
    # corner marks at the same place as the opening photograph's: 16px, 8px outside its corners
    "@media (max-width:560px){html body .v2-team.is-one .v2-person-pic{max-width:none;width:100%}}"
    "html body .v2-team.is-one .v2-person-pic{overflow:visible}"
    "html body .v2-team.is-one .v2-person-pic::before{top:-8px;left:-8px;width:16px;height:16px;border:0;"
    "border-top:1.5px solid var(--orange);border-left:1.5px solid var(--orange)}"
    "html body .v2-team.is-one .v2-person-pic::after{right:-8px;bottom:-8px;width:16px;height:16px;border:0;"
    "border-right:1.5px solid var(--orange);border-bottom:1.5px solid var(--orange)}"
    # the trips: each card's parts on rows shared across its row of cards, so places, titles, dates and links line
    # up (a two-line place pushed one card's words down); dates never break (a price that has no room goes under
    # them); the photograph's own colour while it comes (style="--ph" on the card, tools/v4_card_copies.py)
    "html body .v2-tour .kit-card-media{background:var(--ph,var(--card))}"
    "html body .v2-tour-facts{display:flex;flex-wrap:wrap;gap:.6rem 1.4rem}"
    "html body .v2-tour-facts dd{white-space:nowrap}"
    # (in a card too narrow for the dates and the price side by side, every card of that width puts the price under
    # the dates, so a row of cards reads alike: a container query on the facts themselves; the card's words cannot
    # be the container, which would stop them being a subgrid)
    "html body .v2-tour-facts{container-type:inline-size}"
    "@container (max-width:16rem){html body .v2-tour-facts > div{flex-basis:100%}}"
    "@supports (grid-template-rows:subgrid){"
    "html body .v2-discover .v2-tours{row-gap:0}"
    "html body .v2-discover .v2-tour{display:grid;grid-template-rows:subgrid;grid-row:span 5;margin-bottom:clamp(1rem,2vw,1.5rem)}"
    "html body .v2-discover .v2-tour .kit-card-body{display:grid;grid-template-rows:subgrid;grid-row:span 4;align-content:start}"
    "html body .v2-discover .v2-tour .kit-meta{align-self:end}}"   # a one-line place keeps to its title
    # two to a row (tablets), a last card alone runs the row's width, its photograph beside its words: the photograph
    # as wide as a card above it and ending on the same column line (the card's own two halves put its edge in the
    # middle of the gap, 8px past the line at 820), and the words on the card's surface, which is drawn under them
    # here (the card's light sits at its foot on the left, under the photograph, and left the words on the bare page)
    "@media (min-width:561px) and (max-width:1100px){"
    "html body .v2-discover .v2-tours > .v2-tour:last-child:nth-child(odd){grid-column:1 / -1;grid-row:auto;"
    "grid-template-rows:none;grid-template-columns:calc(50% - clamp(1rem,2vw,1.5rem) / 2) minmax(0,1fr);"
    "column-gap:clamp(1rem,2vw,1.5rem);align-items:stretch;background:none}"
    "html body .v2-discover .v2-tours > .v2-tour:last-child:nth-child(odd) .kit-card-body{display:grid;grid-template-rows:none;"
    "align-content:center;grid-row:auto;border-radius:0 6px 6px 0;"
    "background:radial-gradient(120% 90% at 0% 100%,rgba(180,180,180,.06) 0%,transparent 70%)}"
    # (the photograph fills its half at the row's height: its own 4:3 would take its width from a taller row of
    # words, 304px in a 262px half at 600, over the words)
    "html body .v2-discover .v2-tours > .v2-tour:last-child:nth-child(odd) .kit-card-media{aspect-ratio:auto;"
    "border-radius:6px 0 0 6px}}"
)
ABOUT_JS = r"""(function () {
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var html = document.documentElement;
  if (reduce) return;
  if (window.IntersectionObserver) html.classList.add('v4-fly', 'v4-nacm');
  function ready(f) { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', f); else f(); }
  ready(function () {
    /* (the opening's figures fade in once, in CSS: they no longer count up through figures that are not true) */
    /* the flight is flown once, as it comes up the screen (from 15% above its foot, so it has begun by the time it
       is read; it waited until a third of it was in view): its line is measured on screen so the drawing ends exactly
       at the tip (the live page's way), and each waypoint and its step appear at the moment the line reaches them,
       worked out from where the line passes the diamond and the draw's own easing (audit 22 Dec 2026, 9.5) */
    var fl = document.querySelector('.ab2-flight');
    if (fl && window.IntersectionObserver) {
      var line = fl.querySelector('.ab2-line'), art = fl.querySelector('svg');
      var ways = [].slice.call(fl.querySelectorAll('.ab2-way')), steps = [].slice.call(fl.querySelectorAll('.ab2-log li'));
      var LEAD = 200, DRAW = 1400;          /* the line's transition: .2s delay, 1.4s, cubic-bezier(.45,0,.2,1) */
      var when = function (f) {             /* the share of the 1.4s at which the eased draw has drawn f of the line */
        var lo = 0, hi = 1, u = 0;
        for (var k = 0; k < 30; k++) { u = (lo + hi) / 2; if (3 * u * u - 2 * u * u * u < f) lo = u; else hi = u; }
        return 3 * (1 - u) * (1 - u) * u * 0.45 + 3 * (1 - u) * u * u * 0.2 + u * u * u;
      };
      var measure = function () {
        if (!line.getTotalLength) return;
        var total = line.getTotalLength();
        line.style.setProperty('--L', (Math.ceil(total * art.getBoundingClientRect().width / 1200) + 2) + 'px');
        ways.forEach(function (g, k) {
          var r = g.querySelector('rect'); if (!r) return;
          var cx = +r.getAttribute('x') + r.getAttribute('width') / 2, cy = +r.getAttribute('y') + r.getAttribute('height') / 2;
          var at = 0, best = Infinity;
          for (var l = 0; l <= total + 4; l += 4) {
            var p = line.getPointAtLength(Math.min(l, total)), d = (p.x - cx) * (p.x - cx) + (p.y - cy) * (p.y - cy);
            if (d < best) { best = d; at = Math.min(l, total); }
          }
          var t = Math.round(LEAD + when(at / total) * DRAW) + 'ms';
          g.style.setProperty('--d', t);
          if (steps[k]) steps[k].style.transitionDelay = t;
        });
      };
      measure();
      var io = new IntersectionObserver(function (en) {
        if (en[0].isIntersecting) { measure(); fl.classList.add('in'); io.disconnect(); }
      }, { rootMargin: '0px 0px -15% 0px' });
      io.observe(fl);
      window.addEventListener('beforeprint', function () { fl.classList.add('in'); });
    }
    /* Navigate, Aviate, Communicate: each fills as it reaches the middle of the screen, in order */
    var rows = [].slice.call(document.querySelectorAll('.v4-nac li')), raf = 0;
    function tick() {
      raf = 0; var mid = window.innerHeight * 0.62;
      rows.forEach(function (li) { var r = li.getBoundingClientRect(); li.classList.toggle('on', r.top + r.height / 2 < mid); });
    }
    if (rows.length) {
      window.addEventListener('scroll', function () { if (!raf) raf = requestAnimationFrame(tick); }, { passive: true });
      window.addEventListener('beforeprint', function () { rows.forEach(function (li) { li.classList.add('on'); }); });
      tick();
    }
    /* the trips lean towards the mouse, with a soft light on them */
    if (!(window.matchMedia && matchMedia('(hover: hover) and (pointer: fine)').matches)) return;
    html.classList.add('v4-tilt');
    document.addEventListener('pointermove', function (e) {
      if (e.pointerType !== 'mouse') return;
      var c = e.target.closest && e.target.closest('.v2-tours .kit-card'); if (!c) return;
      var s = c.querySelector('.kit-card-media'); if (!s) return;
      var r = s.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
      if (x < 0 || x > 1 || y < 0 || y > 1) return;
      s.style.setProperty('--ry', ((x - 0.5) * 10).toFixed(2) + 'deg');
      s.style.setProperty('--rx', ((0.5 - y) * 8).toFixed(2) + 'deg');
      s.style.setProperty('--mx', (x * 100).toFixed(1) + '%');
      s.style.setProperty('--my', (y * 100).toFixed(1) + '%');
    }, { passive: true });
    document.addEventListener('pointerout', function (e) {
      var c = e.target.closest && e.target.closest('.v2-tours .kit-card');
      if (!c || (e.relatedTarget && c.contains(e.relatedTarget))) return;
      var s = c.querySelector('.kit-card-media'); if (s) { s.style.removeProperty('--rx'); s.style.removeProperty('--ry'); }
    });
  });
})();"""
FLIGHT = ("<!--v4p:flight-->", "<!--/v4p:flight-->")
NAC = ("<!--v4p:nac-->", "<!--/v4p:nac-->")


def about_markup(html):
    """The About page's origin story as the live page flies it, and its three words as giant rows. The drawing
    is read from the live about.html each run (it stops if it is not there once); the three steps keep the v4
    page's own words. Both are written between marks, so a second run writes the same bytes."""
    import html as H
    live = open(os.path.join(ROOT, "about.html"), encoding="utf-8").read()
    svg = re.findall(r'<svg class="ab2-track".*?</svg>', live, re.S)
    if len(svg) != 1:
        raise SystemExit("v4_polish: the live about.html's flight (svg.ab2-track) is not there once")
    m = re.search(r'\s*<ol class="kit-rows v2-log">(.*?)</ol>(\s*</div>)', html, re.S)
    if m:
        steps = re.findall(r'<li class="kit-row"><span class="kit-kicker">(.*?)</span><p>(.*?)</p></li>', m.group(1))
    else:
        mm = re.search(re.escape(FLIGHT[0]) + r".*?" + re.escape(FLIGHT[1]), html, re.S)
        if not mm:
            raise SystemExit("v4_polish: about.html: neither the story's steps nor the flight is there")
        steps = re.findall(r'<li><span class="ab2-tag">(.*?)</span><p>(.*?)</p></li>', mm.group(0))
    if len(steps) != 3:
        raise SystemExit("v4_polish: about.html: the story does not have three steps")
    block = (FLIGHT[0] + '\n    <div class="ab2-flight">\n      ' + svg[0] + '\n      <ol class="ab2-log">\n'
             + "".join('        <li><span class="ab2-tag">%s</span><p>%s</p></li>\n' % s for s in steps)
             + "      </ol>\n    </div>" + FLIGHT[1])
    if m:
        html = html[:m.start()] + m.group(2) + "\n    " + block + html[m.end():]
    else:
        html = re.sub(re.escape(FLIGHT[0]) + r".*?" + re.escape(FLIGHT[1]), lambda _: block, html, count=1, flags=re.S)
    old = re.search(r'<p class="v2-nac" aria-label="[^"]*">(.*?)</p>', html, re.S)
    mine = re.search(re.escape(NAC[0]) + r".*?" + re.escape(NAC[1]), html, re.S)
    words = (re.findall(r"<span>(.*?)</span>", old.group(1)) if old else
             re.findall(r"<b>(.*?)</b>", mine.group(0)) if mine else [])
    if len(words) != 3:
        raise SystemExit("v4_polish: about.html: Navigate, Aviate, Communicate is not there")
    nac = (NAC[0] + '<ol class="v4-nac" aria-label="%s">' % H.escape(", ".join(H.unescape(w) for w in words))
           + "".join('<li><small aria-hidden="true">%02d</small><b>%s</b></li>' % (i + 1, w) for i, w in enumerate(words))
           + "</ol>" + NAC[1])
    if old:
        html = html[:old.start()] + nac + html[old.end():]
    else:
        html = re.sub(re.escape(NAC[0]) + r".*?" + re.escape(NAC[1]), lambda _: nac, html, count=1, flags=re.S)
    return html


# The legal documents (audit 22 Dec 2026, 9.2, 9.3): their On this page and a column of facts each already has
LEGAL = ("terms.html", "privacy-policy.html", "cookie-policy.html", "participant-agreement.html",
         "corrections.html", "safety-and-disclosure.html")
# the documents' own short names, as the footer gives them
LEGAL_NAMES = (("terms.html", "Terms"), ("privacy-policy.html", "Privacy"), ("cookie-policy.html", "Cookies"),
               ("participant-agreement.html", "Participant Agreement"), ("safety-and-disclosure.html", "Safety &amp; Disclosure"),
               ("corrections.html", "Corrections"))

# On this page follows the reading, on Mission and the six legal documents (audit 22 Dec 2026, 9.2; it was Mission's
# alone): the section being read lit, the ones read marked, the line beside the list filling orange down to where the
# reader is (TOC_JS). On a narrow screen the list folds into one line (policies.css); there the line stands down and
# the open list still shows the section being read.
TOC_CSS = (
    "html.v4-toc .pol-toc::after{content:\"\";position:absolute;left:-2px;top:0;width:2px;height:var(--f,0px);"
    "background:var(--orange);box-shadow:0 0 10px rgba(255,117,23,.5)}"
    "html.v4-toc .pol-toc a{transition:color .3s var(--ease)}"
    "html.v4-toc .pol-toc a.done{color:var(--gray-light)}"
    "html.v4-toc .pol-toc a.on{color:var(--white)}"
    "@media (max-width:59.99rem){html.v4-toc .pol-toc::after{display:none}}"
)
TOC_JS = r"""(function () {
  var d = document, html = d.documentElement;
  /* below 60rem the list folds into "On this page · N sections" (policies.css): the class is set here, in the head,
     before the page paints, so the long list never shows and then shuts; without this script the list stays open */
  html.classList.add('v4-tocc');
  function fold(toc, open) {
    toc.classList.toggle('is-open', open);
    var b = toc.querySelector('.pol-toc-b');
    if (b) b.setAttribute('aria-expanded', open ? 'true' : 'false');
  }
  d.addEventListener('click', function (e) {
    var t = e.target;
    if (!t || !t.closest) return;
    var b = t.closest('.pol-toc-b');
    if (b) { fold(b.closest('.pol-toc'), !b.closest('.pol-toc').classList.contains('is-open')); return; }
    /* a section picked from the open list: the list folds first, so the page lands on the section and not a list's
       height above it */
    var a = t.closest('.pol-toc a[href^="#"]');
    if (a && a.closest('.pol-toc').classList.contains('is-open')) fold(a.closest('.pol-toc'), false);
    /* Print / Save as PDF (the side column, the agreement): the browser's print, which offers Save as PDF */
    if (t.closest('[data-print]')) { e.preventDefault(); window.print(); }
  });
  d.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    var toc = d.querySelector('.pol-toc.is-open');
    if (toc && toc.contains(d.activeElement)) { fold(toc, false); toc.querySelector('.pol-toc-b').focus(); }
  });
  function ready(f) { if (d.readyState === 'loading') d.addEventListener('DOMContentLoaded', f); else f(); }
  ready(function () {
    var toc = d.querySelector('.pol-toc'), body = d.querySelector('.pol-body');
    var links = toc ? [].slice.call(toc.querySelectorAll('a[href^="#"]')) : [];
    var heads = links.map(function (a) { return d.getElementById(a.getAttribute('href').slice(1)); });
    if (!body || !links.length || heads.some(function (h) { return !h; })) return;
    html.classList.add('v4-toc');
    var raf = 0, cur = -2;
    function tick() {
      raf = 0;
      var line = window.innerHeight * 0.35, i = -1, tops = heads.map(function (h) { return h.getBoundingClientRect().top; });
      tops.forEach(function (tp, k) { if (tp <= line) i = k; });
      var bb = body.getBoundingClientRect(), f;
      if (i < 0) {
        f = links[0].offsetTop * Math.min(1, Math.max(0, (line - bb.top) / Math.max(1, tops[0] - bb.top)));
      } else {
        var end = i + 1 < tops.length ? tops[i + 1] : bb.bottom;
        var fr = Math.min(1, Math.max(0, (line - tops[i]) / Math.max(1, end - tops[i])));
        var a = links[i], nx = links[i + 1];
        f = a.offsetTop + fr * ((nx ? nx.offsetTop : toc.offsetHeight) - a.offsetTop);
      }
      toc.style.setProperty('--f', f.toFixed(1) + 'px');
      if (i !== cur) {
        links.forEach(function (a, k) {
          a.classList.toggle('on', k === i); a.classList.toggle('done', k < i);
          if (k === i) a.setAttribute('aria-current', 'location'); else a.removeAttribute('aria-current');
        });
        cur = i;
      }
    }
    window.addEventListener('scroll', function () { if (!raf) raf = requestAnimationFrame(tick); }, { passive: true });
    window.addEventListener('resize', function () { if (!raf) raf = requestAnimationFrame(tick); });
    tick();
  });
})();"""

MISSION_CSS = (
    # the photo at the top comes closer as the page scrolls (its own slow drift kept, on the picture inside)
    "@keyframes v4p-near{to{transform:scale(1.12) translateY(2%)}}"
    "@supports (animation-timeline: scroll()){@media (prefers-reduced-motion:no-preference){"
    "html body .v2-page-hero .v4-bg{animation:v4p-near linear both;animation-timeline:scroll(root);animation-range:0 100vh}}}"
    # the photo's foot is the pilot's own black pod, a dark dome at the bottom of the frame on every screen (audit 22 Dec
    # 2026, 9.8): the picture is laid from its top and cut at 75% of its height, so the frame never reaches the pod
    # (it starts about 80% down); a portrait screen, which shows the photograph's whole height, is cut the same way
    "html body .v2-page-hero .v4-bg img{height:calc(100% * 4 / 3);object-position:50% 0}"
    # the verse's translation, a word at a time as it crosses the screen (as the podcast's pull quote)
    "html.v4-vw .pol-verse-en .v4w{color:var(--edge-hi);transition:color .45s var(--ease)}"
    "html.v4-vw .pol-verse-en .v4w.on{color:var(--white)}"
) + TOC_CSS
MISSION_JS = r"""(function () {
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var html = document.documentElement;
  if (reduce) return;
  function ready(f) { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', f); else f(); }
  ready(function () {
    /* the verse's translation, a word at a time */
    var q = document.querySelector('.pol-verse-en'), words = [];
    if (!q || q.querySelector('.v4w') || q.children.length) return;
    var parts = q.textContent.split(/\s+/).filter(Boolean);
    q.textContent = '';
    parts.forEach(function (w, i) {
      var sp = document.createElement('span'); sp.className = 'v4w'; sp.textContent = w;
      q.appendChild(sp); if (i < parts.length - 1) q.appendChild(document.createTextNode(' '));
      words.push(sp);
    });
    html.classList.add('v4-vw');
    var raf = 0, lit = -1;
    function tick() {
      raf = 0;
      var vh = window.innerHeight, qb = q.getBoundingClientRect();
      var t = Math.min(1, Math.max(0, (vh * 0.86 - qb.top) / (qb.height + vh * 0.36)));
      var n = Math.round(t * words.length);
      if (n !== lit) { for (var j = 0; j < words.length; j++) words[j].classList.toggle('on', j < n); lit = n; }
    }
    window.addEventListener('scroll', function () { if (!raf) raf = requestAnimationFrame(tick); }, { passive: true });
    window.addEventListener('resize', function () { if (!raf) raf = requestAnimationFrame(tick); });
    tick();
  });
})();
""" + TOC_JS

TOC = re.compile(r'<nav class="pol-toc" aria-label="On this page">\s*(<h2>.*?</h2>).*?</nav>', re.S)
SIDE = ("<!--v4p:side-->", "<!--/v4p:side-->")
PRINT = ("<!--v4p:print-->", "<!--/v4p:print-->")


def _close(html, i):
    """The index just past the </div> that closes the <div> opening at i."""
    depth = 0
    for m in re.finditer(r"<div\b|</div>", html[i:]):
        depth += 1 if m.group(0) == "<div" else -1
        if depth == 0:
            return i + m.end()
    raise SystemExit("v4_polish: an unclosed <div>")


def text_markup(rel, html):
    """The text pages' own furniture, written whole from what each page already says (audit 22 Dec 2026, 9.1 to 9.4):
    every table cell named for its column (data-l, for a phone's cards); On this page with the one line it folds into
    below 60rem ("On this page · N sections", N counted from its links); on the six legal documents a column of facts
    the page already has (its last update, its contact address, Print / Save as PDF, the other documents), shown from
    80rem; on the Participant Agreement, Print / Save as PDF under its opening note. Idempotent."""
    import html as H
    import sys
    sys.path.insert(0, ROOT)
    from generate_policies import label_tables     # the live generator's own (the same labels on both)
    html = label_tables(html)
    m = TOC.search(html)
    if not m:
        raise SystemExit("v4_polish: %s: On this page is not there" % rel)
    links = re.findall(r'<a href="#[^"]+">.*?</a>', m.group(0))
    n = len(links)
    toc = ('<nav class="pol-toc" aria-label="On this page">\n    %s\n'
           '    <button type="button" class="pol-toc-b" aria-expanded="false" aria-controls="pol-toc-l">'
           '<span>On this page</span><span class="pol-toc-n"><span aria-hidden="true">&middot; </span>%d %s</span></button>\n'
           '    <div class="pol-toc-l" id="pol-toc-l">\n%s    </div>\n  </nav>'
           % (m.group(1), n, "section" if n == 1 else "sections", "".join("    %s\n" % a for a in links)))
    html = html[:m.start()] + toc + html[m.end():]
    html = re.sub(r"[ \t]*" + re.escape(SIDE[0]) + r".*?" + re.escape(SIDE[1]) + r"\n?", "", html, flags=re.S)
    if rel in LEGAL:
        upd = re.search(r'<p class="kit-intro v2-meta">Last updated ([^&<]+?)\s*&middot;', html)
        body = html[html.index('<div class="pol-body">'):]
        mail = re.search(r'<a href="mailto:([^"]+)">', body)
        if not (upd and mail):
            raise SystemExit("v4_polish: %s: its last update or its contact address is not there" % rel)
        docs = "".join(('      <a href="%s" aria-current="page">%s</a>\n' if u == rel else '      <a href="%s">%s</a>\n') % (u, t)
                       for u, t in LEGAL_NAMES)
        side = (SIDE[0] + '<aside class="pol-side" aria-label="This document">\n'
                '    <dl class="pol-facts">\n'
                '      <div><dt>Last updated</dt><dd>%s</dd></div>\n'
                '      <div><dt>Contact</dt><dd><a href="mailto:%s">%s</a></dd></div>\n'
                '    </dl>\n'
                '    <button type="button" class="btn-lines pol-print" data-print>Print / Save as PDF</button>\n'
                '    <nav class="pol-docs" aria-label="Policies">\n      <h2>Policies</h2>\n%s    </nav>\n'
                '  </aside>' + SIDE[1] + '\n') % (upd.group(1), mail.group(1), H.escape(mail.group(1)), docs)
        w = html.index('<div class="pol-wrap')
        end = _close(html, w) - len("</div>")
        html = html[:end] + "  " + side + html[end:]
    html = re.sub(r"\n?" + re.escape(PRINT[0]) + r".*?" + re.escape(PRINT[1]), "", html, flags=re.S)
    if rel == "participant-agreement.html":
        note = html.index('<div class="pol-note">', html.index('<div class="pol-body">'))
        end = _close(html, note)
        html = (html[:end] + "\n" + PRINT[0] + '<p class="pol-act pol-act-print"><button type="button" class="btn-lines pol-print" '
                'data-print>Print / Save as PDF</button></p>' + PRINT[1] + html[end:])
    return html


HOME_CSS = (
    "html body .v2-home-hero .kit-kicker{text-shadow:0 1px 2px color-mix(in srgb,var(--bg) 85%,transparent),"
    "0 0 16px color-mix(in srgb,var(--bg) 75%,transparent)}"
    # B: the opening's figures (home_markup), large and solid as on the podcast and About pages
    ".v4-hfig{display:flex;flex-wrap:wrap;gap:var(--sp-3) clamp(2rem,5vw,4rem);margin:var(--sp-4) 0 0;padding:var(--sp-3) 0 0;"
    "border-top:1px solid color-mix(in srgb,var(--white) 18%,transparent);list-style:none}"
    ".v4-hfig b{display:block;font-family:var(--font-display);font-weight:700;font-size:clamp(2rem,4vw,3.1rem);line-height:1;"
    "color:var(--white);font-variant-numeric:tabular-nums;text-shadow:0 2px 18px color-mix(in srgb,var(--bg) 60%,transparent)}"
    ".v4-hfig b>span{display:inline}.v4-hfig .v4-sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}"
    ".v4-hfig li>span{display:block;margin-top:.5rem;font-size:.72rem;letter-spacing:.16em;text-transform:uppercase;color:var(--gray-light)}"
    # B: every departure on one line of months (home_markup), drawing in as it comes into view
    ".v4-tl{margin:var(--sp-4) 0 var(--sp-5)}"
    ".v4-tl ol{list-style:none;margin:0 0 12px;padding:0;display:grid;gap:10px}"
    ".v4-tl li{position:relative;height:28px}"
    ".v4-tl li b{position:absolute;top:0;height:28px;min-width:6px;border-radius:4px;background:var(--orange);transform-origin:0 50%}"
    ".v4-tl li.is-plan b{background:transparent;border:1px dashed color-mix(in srgb,var(--orange) 70%,transparent)}"
    ".v4-tl li span{position:absolute;top:5px;font-size:.8rem;color:var(--gray-light);white-space:nowrap}"
    ".v4-tl li span em{font-style:normal;color:var(--gray);margin-left:.4rem}"
    ".v4-tl .v4-tl-ax{display:grid;border-top:1px solid var(--line);font-size:.7rem;letter-spacing:.12em;text-transform:uppercase;color:var(--gray)}"
    ".v4-tl .v4-tl-ax span{padding:.5rem 0 0 .35rem;border-left:1px solid var(--line);white-space:nowrap;overflow:hidden}"
    # on a phone the dates go under each name (the axis has no room for the years) and the three figures keep one row
    "@media (max-width:760px){.v4-tl li{height:36px}.v4-tl li b{top:4px}.v4-tl li span{top:1px;font-size:.8rem;line-height:1.3}"
    ".v4-tl li span em{display:block;margin:0;font-size:.72rem}.v4-tl .v4-tl-ax{font-size:.6rem;letter-spacing:.04em}"
    ".v4-tl .v4-tl-ax span{padding-left:.15rem}.v4-tl .v4-tl-ax i{display:none}"
    ".v4-hfig{display:grid;grid-template-columns:repeat(3,auto);justify-content:start;gap:var(--sp-3) 1.5rem}"
    ".v4-hfig li>span{font-size:.64rem;letter-spacing:.1em;line-height:1.35}}"
    "html.v4-tld .v4-tl li b{transform:scaleX(0);transition:transform .9s var(--ease)}"
    "html.v4-tld .v4-tl li span{opacity:0;transition:opacity .6s var(--ease)}"
    "html.v4-tld .v4-tl.is-in li b{transform:none}html.v4-tld .v4-tl.is-in li span{opacity:1}"
)
HOME_JS = r"""(function () {
  var still = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches, html = document.documentElement;
  if (!still && window.IntersectionObserver) html.classList.add('v4-tld');
  function ready(f) { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', f); else f(); }
  ready(function () {
    /* B. the opening's figures count up once (the real figure kept for screen readers, its width held) */
    if (!still) document.querySelectorAll('.v4-hfig b').forEach(function (b, k) {
      var real = b.textContent, m = real.match(/^(\d+)(\D*)$/); if (!m) return;
      var n = +m[1], w = b.getBoundingClientRect().width, show = document.createElement('span'), t0 = 0;
      show.setAttribute('aria-hidden', 'true'); b.textContent = ''; b.appendChild(show);
      var sr = document.createElement('span'); sr.className = 'v4-sr'; sr.textContent = real; b.appendChild(sr);
      b.style.display = 'inline-block'; b.style.minWidth = w + 'px';
      (function step(now) {
        if (!t0) t0 = now;
        var t = Math.min(1, Math.max(0, (now - t0 - 450 - k * 120) / 1400)), e = 1 - Math.pow(1 - t, 3);
        show.textContent = Math.round(n * e) + m[2];
        if (t < 1) requestAnimationFrame(step); else { b.textContent = real; b.style.display = b.style.minWidth = ''; }
      })(performance.now());
    });
    /* B. the departures' line draws in once, as it comes into view */
    var tl = document.querySelector('.v4-tl');
    if (tl && html.classList.contains('v4-tld')) {
      var io = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { tl.classList.add('is-in'); io.disconnect(); } }, { threshold: 0.3 });
      io.observe(tl);
      tl.querySelectorAll('li').forEach(function (li, k) { var b = li.querySelector('b'), s = li.querySelector('span');
        if (b) b.style.transitionDelay = (k * 0.12) + 's'; if (s) s.style.transitionDelay = (0.4 + k * 0.12) + 's'; });
      window.addEventListener('beforeprint', function () { tl.classList.add('is-in'); });
    }
    /* A. each held photograph comes slowly closer as the visitor reads about its trip */
    var trips = [].slice.call(document.querySelectorAll('.v2-fb-step:not(.v2-fb-intro)'));
    var shots = [].slice.call(document.querySelectorAll('.v2-fb-shot picture')), raf = 0;
    if (!still && trips.length && shots.length) {
      var tick = function () {
        raf = 0;
        var mid = window.innerHeight * 0.5;
        trips.forEach(function (t, k) {
          if (!shots[k]) return;
          var r = t.getBoundingClientRect(), u = Math.min(1, Math.max(0, (mid - r.top) / Math.max(1, r.height)));
          shots[k].style.transform = 'scale(' + (1 + 0.06 * u).toFixed(4) + ')';
        });
      };
      window.addEventListener('scroll', function () { if (!raf) raf = requestAnimationFrame(tick); }, { passive: true });
      window.addEventListener('resize', function () { if (!raf) raf = requestAnimationFrame(tick); });
      tick();
    }
    /* A. (the card tilt and its cursor light were dropped in B2: the cards stay calm) */
  });
})();"""
HFIG = ("<!--v4p:fig-->", "<!--/v4p:fig-->")
TL = ("<!--v4p:tl-->", "<!--/v4p:tl-->")
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def home_markup(html):
    """B on the home page: the opening's figures and every departure on one line of months. Both are read from the
    site at each build (the feed's episode count, the podcast page's countries, the departures listed on this page)
    and written between marks, so a second run writes the same bytes."""
    import calendar
    import html as H
    pod = open(os.path.join(V4, "podcast.html"), encoding="utf-8").read()
    mc = re.search(r'<b>(\d+)</b><span>Countries', pod)
    deps = re.findall(r'<a class="v2-dep" href="[^"]*" data-place="([a-z]+)" data-month="(\d{4})-(\d{2})">'
                      r'<span class="v2-dep-trip"><b>([^<]+)</b>(?: <em>([^<]+)</em>)?</span><span data-l="Dates">([^<]+)</span>', html)
    # the departures on the season line (tools/v4_home_departures.py) draw their own line; only their places count
    season = re.findall(r'<li class="sl-row(?: plan)?" data-dest="([a-z]+)"', html)
    if season and not deps:
        deps = [(d,) for d in season]
    if not mc or not deps:
        raise SystemExit("v4_polish: index.html: the figures' or the departures' source is not there")
    figs = [(str(feed_count()), "Conversations"), (mc.group(1), "Countries listening"), (str(len({d[0] for d in deps})), "Destinations")]
    fig = (HFIG[0] + '<ul class="v4-hfig">' + "".join('<li><b>%s</b><span>%s</span></li>' % f for f in figs) + "</ul>" + HFIG[1])
    html = re.sub(re.escape(HFIG[0]) + r".*?" + re.escape(HFIG[1]), "", html, flags=re.S)
    # the figures sat in the old hero; the opening that replaced it (tools/v4_home_opening.py) has the season instead
    m = re.search(r'(<header class="kit-hero v2-home-hero".*?<div class="kit-actions">.*?</div>)', html, re.S)
    if m:
        html = html[:m.end()] + fig + html[m.end():]
    elif 'id="held"' not in html:
        raise SystemExit("v4_polish: index.html: the opening's actions are not there")
    if season:
        return re.sub(re.escape(TL[0]) + r".*?" + re.escape(TL[1]) + "\n  ", "", html, flags=re.S)
    # the line of months: from the first departure's month to the last's
    rows = []
    for place, yy, mm, name, tour, dates in deps:
        y, mo = int(yy), int(mm)
        dm = re.match(r"(\d+) to (\d+) [A-Z][a-z]{2} \d{4}$", dates)
        # a departure that runs into the next month: 25 Apr to 4 May 2027
        dx = re.match(r"(\d+) [A-Z][a-z]{2} to (\d+) ([A-Z][a-z]{2}) \d{4}$", dates)
        if dm:
            a, b, mb = int(dm.group(1)), int(dm.group(2)), y * 12 + mo - 1; plan = False
        elif dx:
            a, b = int(dx.group(1)), int(dx.group(2)); plan = False
            mb = y * 12 + mo - 1 + (MONTHS.index(dx.group(3)) - (mo - 1)) % 12
        else:
            a, b, mb = 1, calendar.monthrange(y, mo)[1], y * 12 + mo - 1; plan = True
        rows.append((y * 12 + mo - 1, a, b, plan, name + (", " + tour.lower() if tour else ""), H.unescape(dates), mb))
    m0 = min(r[0] for r in rows); m1 = max(r[6] for r in rows); n = m1 - m0 + 1
    def pos(mi, day):
        y, mo = divmod(mi, 12)
        return 100.0 * ((mi - m0) + (day - 1) / calendar.monthrange(y, mo + 1)[1]) / n
    lis = []
    for mi, a, b, plan, label, dates, mb in rows:
        x0 = pos(mi, a); x1 = pos(mb, b + 1); right = x1 > 72
        lab = ('<span style="%s">%s<em>%s</em></span>' % (
            ("right:calc(%.2f%% + 10px)" % (100 - x0)) if right else ("left:calc(%.2f%% + 10px)" % x1), H.escape(label), H.escape(dates)))
        lis.append('<li%s><b style="left:%.2f%%;width:%.2f%%"></b>%s</li>' % (' class="is-plan"' if plan else "", x0, x1 - x0, lab))
    ax = []
    for mi in range(m0, m1 + 1):
        y, mo = divmod(mi, 12)
        ax.append("<span>%s%s</span>" % (MONTHS[mo], "<i> %d</i>" % y if mi == m0 or mo == 0 else ""))
    tl = (TL[0] + '<div class="v4-tl" aria-hidden="true"><ol>' + "".join(lis) + '</ol><div class="v4-tl-ax" style="grid-template-columns:repeat(%d,1fr)">' % n
          + "".join(ax) + "</div></div>" + TL[1])
    html = re.sub(re.escape(TL[0]) + r".*?" + re.escape(TL[1]) + "\n  ", "", html, flags=re.S)
    anchor = '<p class="v2-found" data-found'
    if html.count(anchor) != 1:
        raise SystemExit("v4_polish: index.html: the departures' place is not there")
    return html.replace(anchor, tl + "\n  " + anchor, 1)

PAGES = {
    "podcast.html": (
        ".v2-pod-hero .kit-stats{gap:var(--sp-3) clamp(2.2rem,5vw,4rem);max-width:48rem;flex-wrap:nowrap}"
        ".v2-pod-hero .kit-stat b{-webkit-text-stroke:0;-webkit-text-fill-color:var(--white);color:var(--white);"
        "font-family:var(--font-display);font-weight:700;font-size:clamp(2rem,4.2vw,3.25rem);line-height:1;"
        "letter-spacing:-.02em;font-variant-numeric:tabular-nums}"
        ".v2-pod-hero .kit-stat span{color:var(--gray-light);margin-top:.55rem}"
        # a phone: the three on one row with even gaps (space-between left 20px on one side, 79px on the other) and
        # the figures never under 1.6rem (owner, 20 Oct 2026; audit 22 Dec 2026, 7.6)
        "@media (max-width:560px){.v2-pod-hero .kit-stats{gap:.4rem clamp(1.1rem,5.5vw,2rem);justify-content:flex-start}"
        ".v2-pod-hero .kit-stat b{font-size:clamp(1.6rem,7vw,1.9rem)}}"
        "html.v4-rows .v4-voices p span{display:inline-block;will-change:transform}"
        "html.v4-rows .v4-voices span + span::before{white-space:pre}"
        "html.v4-scrub .v2-pull .v4w{color:var(--edge-hi);transition:color .45s var(--ease)}"
        "html.v4-scrub .v2-pull .v4w.on{color:var(--white)}"
    ),
    "library.html": (
        # the chart arrives: the bars grow from the baseline, the dots settle on them, the longest's marker draws
        "@keyframes v4p-rise{from{transform:scaleY(0)}}"
        "@keyframes v4p-dots{from{opacity:0;transform:translateY(14px)}}"
        "@keyframes v4p-mark{from{transform:scaleY(0)}}"
        "@keyframes v4p-guide{from{transform:scaleX(0)}}"
        "@keyframes v4p-fade{from{opacity:0}}"
        "html.v4-grow .dk-tg-library{will-change:transform}"
        "html.v4-grow .dk-tg-library .d{transform-box:fill-box;transform-origin:50% 100%;animation:v4p-rise 1.4s var(--ease) .2s both}"
        "html.v4-grow .dk-tg-library path[stroke-width]{animation:v4p-dots .9s var(--ease) 1s both}"
        "html.v4-grow .dk-tg-library .a{transform-box:fill-box;transform-origin:50% 100%;animation:v4p-mark .8s var(--ease) 1.4s both}"
        "html.v4-grow .dk-tg-library .g{transform-box:fill-box;transform-origin:100% 50%;animation:v4p-guide .8s var(--ease) 1.8s both}"
        "html.v4-grow .dk-tg-library :is(.fa,.val){animation:v4p-fade .6s var(--ease) 2.1s both}"
        # the tiles lean towards the mouse, a soft light where it is
        "html.v4-tilt .v2-tiles .tile .shot{position:relative;transform:perspective(800px) translateY(var(--ty,0px)) rotateX(var(--rx,0deg)) rotateY(var(--ry,0deg));"
        "transition:transform .6s var(--ease),box-shadow .4s var(--ease)}"
        "html.v4-tilt .v2-tiles .tile:is(:hover,:focus-visible) .shot{--ty:-4px;transition:transform .18s var(--ease),box-shadow .4s var(--ease)}"
        "html.v4-tilt .v2-tiles .tile .shot::after{content:\"\";position:absolute;inset:0;pointer-events:none;opacity:0;"
        "background:radial-gradient(60% 60% at var(--mx,50%) var(--my,50%),rgba(246,244,244,.14),transparent 70%);transition:opacity .4s var(--ease)}"
        "html.v4-tilt .v2-tiles .tile:hover .shot::after{opacity:1}"
    "html.v4-land body{opacity:0}"
    # the series' introduction (v2-library.js): its drawing, then its words and figures
    ".v4-sx{display:grid;grid-template-columns:minmax(220px,340px) minmax(0,1fr);gap:clamp(1.5rem,4vw,3.5rem);align-items:center;"
    "margin:0 0 var(--sp-5);padding-bottom:var(--sp-5);border-bottom:1px solid var(--line)}"
    ".v4-sx[hidden]{display:none}"
    ".v4-sx-art{border-radius:12px;overflow:hidden;box-shadow:0 18px 50px rgba(0,0,0,.45);aspect-ratio:200/138;background:var(--card)}"
    ".v4-sx-art svg{width:100%;height:100%;display:block}"
    ".v4-sx-k{font-size:.72rem;letter-spacing:.18em;text-transform:uppercase;color:var(--orange);margin:0 0 .7rem}"
    ".v4-sx-h{font-family:var(--font-display);font-weight:700;font-size:clamp(2.4rem,5vw,4rem);line-height:1.02;margin:0 0 .9rem;color:var(--white)}"
    ".v4-sx-q{font-size:clamp(1.05rem,1.5vw,1.3rem);line-height:1.5;color:var(--gray-light);margin:0 0 1.6rem;max-width:34ch}"
    ".v4-sx-n{display:flex;flex-wrap:wrap;gap:1.2rem clamp(1.6rem,4vw,3rem);margin:0 0 1.6rem;padding-top:1.1rem;border-top:1px solid var(--line);max-width:34rem}"
    ".v4-sx-n b{display:block;font-family:var(--font-display);font-weight:700;font-size:clamp(1.6rem,2.6vw,2.2rem);line-height:1;color:var(--white);font-variant-numeric:tabular-nums}"
    ".v4-sx-n span{display:block;margin-top:.45rem;font-size:.72rem;letter-spacing:.14em;text-transform:uppercase;color:var(--gray)}"
    ".v4-sx-a{color:var(--white);text-decoration:none;border-bottom:1px solid var(--orange);padding-bottom:.2rem;font-weight:600;"
    "transition:color .3s var(--ease)}"
    ".v4-sx-a:hover{color:var(--orange)}"
    "@media (max-width:760px){.v4-sx{grid-template-columns:1fr}}"
    ),
}
PAGES["knowledge-base.html"] = KB_HUB_CSS
SCRIPTS = {"podcast.html": POD_JS, "library.html": LIB_JS, "knowledge-base.html": KB_HUB_JS}
for _f in sorted(os.listdir(os.path.join(V4, "knowledge-base"))):
    if _f.endswith(".html"):
        PAGES["knowledge-base/" + _f] = KB_CAT_CSS
        SCRIPTS["knowledge-base/" + _f] = KB_CAT_JS
# the encyclopedia's answers are knowledge base pages too (owner, 21 Oct: the answer page's opening "barely has
# any immersive and responsive features that we applied on other pages"): the same polish; not the A to Z or
# the Atlas, which have openings of their own
_enc = os.path.join(V4, "knowledge-base", "encyclopedia")
for _f in sorted(os.listdir(_enc)) if os.path.isdir(_enc) else []:
    if _f.endswith(".html") and _f not in ("index.html", "atlas.html"):
        PAGES["knowledge-base/encyclopedia/" + _f] = KB_CAT_CSS
        SCRIPTS["knowledge-base/encyclopedia/" + _f] = KB_CAT_JS
PAGES["tags.html"], SCRIPTS["tags.html"] = TG_HUB_CSS, TG_HUB_JS
PAGES["index.html"], SCRIPTS["index.html"] = HOME_CSS, HOME_JS
PAGES["about.html"], SCRIPTS["about.html"] = ABOUT_CSS, ABOUT_JS
PAGES["mission.html"], SCRIPTS["mission.html"] = MISSION_CSS, MISSION_JS
for _f in LEGAL:
    PAGES[_f], SCRIPTS[_f] = TOC_CSS, TOC_JS
for _f in sorted(os.listdir(os.path.join(V4, "tags"))):
    if _f.endswith(".html"):
        PAGES["tags/" + _f], SCRIPTS["tags/" + _f] = TG_CSS, TG_JS


def series_intro():
    """window.V4_SX for the library's series introduction (v2-library.js): each library series' question and
    knowledge base page, read from the knowledge base page's own panels; the question in sentence case. Every
    series must be found, or this stops."""
    import html as H
    import json
    kb = open(os.path.join(V4, "knowledge-base.html"), encoding="utf-8").read()
    lib = open(os.path.join(V4, "library.html"), encoding="utf-8").read()
    K = {m.group(1): H.unescape(m.group(2)) for m in re.finditer(
        r'<a class="clb-topic" href="knowledge-base/([a-z0-9-]+)\.html"><span>[^<]*</span><b>\d+</b><span class="v4-q">([^<]*)</span>', kb)}
    out = {}
    for t in (H.unescape(x) for x in re.findall(r'<a class="tile[^"]*" href="[^"]*" data-t="([^"]*)"', lib)):
        w = re.sub(r"[^a-z0-9 ]", "", t.lower().replace("&", " ")).split()
        hit = [x for x in ("-".join(w), "-".join(y for y in w if y != "and")) if x in K]
        if not hit:
            raise SystemExit("v4_polish: the library series %r has no knowledge base panel" % t)
        q = K[hit[0]].lower()
        q = re.sub(r"\bi\b", "I", q[:1].upper() + q[1:])
        out[t] = {"q": q, "u": "knowledge-base/%s.html" % hit[0]}
    return "window.V4_SX=" + json.dumps(out, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + ";\n"


# (wrong, right) in the text of every v4 page that has it (the pages their own generators own are left to them)
TEXT_FIXES = [
    # the episode description lost its maker's name; the episode's own title gives it
    ("the innovative designer from .", "the innovative designer from AirDesign."),
    ("Took It\u2019s First Steps", "Took Its First Steps"),
]
# About's India card showed the home page's India photograph: no photograph twice on the site (owner, 21 Oct)
ABOUT_INDIA = ('<picture><source srcset="../../assets/images/himalayas-1.webp" type="image/webp"><img width="1600" height="1200" '
               'src="../../assets/images/himalayas-1.jpg" alt="Paraglider over snow-capped Himalayan peaks" loading="lazy"></picture>',
               '<picture><source srcset="../../assets/destinations/india/gallery/red-wing.webp" type="image/webp"><img width="1400" '
               'height="933" src="../../assets/destinations/india/gallery/red-wing.jpg" alt="A pilot on a red wing turning over steep snow" '
               'loading="lazy"></picture>')


def feed_count():
    """The episode count (owner, 17 Nov 2026: 86, then the library's; tools/data/v4_facts.json): the conversations as
    tools/v4_counts.py counts them from episode-meta.json, the one count every page states (audit 2.1); today the
    numbered episodes, 86."""
    import v4_counts
    return v4_counts.conversations()


def words(n):
    ones = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
    tens = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
    if n < 20:
        return ones[n]
    if n < 100:
        return tens[n // 10] + ("" if n % 10 == 0 else "-" + ones[n % 10])
    return str(n)


def episode_count(rel, html):
    """Pages that counted every episode page (93, with the YouTube-only videos) give the feed's count: the sitemap
    its numbered episodes, Mission its conversations (tools/v4_counts.py, which tools/v4_build.py runs again after
    the passes, fills both)."""
    import v4_counts
    n = v4_counts.episodes() if rel == "sitemap.html" else feed_count()
    if rel == "sitemap.html":
        html = re.sub(r"(13 series &middot; )\d+( episodes)", lambda m: m.group(1) + str(n) + m.group(2), html)
        html = re.sub(r'("sub": "13 series, )\d+( episodes")', lambda m: m.group(1) + str(n) + m.group(2), html)
    if rel == "mission.html":
        num = r"(?:Twenty|Thirty|Forty|Fifty|Sixty|Seventy|Eighty|Ninety)(?:[ -](?:one|two|three|four|five|six|seven|eight|nine))?"
        html = re.sub(num + r" conversations( with designers| is a lot of ground)",
                      lambda m: words(n).capitalize() + " conversations" + m.group(1), html)
    return html


def transcripts(rel, html):
    """A topic page promised a full transcript for every conversation; its own answer below gives the count."""
    if rel == "tags.html":
        return html.replace(" Every episode carries a full transcript.</p>", "</p>")
    m = re.search(r"(\d+) conversations tagged [^,<]+, (\d+) of them with a complete transcript", html)
    if m and int(m.group(2)) < int(m.group(1)):
        html = html.replace('<p class="kit-intro">%s conversations, every one with a full transcript.</p>' % m.group(1),
                            '<p class="kit-intro">%s conversations, %s.</p>' % (m.group(1), "%s with a full transcript" % m.group(2)
                                                                           if int(m.group(2)) else "no transcript yet"))
    return html


def corrections():
    import glob
    n = 0
    for p in glob.glob(os.path.join(V4, "**", "*.html"), recursive=True):
        rel = os.path.relpath(p, V4).replace(os.sep, "/")
        if rel.startswith(("samples/", "src/")) or re.match(r"(record-|expeditions)", rel):
            continue
        html = open(p, encoding="utf-8").read()
        # the page's own words only: the head (description, og:description) must stay the live page's (the switch-over checks it)
        cut = html.find("</head>") + 1 if "</head>" in html else 0
        body = html[cut:]
        for a, b in TEXT_FIXES:
            body = body.replace(a, b)
        out = html[:cut] + body
        if rel == "tags.html" or rel.startswith("tags/"):
            out = transcripts(rel, out)
        if rel == "about.html":
            out = out.replace(*ABOUT_INDIA)
        if rel in ("sitemap.html", "mission.html"):
            out = out[:cut] + episode_count(rel, out[cut:])
        if out != html:
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(out)
            n += 1
    print("v4_polish: corrections on %d pages" % n)


# The Apple Podcasts mark (owner, 26 Oct 2026: "correct apple podcast icon everywhere"): the live pages draw a
# made-up figure in a circle; v4 uses Apple's own glyph, one colour, from Simple Icons (CC0, simple-icons 13.21.0).
APPLE_OLD = "M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20Zm0 3.5a3.6 3.6 0 0 1 3.6 3.6c0 1.3-.7 2.4-1.7 3.1v.1c1.2.7 2 2 2 3.5a1 1 0 1 1-2 0c0-1.2-1-2.2-2.2-2.2h-.4c-1.2 0-2.2 1-2.2 2.2a1 1 0 1 1-2 0c0-1.5.8-2.8 2-3.5v-.1c-1-.7-1.7-1.8-1.7-3.1A3.6 3.6 0 0 1 12 5.5Z"
APPLE_NEW = "M5.34 0A5.328 5.328 0 000 5.34v13.32A5.328 5.328 0 005.34 24h13.32A5.328 5.328 0 0024 18.66V5.34A5.328 5.328 0 0018.66 0zm6.525 2.568c2.336 0 4.448.902 6.056 2.587 1.224 1.272 1.912 2.619 2.264 4.392.12.59.12 2.2.007 2.864a8.506 8.506 0 01-3.24 5.296c-.608.46-2.096 1.261-2.336 1.261-.088 0-.096-.091-.056-.46.072-.592.144-.715.48-.856.536-.224 1.448-.874 2.008-1.435a7.644 7.644 0 002.008-3.536c.208-.824.184-2.656-.048-3.504-.728-2.696-2.928-4.792-5.624-5.352-.784-.16-2.208-.16-3 0-2.728.56-4.984 2.76-5.672 5.528-.184.752-.184 2.584 0 3.336.456 1.832 1.64 3.512 3.192 4.512.304.2.672.408.824.472.336.144.408.264.472.856.04.36.03.464-.056.464-.056 0-.464-.176-.896-.384l-.04-.03c-2.472-1.216-4.056-3.274-4.632-6.012-.144-.706-.168-2.392-.03-3.04.36-1.74 1.048-3.1 2.192-4.304 1.648-1.737 3.768-2.656 6.128-2.656zm.134 2.81c.409.004.803.04 1.106.106 2.784.62 4.76 3.408 4.376 6.174-.152 1.114-.536 2.03-1.216 2.88-.336.43-1.152 1.15-1.296 1.15-.023 0-.048-.272-.048-.603v-.605l.416-.496c1.568-1.878 1.456-4.502-.256-6.224-.664-.67-1.432-1.064-2.424-1.246-.64-.118-.776-.118-1.448-.008-1.02.167-1.81.562-2.512 1.256-1.72 1.704-1.832 4.342-.264 6.222l.413.496v.608c0 .336-.027.608-.06.608-.03 0-.264-.16-.512-.36l-.034-.011c-.832-.664-1.568-1.842-1.872-2.997-.184-.698-.184-2.024.008-2.72.504-1.878 1.888-3.335 3.808-4.019.41-.145 1.133-.22 1.814-.211zm-.13 2.99c.31 0 .62.06.844.178.488.253.888.745 1.04 1.259.464 1.578-1.208 2.96-2.72 2.254h-.015c-.712-.331-1.096-.956-1.104-1.77 0-.733.408-1.371 1.112-1.745.224-.117.534-.176.844-.176zm-.011 4.728c.988-.004 1.706.349 1.97.97.198.464.124 1.932-.218 4.302-.232 1.656-.36 2.074-.68 2.356-.44.39-1.064.498-1.656.288h-.003c-.716-.257-.87-.605-1.164-2.644-.341-2.37-.416-3.838-.218-4.302.262-.616.974-.966 1.97-.97z"


def main():
    corrections()
    for rel, css in PAGES.items():
        p = os.path.join(V4, rel)
        html = open(p, encoding="utf-8").read()
        html = re.sub(r"<!--v4p:polish-->.*?<!--/v4p:polish-->\n", "", html, flags=re.S)
        if html.count("<!-- site-schema -->") != 1:
            raise SystemExit("v4_polish: no single <!-- site-schema --> in " + rel)
        html = html.replace("<!-- site-schema -->",
                            "<!--v4p:polish--><style>%s</style>%s<!--/v4p:polish-->\n<!-- site-schema -->"
                            % (css, "<script>%s</script>" % ((series_intro() if rel == "library.html" else "") + SCRIPTS[rel])
                               if rel in SCRIPTS else ""), 1)
        if rel == "about.html":
            html = about_markup(html)
        if rel == "mission.html" or rel in LEGAL:
            html = text_markup(rel, html)
        if rel == "index.html":
            html = home_markup(html)
        html = html.replace(APPLE_OLD, APPLE_NEW)
        if rel == "podcast.html" and POD_LOADER[1] not in html:
            if html.count(POD_LOADER[0]) != 1:
                raise SystemExit("v4_polish: podcast.html: the globe loader is not there once")
            html = html.replace(POD_LOADER[0], POD_LOADER[1])
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(html)
        print("v4_polish: " + rel)


if __name__ == "__main__":
    main()
