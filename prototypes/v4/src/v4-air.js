/* AIR (chat 36, 22 Dec 2026; a PREVIEW, not live until the owner says yes). "Material in the air": a few faint
   specks that move the way the air on the page really moves, and that the cursor pushes aside gently.
   The designers' brief (D, E, F, 22 Dec): only where it is true to the page; 20-40 specks of 1-3 px in the
   picture's own light, never pure white; 10-20 px a second; a soft push within about 120 px that eases back
   over a second or two, never a snap, never a pull; fades in after the page settles; only in the opening art,
   fading out as the page scrolls (scroll is only read, never driven); paused in a hidden tab;
   off on phones (no cursor) and under prefers-reduced-motion; with no script the page is simply still; on a
   slow machine it draws fewer specks rather than stuttering.

   A page opts in with data-air="<material>" on its opening (header). Materials:
     isobars  the Meteorology opening: a low with its cold front. Specks circle the low anticlockwise (a
              northern-hemisphere low) and drift slowly inward across the isobars, as surface wind does.
   The low's centre is read from the drawing itself (its innermost isobar), so nothing is placed by hand.

   Owner, 24 Dec 2026 ("yes, but it should gradually fade away after the hero section and not go under any sort of
   text"): the air lives in the opening only; it thins out over the opening's last third and is gone at its edge;
   every line of text (headings, paragraphs, links, buttons, the nav) keeps a clear margin, and the specks fade
   out as they drift towards it.

   Owner, 26 Dec 2026 ("go ahead"): seamless and on phones too. (1) The specks no longer stop at the opening's edge:
   they carry on down the page and thin out to nothing just above the questions (the FAQ); the drawing stays in
   the opening, and the specks still keep clear of every line of text and every card. (2) Phones and tablets get
   the air as well: no cursor is needed (the specks drift on their own) and a finger on the screen parts them the
   way the cursor does; fewer specks (about 26, fewer still on a slow or small device). (3) Everywhere it pauses
   when its stretch of the page is off the screen and in a hidden tab. (4) The glow behind the questions hangs back,
   moving at about five sixths of the page's speed (--air-fy, eased; src/v4-air.css). Under reduced motion none of
   this runs and the page is still. */
