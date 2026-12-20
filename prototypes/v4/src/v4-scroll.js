/* SCROLL FEEL (chat 35, 17 Dec 2026; live on the home page from 20 Dec, owner's yes in chat 36; tools/v4_scroll.py).
   The owner's spec: a premium event-venue feel, slow, heavy, cinematic, calm. One motion language:
   1. Lenis smooth wheel scroll (lerp .085), only below the hero (the hero scrolls natively). Touch stays native. Anchor links land 70px above their target.
      Stopped while the menu, an episode card or any dialog is open; without Lenis the page scrolls natively.
   2. One IntersectionObserver reveals what is marked: .rv (text rises 36px and fades in, 1.2s), .rv-line
      (a heading drawn up from behind a line, clip-path; its parent is observed), .rv-img (a photo wiped in
      from the bottom while it settles from 1.14 to 1), and count-ups (1.8s, ease-out-quart). --d staggers.
   3. A 2px progress line in the site's orange at the very top.
   4. The pinned header goes compact once the page is 60px down.
   5. The orange lead on each section rule glides right with the scroll and fades away (owner, 20 Dec).
   Only transform, opacity and clip-path move. prefers-reduced-motion: none of this runs. Without script the
   page is exactly as it is now: the hidden states live under html.sp-js, which only this file sets. */
