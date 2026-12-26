/* BRACKETS THAT MOVE (chat 39, 26 Dec 2026; a PREVIEW, not live until the owner says yes).
   Owner, 26 Dec: "there are quite a few of these boxes which have these orange curved bars on the corner, maybe
   these can go around the box in some immersive yet classy fashion upon scrolling or some sort of a movement
   which matches the elegance of the site".
   The boxes: every box whose two orange corners show at rest (the search bar on the home page, kit panels,
   episode portraits, people's photos, the "why" cards, the series box, the About opening's picture). Kit cards,
   whose corners only light on hover, are left alone.
   When such a box first comes well into view, its two corners move once, slowly and eased, and settle back
   exactly where they rest, so the page looks the same before and after:
     draw   (default) the orange line draws out from each corner along the edges until the two halves almost
            meet round the box, then gathers back into the corners (about 2 s).
     glide  the two corners travel half way round the box, each landing on the other's corner (about 1.8 s).
   The line is the bracket's own: its colour, thickness, rounding, glow and strength are read from the corner
   itself, and it is drawn as an outline just above the box while the corners hide. Once per box per visit; never
   while a tab is hidden; none of it under prefers-reduced-motion. With no script the corners simply rest.
   A page chooses the style with data-br="glide" on <html>; data-br-hold (or #br-hold in the address) holds every
   box at one moment of the movement, for still screenshots. */