(function () {
  "use strict";
  var w = window, d = document;
  var mq = function (q) { return w.matchMedia && w.matchMedia(q).matches; };
  d.documentElement.classList.add("air-page");
  if (mq("(prefers-reduced-motion: reduce)")) return;
  var PHONE = !mq("(hover: hover) and (pointer: fine)") || w.innerWidth < 760;
  var SLOW = (navigator.hardwareConcurrency || 8) <= 4 || (navigator.deviceMemory || 8) <= 4;
  var COUNT = PHONE ? (SLOW ? 16 : 26) : (SLOW ? 40 : 60);

  function isobars(host) {
    var svg = host.querySelector("svg.kbd-hero");
    var core = svg && svg.querySelector("path");
    if (!svg || !core || !svg.getScreenCTM) return null;
    // one canvas for the whole page (owner, 22 Dec: "throughout the page"): fixed to the window, behind the
    // content, so solid cards and bands hide it and the air shows only where the page is open
    var cv = d.createElement("canvas");
    cv.className = "air-canvas"; cv.setAttribute("aria-hidden", "true");
    cv.style.cssText = "position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:-1";
    // (one canvas fixed to the window; the specks are drawn only where the opening is)
    d.body.appendChild(cv);
    var ctx = cv.getContext("2d");
    var specks = [];
    var W = 0, H = 0, dpr = 1, cx = 0, cy = 0, sq = 1.2, heroTop = 0, heroEnd = 0, zoneEnd = 0, fadeFrom = 0, words = [];
    var PAD = PHONE ? 14 : 22, SOFT = PHONE ? 22 : 34;  // clear margin round text, then a soft edge
    // where the air ends: just above the questions (the FAQ), else at the opening's edge
    var faq = d.querySelector("#questions .faq, #questions");
    // every box of words (and every card) from the opening down to the questions, and the nav, in page coordinates
    function readWords() {
      words = [];
      var els = d.querySelectorAll(".page-wrap>nav, nav.v2-nav-pinned, main :is(h1,h2,h3,h4,p,a,button,li,dt,dd,figcaption,label,.kit-kicker,.kicker,span,.series-card,.cardx,.kit-card)");
      for (var i = 0; i < els.length; i++) {
        var el = els[i];
        if (el.closest("svg") || !el.textContent.trim()) continue;
        var r = el.getBoundingClientRect();
        if (!r.width || !r.height) continue;
        var t = r.top + w.scrollY, b = r.bottom + w.scrollY;
        if (b < heroTop - 120 || t > zoneEnd + 120) continue;   // outside the air's stretch: never in the way
        words.push([r.left, t, r.right, b]);
      }
    }
    // 1 in the open, 0 inside a word's margin, a soft ramp between
    function clear(px, py) {
      var a = 1;
      for (var i = 0; i < words.length; i++) {
        var b = words[i];
        var dx = Math.max(b[0] - px, 0, px - b[2]), dy = Math.max(b[1] - py, 0, py - b[3]);
        var dist = Math.sqrt(dx * dx + dy * dy);
        if (dist < PAD) return 0;
        if (dist < PAD + SOFT) a = Math.min(a, (dist - PAD) / SOFT);
      }
      return a;
    }
    function measure() {
      dpr = Math.min(2, w.devicePixelRatio || 1);
      W = w.innerWidth; H = w.innerHeight;
      cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
      // the low's centre and the isobars' shape, from the innermost ring, in page coordinates
      var b = core.getBBox(), m = core.getScreenCTM();
      if (!m) return;
      var p = svg.createSVGPoint();
      p.x = b.x + b.width / 2; p.y = b.y + b.height / 2;
      var c = p.matrixTransform(m);
      cx = c.x; cy = c.y + w.scrollY;
      sq = Math.sqrt(Math.max(1, Math.min(2.2, b.width / b.height)));
      var hr = host.getBoundingClientRect();
      heroTop = hr.top + w.scrollY; heroEnd = hr.bottom + w.scrollY;
      zoneEnd = heroEnd;
      if (faq) { var fr = faq.getBoundingClientRect(); zoneEnd = Math.max(heroEnd, fr.top + w.scrollY - (PHONE ? 24 : 48)); }
      // full strength through the opening and a little past it, then thinning to nothing at zoneEnd
      fadeFrom = zoneEnd > heroEnd ? heroEnd + (zoneEnd - heroEnd) * 0.3 : heroEnd - (heroEnd - heroTop) / 3;
      readWords();
      if (!specks.length) for (var i = 0; i < COUNT; i++) specks.push(spawn({}, true));
    }
    function spawn(s, fresh) {
      // anywhere in the air's stretch (the part of it in the window), in page coordinates; a new one fades in
      var y0 = Math.max(heroTop, w.scrollY), y1 = Math.min(zoneEnd, w.scrollY + H);
      if (y1 <= y0) { y0 = heroTop; y1 = zoneEnd; }
      s.x = Math.random() * W; s.y = y0 + Math.random() * (y1 - y0);
      s.z = Math.random();                              // depth: 0 far, 1 near
      s.size = 0.9 + s.z * 1.8;
      s.alpha = 0.18 + s.z * 0.32;
      s.v = 10 + s.z * 9;                               // px a second
      s.dx = 0; s.dy = 0;                               // the cursor's push, eased
      s.life = fresh ? 0.6 + Math.random() * 0.4 : 0;
      return s;
    }
    return {
      measure: measure,
      // is any of the air's stretch on the screen?
      seen: function () { var top = w.scrollY; return zoneEnd > top && heroTop < top + H; },
      clear: function () { ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, cv.width, cv.height); },
      step: function (dt, mx, my, fade) {
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        ctx.clearRect(0, 0, W, H);
        var top = w.scrollY;
        if (zoneEnd - top <= 0) return;                 // the air's stretch is above the window: nothing to draw
        ctx.fillStyle = "#dfe3ea";                      // the isobars' own colour
        for (var k = 0; k < specks.length; k++) {
          var s = specks[k];
          // the wind round a northern-hemisphere low: anticlockwise, crossing the isobars inward about 20 degrees
          var ux = (s.x - cx) / sq, uy = (s.y - cy) * sq, r = Math.sqrt(ux * ux + uy * uy);
          if (r < 36) { spawn(s, false); continue; }
          var tx = uy / r, ty = -ux / r, ix = -ux / r, iy = -uy / r;
          s.x += (tx * 0.94 + ix * 0.34) * s.v * dt * sq;
          s.y += (ty * 0.94 + iy * 0.34) * s.v * dt / sq;
          var vx = s.x, vy = s.y - top;                 // where it is in the window
          if (vx < -20 || vy < -20 || vx > W + 20 || vy > H + 20) { spawn(s, false); continue; }
          s.life = Math.min(1, s.life + dt / 1.6);
          // the cursor (or a finger) pushes within 120 px (90 on a phone), and the push eases back over about a second
          var R = PHONE ? 90 : 120;
          var px = 0, py = 0, ddx = vx - mx, ddy = vy - my, dist = Math.sqrt(ddx * ddx + ddy * ddy);
          if (dist < R && dist > 0.1) { var f = (R - dist) / R * 46 * (0.6 + s.z * 0.6); px = ddx / dist * f; py = ddy / dist * f; }
          var ease = 1 - Math.exp(-dt / 0.45);
          s.dx += (px - s.dx) * ease; s.dy += (py - s.dy) * ease;
          vx += s.dx; vy += s.dy;
          // from the opening down to just above the questions: full at first, thinning to nothing at zoneEnd; never on text
          if (s.y > zoneEnd || s.y < heroTop) { spawn(s, false); continue; }
          var zone = s.y < fadeFrom ? 1 : Math.max(0, (zoneEnd - s.y) / (zoneEnd - fadeFrom));
          zone *= zone * (3 - 2 * zone);                // a soft, eased fade rather than a straight ramp
          zone *= clear(vx, vy + top);
          var a = s.alpha * s.life * zone * fade;
          if (a < 0.01) continue;
          ctx.globalAlpha = a;
          ctx.beginPath(); ctx.arc(vx, vy, s.size, 0, Math.PI * 2); ctx.fill();
        }
      },
      // for still screenshots (#air-hold or data-air-hold on <html>): one still frame of specks over the whole
      // stretch, on a canvas laid over the page instead of fixed to the window
      hold: function () {
        var dh = Math.ceil(zoneEnd);
        cv.style.cssText = "position:absolute;left:0;top:0;width:" + W + "px;height:" + dh + "px;pointer-events:none;z-index:-1";
        cv.width = Math.round(W * dpr); cv.height = Math.round(dh * dpr);
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        ctx.fillStyle = "#dfe3ea";
        var n = Math.round(COUNT * (zoneEnd - heroTop) / Math.max(1, H));
        for (var i = 0; i < n; i++) {
          var s = spawn({}, true); s.y = heroTop + Math.random() * (zoneEnd - heroTop);
          var zone = s.y < fadeFrom ? 1 : Math.max(0, (zoneEnd - s.y) / (zoneEnd - fadeFrom));
          zone *= zone * (3 - 2 * zone);
          var a = s.alpha * zone * clear(s.x, s.y);
          if (a < 0.01) continue;
          ctx.globalAlpha = a; ctx.beginPath(); ctx.arc(s.x, s.y, s.size, 0, Math.PI * 2); ctx.fill();
        }
      },
      thin: function () { if (specks.length > 10) specks.length = Math.round(specks.length * 0.75); }
    };
  }

  var MATERIALS = { isobars: isobars };

  function start() {
    var host = d.querySelector("[data-air]");
    var make = host && MATERIALS[host.getAttribute("data-air")];
    var air = make && make(host);
    if (!air) return;
    air.measure();
    if (d.documentElement.hasAttribute("data-air-hold") || /air-hold/.test(location.hash)) {
      setTimeout(function () { air.measure(); air.hold(); }, 600); return;
    }
    var mx = -1e4, my = -1e4, raf = 0, last = 0, born = performance.now(), slow = 0;
    // a mouse pushes while it moves; a finger pushes while it is on the screen, and lets go when it lifts
    w.addEventListener("pointermove", function (e) { mx = e.clientX; my = e.clientY; }, { passive: true });
    w.addEventListener("pointerdown", function (e) { mx = e.clientX; my = e.clientY; }, { passive: true });
    var away = function (e) { if (!e || e.pointerType !== "mouse") mx = my = -1e4; };
    w.addEventListener("pointerup", away, { passive: true });
    w.addEventListener("pointercancel", away, { passive: true });
    d.addEventListener("pointerleave", function () { mx = my = -1e4; });
    w.addEventListener("resize", function () { air.measure(); hang(); }, { passive: true });   // the specks stay
    setTimeout(function () { air.measure(); }, 2500);   // fonts and images settled: read the words' boxes again
    d.addEventListener("visibilitychange", wake);
    w.addEventListener("scroll", function () { wake(); hang(); }, { passive: true });
    function wake() { if (!d.hidden && !raf && air.seen()) { last = 0; raf = requestAnimationFrame(frame); } }
    function frame(t) {
      raf = 0;
      if (d.hidden) return;                             // paused in a hidden tab
      if (!air.seen()) { air.clear(); return; }         // paused while its stretch of the page is off the screen
      var dt = last ? Math.min(0.05, (t - last) / 1000) : 0;
      if (last && t - last > 34) { if (++slow > 20) { air.thin(); slow = 0; } } else if (slow > 0) slow--;
      last = t;
      air.step(dt, mx, my, Math.max(0, Math.min(1, (t - born - 1500) / 1500)));   // fades in after the page settles
      raf = requestAnimationFrame(frame);
    }
    wake();

    // the glow behind the questions hangs back: it moves at about five sixths of the page's speed, eased so it
    // glides rather than steps; at most 15% of the section either way (the layer is 18% taller at each end)
    var sec = d.getElementById("questions"), fy = 0, fyTo = 0, fraf = 0;
    function hang() {
      if (!sec) return;
      var r = sec.getBoundingClientRect(), vh = w.innerHeight;
      if (r.bottom < -vh * 0.5 || r.top > vh * 1.5) return;
      var lim = r.height * 0.15;
      fyTo = Math.max(-lim, Math.min(lim, (vh / 2 - (r.top + r.height / 2)) * 0.16));
      if (!fraf) fraf = requestAnimationFrame(glide);
    }
    function glide() {
      fraf = 0;
      fy += (fyTo - fy) * 0.12;
      if (Math.abs(fyTo - fy) < 0.05) fy = fyTo; else fraf = requestAnimationFrame(glide);
      sec.style.setProperty("--air-fy", fy.toFixed(2) + "px");
    }
    if (sec) { hang(); fy = fyTo; sec.style.setProperty("--air-fy", fy.toFixed(2) + "px"); }
  }

  if (d.readyState === "complete") start(); else w.addEventListener("load", start);
})();