(function () {
  "use strict";
  var w = window, d = document, root = d.documentElement;
  if (w.matchMedia && w.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  if (!("IntersectionObserver" in w)) return;
  root.classList.add("sp-js");

  /* 1. Smooth wheel scroll */
  var lenis = null;
  /* The opening (hero) keeps the browser's own scroll (owner, 17 Dec 2026: the smooth scroll made the hero
     "erratic"; "activate it after the section"). Lenis smooths the wheel only once the hero has scrolled away;
     coming back up, it hands over to the native scroll as the hero returns. */
  function heroEnd() {
    var hero = d.querySelector(":is(.page-wrap,#v4-main)>:is(.kit-hero,header)");
    return hero ? hero.getBoundingClientRect().bottom + w.scrollY : 0;
  }
  function inHero(e) {
    var y = w.scrollY, end = heroEnd() - 1;
    return e && e.deltaY < 0 ? y <= end : y < end;
  }
  if (w.Lenis) {
    lenis = new w.Lenis({
      virtualScroll: function (e) {
        if (!inHero(e)) return true;
        if (lenis && lenis.isScrolling === "smooth") lenis.reset();   // never two scrolls at once
        return false;                                                // the browser scrolls the hero itself
      },
      lerp: 0.085,
      smoothWheel: true,
      syncTouch: false,                  // a finger scrolls natively, as the phone does everywhere else
      anchors: { offset: -70 },
      allowNestedScroll: true,           // a panel that scrolls on its own (search results, the menu) keeps its wheel
      autoRaf: true
    });
    w.spLenis = lenis;
    // anything that covers the page: the menu, an episode card, a dialog, the phone menu, a body lock
    var OPEN = '.v4-menu:not([hidden]), dialog[open], .ep-modal.open, .ep-modal.is-open, .ep-modal-overlay.active,' +
               ' .page-wrap > nav.is-open';
    var stopped = false;
    function covered() {
      if (d.querySelector(OPEN)) return true;
      var b = d.body;
      return !!b && (getComputedStyle(b).overflow === "hidden" || getComputedStyle(root).overflow === "hidden");
    }
    function sync() {
      var c = covered();
      if (c === stopped) return;
      stopped = c;
      if (c) lenis.stop(); else lenis.start();
    }
    var queued = false;
    var later = function () {
      if (queued) return; queued = true;
      requestAnimationFrame(function () { queued = false; sync(); });
    };
    new MutationObserver(later).observe(root, { attributes: true, subtree: true, attributeFilter: ["class", "hidden", "open"] });
    // a scroll lock set as a style on the page itself (inline styles elsewhere change every frame; not watched)
    var lock = new MutationObserver(later);
    lock.observe(root, { attributes: true, attributeFilter: ["style"] });
    if (d.body) lock.observe(d.body, { attributes: true, attributeFilter: ["style"] });
  }

  /* 2. Reveals */
  var EASE_Q = function (t) { return 1 - Math.pow(1 - t, 4); };
  function countUp(el) {
    var txt = el.textContent, m = /-?[\d,]+(\.\d+)?/.exec(txt);
    if (!m) return;
    var end = parseFloat(m[0].replace(/,/g, "")), dec = (m[1] || "").length - (m[1] ? 1 : 0);
    if (!isFinite(end) || end === 0) return;
    var pre = txt.slice(0, m.index), post = txt.slice(m.index + m[0].length), t0 = 0, DUR = 1800;
    var fmt = function (v) { return v.toLocaleString("en-GB", { minimumFractionDigits: dec, maximumFractionDigits: dec }); };
    el.style.fontVariantNumeric = "tabular-nums";
    function step(t) {
      if (!t0) t0 = t;
      var k = Math.min(1, (t - t0) / DUR);
      el.textContent = pre + fmt(end * EASE_Q(k)) + post;
      if (k < 1) requestAnimationFrame(step); else el.textContent = txt;
    }
    requestAnimationFrame(step);
  }
  function show(el) {
    el.classList.add("sp-in");
    el.querySelectorAll(".rv-line").forEach(function (h) { h.classList.add("sp-in"); });
    if (el.matches("[data-count]")) countUp(el);
    el.querySelectorAll("[data-count]").forEach(countUp);
  }
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      if (!e.isIntersecting) return;
      io.unobserve(e.target);
      show(e.target);
    });
  }, { rootMargin: "0px 0px -12% 0px", threshold: 0 });
  function arm() {
    d.querySelectorAll(".rv, .rv-img, [data-count]").forEach(function (el) {
      if (!el.closest(".rv, .rv-img") || el.matches(".rv, .rv-img")) io.observe(el);
    });
    // a heading is clipped, so its parent decides when it shows
    d.querySelectorAll(".rv-line").forEach(function (h) { io.observe(h.parentElement); });
  }
  // printing, or arriving deep in the page by a link: everything already above the fold or passed shows at once
  w.addEventListener("beforeprint", function () { d.querySelectorAll(".rv, .rv-line, .rv-img").forEach(function (el) { el.classList.add("sp-in"); }); });

  /* 3. Progress line, 4. compact header: one scroll listener, one frame each */
  var bar = d.createElement("div");
  bar.className = "sp-progress"; bar.setAttribute("aria-hidden", "true");
  var ticking = false;
  function onScroll() {
    ticking = false;
    var max = root.scrollHeight - w.innerHeight, y = w.scrollY;
    bar.style.transform = "scaleX(" + (max > 0 ? Math.min(1, y / max) : 0).toFixed(4) + ")";
    root.classList.toggle("sp-small", y > 60);
  }
  w.addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
  w.addEventListener("resize", onScroll, { passive: true });

  /* 5. The orange lead on each section rule glides right as its head moves up the screen, its ends soften
     once it moves, and it fades away as the head leaves the top. Only heads below the hero, only on screen. */
  var heads = [], live = new Set(), runQueued = false;
  var ease = function (t) { return t * t * (3 - 2 * t); };
  function run() {
    runQueued = false;
    var vh = w.innerHeight;
    live.forEach(function (h) {
      var r = h.getBoundingClientRect(), line = r.bottom;
      // 0 while the rule sits low on the screen (just arrived), 1 when it reaches the top
      var p = Math.max(0, Math.min(1, (vh * 0.72 - line) / (vh * 0.72)));
      var grow = ease(Math.min(1, p * 3));
      h.style.setProperty("--sp-x", (p * r.width * 0.55).toFixed(1) + "px");
      h.style.setProperty("--sp-w", (2.5 + 4 * grow).toFixed(3) + "rem");
      h.style.setProperty("--sp-s", grow.toFixed(3));
      h.style.setProperty("--sp-a", (1 - ease(Math.max(0, (p - 0.6) / 0.4))).toFixed(3));
    });
  }
  function queueRun() { if (!runQueued) { runQueued = true; requestAnimationFrame(run); } }
  function armHeads() {
    var hero = d.querySelector(":is(.page-wrap,#v4-main)>:is(.kit-hero,header)");
    heads = [].filter.call(d.querySelectorAll(".kit-head:not(.is-center)"), function (h) { return !(hero && hero.contains(h)); });
    var seen = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) live.add(e.target); else live.delete(e.target); });
      queueRun();
    });
    heads.forEach(function (h) { h.classList.add("sp-run"); seen.observe(h); });
    w.addEventListener("scroll", queueRun, { passive: true });
    w.addEventListener("resize", queueRun, { passive: true });
  }

  function init() { d.body.appendChild(bar); onScroll(); arm(); armHeads(); }
  if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", init); else init();
})();