(function () {
  "use strict";
  var w = window, d = document, root = d.documentElement;
  if (!w.IntersectionObserver || !d.createElementNS) return;
  if (w.matchMedia && w.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  var SEL = ".kit-panel, .ep-search-bar, .ep2-portrait, .v2-person-pic, .why-card, .v4-series, .v2-about-hero .kit-hero-media";
  var NS = "http://www.w3.org/2000/svg";
  var HOLD = root.hasAttribute("data-br-hold") || /br-hold/.test(location.hash);
  var style = function () { return root.getAttribute("data-br") === "glide" ? "glide" : "draw"; };
  var px = function (v) { return parseFloat(v) || 0; };
  var ease = function (t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };

  // the outline through both corners, built from the corners' own look; null if the box has no visible corners
  function trace(box) {
    var a = getComputedStyle(box, "::before"), b = getComputedStyle(box, "::after");
    if (a.content === "none" || b.content === "none" || box.clientWidth < 40 || box.clientHeight < 30) return null;
    var bw = px(a.borderTopWidth) || px(a.borderLeftWidth);
    var op = px(a.opacity);
    if (!bw || op < 0.05 || a.borderTopStyle === "none") return null;
    var arm = px(a.width) + (a.boxSizing === "content-box" ? bw : 0);
    var x0 = px(a.left) + bw / 2, y0 = px(a.top) + bw / 2;
    var x1 = box.clientWidth - px(b.right) - bw / 2, y1 = box.clientHeight - px(b.bottom) - bw / 2;
    var W = x1 - x0, H = y1 - y0;
    var r = Math.max(0, Math.min(px(a.borderTopLeftRadius) - bw / 2, W / 2, H / 2, arm - bw));
    var q = Math.PI * r / 2;                                   // a quarter circle at each corner
    var L = 2 * (W - 2 * r) + 2 * (H - 2 * r) + 4 * q;         // the whole way round
    // the path starts where the top edge leaves the top-left corner and runs clockwise
    var dpath = "M" + (x0 + r) + " " + y0 + "H" + (x1 - r) + (r ? "A" + r + " " + r + " 0 0 1 " + x1 + " " + (y0 + r) : "") +
      "V" + (y1 - r) + (r ? "A" + r + " " + r + " 0 0 1 " + (x1 - r) + " " + y1 : "") +
      "H" + (x0 + r) + (r ? "A" + r + " " + r + " 0 0 1 " + x0 + " " + (y1 - r) : "") +
      "V" + (y0 + r) + (r ? "A" + r + " " + r + " 0 0 1 " + (x0 + r) + " " + y0 : "") + "Z";
    var svg = d.createElementNS(NS, "svg");
    svg.setAttribute("aria-hidden", "true");
    svg.setAttribute("class", "br-trace");
    svg.style.cssText = "position:absolute;left:0;top:0;width:100%;height:100%;overflow:visible;pointer-events:none;" +
      "z-index:" + (a.zIndex === "auto" ? 3 : a.zIndex) + ";opacity:" + op + ";filter:" + (a.filter === "none" ? "none" : a.filter);
    var p = d.createElementNS(NS, "path");
    p.setAttribute("d", dpath);
    p.setAttribute("fill", "none");
    p.setAttribute("stroke", a.borderTopColor);
    p.setAttribute("stroke-width", bw);
    p.setAttribute("stroke-linecap", "butt");
    p.setAttribute("stroke-linejoin", "miter");
    svg.appendChild(p);
    // each corner at rest: a dash centred on the corner, half (arm - bw/2 - r) + q/2 long; the two corners are
    // exactly half the way round from each other
    return { svg: svg, path: p, L: L, h: Math.max(1, arm - bw / 2 - r) + q / 2, s0: L - q / 2 };
  }

  // where the dashes are at moment t (0 to 1); at 0 and 1 they sit exactly on the corners
  function place(t, k, how) {
    var L = k.L, half = L / 2, h = k.h, len, centre;
    if (how === "glide") {
      var e = ease(t);
      centre = k.s0 + e * half;                                  // half way round, clockwise
      len = 2 * h * (1 + 1.6 * Math.sin(Math.PI * e));          // a little longer while it travels
    } else {
      var u = t < 0.47 ? ease(t / 0.47) : t < 0.53 ? 1 : 1 - ease((t - 0.53) / 0.47);
      centre = k.s0;
      len = 2 * h + u * (half * 0.985 - 2 * h);                 // out along both edges, then back
    }
    len = Math.min(len, half - 0.5);
    k.path.setAttribute("stroke-dasharray", len.toFixed(2) + " " + (half - len).toFixed(2));
    k.path.setAttribute("stroke-dashoffset", (len / 2 - centre).toFixed(2));
  }

  var runs = [], raf = 0;
  function run(box) {
    var k = trace(box);
    if (!k) return;
    if (getComputedStyle(box).position === "static") box.style.position = "relative";
    k.box = box; k.how = style(); k.t0 = 0; k.dur = k.how === "glide" ? 1800 : 2000;
    place(0, k, k.how);
    box.appendChild(k.svg);
    box.classList.add("br-run");                                // the corners hide while their outline moves
    if (HOLD) { place(0.3, k, k.how); return; }
    runs.push(k);
    if (!raf) raf = requestAnimationFrame(frame);
  }
  function frame(now) {
    raf = 0;
    for (var i = runs.length - 1; i >= 0; i--) {
      var k = runs[i];
      if (!k.t0) k.t0 = now;
      var t = Math.min(1, (now - k.t0) / k.dur);
      place(t, k, k.how);
      if (t >= 1) { runs.splice(i, 1); settle(k); }
    }
    if (runs.length) raf = requestAnimationFrame(frame);
  }
  // back on the corners: the corners show again and the outline fades as they do (their own fade is 0.25 s)
  function settle(k) {
    k.box.classList.remove("br-run");
    k.svg.style.transition = "opacity .25s";
    requestAnimationFrame(function () { k.svg.style.opacity = "0"; });
    setTimeout(function () { if (k.svg.parentNode) k.svg.parentNode.removeChild(k.svg); }, 400);
  }

  function start() {
    var css = d.createElement("style");
    css.textContent = ".br-run::before,.br-run::after{opacity:0!important;transition:none!important}";
    d.head.appendChild(css);
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        // well into view: over half of it showing, or (a tall box) half the window's height of it
        if (!e.isIntersecting || d.hidden) return;
        if (!HOLD && e.intersectionRatio < 0.55 && e.intersectionRect.height < w.innerHeight * 0.45) return;
        io.unobserve(e.target);
        run(e.target);
      });
    }, { threshold: HOLD ? 0 : [0.1, 0.25, 0.4, 0.55, 0.7], rootMargin: HOLD ? "100000px 0px" : "0px 0px -8% 0px" });
    var boxes = d.querySelectorAll(SEL);
    for (var i = 0; i < boxes.length; i++) io.observe(boxes[i]);
  }
  // after the page has loaded and its opening curtain has lifted, so a box already in view is seen moving
  var go = function () { setTimeout(start, HOLD ? 0 : 900); };
  if (d.readyState === "complete") go(); else w.addEventListener("load", go);
})();
