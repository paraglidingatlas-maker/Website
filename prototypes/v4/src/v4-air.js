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
   The low's centre is read from the drawing itself (its innermost isobar), so nothing is placed by hand. */
(function () {
  "use strict";
  var w = window, d = document;
  var mq = function (q) { return w.matchMedia && w.matchMedia(q).matches; };
  if (mq("(prefers-reduced-motion: reduce)") || !mq("(hover: hover) and (pointer: fine)") || w.innerWidth < 760) return;

  function isobars(host) {
    var svg = host.querySelector("svg.kbd-hero");
    var core = svg && svg.querySelector("path");
    if (!svg || !core || !svg.getScreenCTM) return null;
    // one canvas for the whole page (owner, 22 Dec: "throughout the page"): fixed to the window, behind the
    // content, so solid cards and bands hide it and the air shows only where the page is open
    var cv = d.createElement("canvas");
    cv.className = "air-canvas"; cv.setAttribute("aria-hidden", "true");
    cv.style.cssText = "position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:-1";
    d.body.appendChild(cv);
    var ctx = cv.getContext("2d");
    var specks = [];
    var W = 0, H = 0, dpr = 1, cx = 0, cy = 0, sq = 1.2, heroEnd = 0;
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
      heroEnd = host.getBoundingClientRect().bottom + w.scrollY;
      if (!specks.length) for (var i = 0; i < 60; i++) specks.push(spawn({}, true));
    }
    function spawn(s, fresh) {
      // anywhere in the window, in page coordinates; a new one fades in, so nothing pops
      s.x = Math.random() * W; s.y = w.scrollY + Math.random() * H;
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
      step: function (dt, mx, my, fade) {
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        ctx.clearRect(0, 0, W, H);
        var top = w.scrollY;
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
          // the cursor pushes within 120 px, and the push eases back over about a second
          var px = 0, py = 0, ddx = vx - mx, ddy = vy - my, dist = Math.sqrt(ddx * ddx + ddy * ddy);
          if (dist < 120 && dist > 0.1) { var f = (120 - dist) / 120 * 46 * (0.6 + s.z * 0.6); px = ddx / dist * f; py = ddy / dist * f; }
          var ease = 1 - Math.exp(-dt / 0.45);
          s.dx += (px - s.dx) * ease; s.dy += (py - s.dy) * ease;
          vx += s.dx; vy += s.dy;
          // full over the chart, softer behind the opening's text, and a quieter air down the rest of the page
          var zone = s.y < heroEnd ? 0.45 + 0.55 * Math.max(0, Math.min(1, (vx / W - 0.35) / 0.2))
                                   : 0.42 - 0.12 * Math.max(0, Math.min(1, (s.y - heroEnd) / 1600));
          var a = s.alpha * s.life * zone * fade;
          if (a < 0.01) continue;
          ctx.globalAlpha = a;
          ctx.beginPath(); ctx.arc(vx, vy, s.size, 0, Math.PI * 2); ctx.fill();
        }
      },
      thin: function () { if (specks.length > 12) specks.length = Math.round(specks.length * 0.75); }
    };
  }

  var MATERIALS = { isobars: isobars };

  function start() {
    var host = d.querySelector("[data-air]");
    var make = host && MATERIALS[host.getAttribute("data-air")];
    var air = make && make(host);
    if (!air) return;
    air.measure();
    var mx = -1e4, my = -1e4, raf = 0, last = 0, born = performance.now(), slow = 0;
    w.addEventListener("pointermove", function (e) { mx = e.clientX; my = e.clientY; }, { passive: true });
    d.addEventListener("pointerleave", function () { mx = my = -1e4; });
    w.addEventListener("resize", function () { air.measure(); }, { passive: true });
    d.addEventListener("visibilitychange", wake);
    function wake() { if (!d.hidden && !raf) { last = 0; raf = requestAnimationFrame(frame); } }
    function frame(t) {
      raf = 0;
      if (d.hidden) return;                             // paused in a hidden tab
      var dt = last ? Math.min(0.05, (t - last) / 1000) : 0;
      if (last && t - last > 34) { if (++slow > 20) { air.thin(); slow = 0; } } else if (slow > 0) slow--;
      last = t;
      air.step(dt, mx, my, Math.max(0, Math.min(1, (t - born - 1500) / 1500)));   // fades in after the page settles
      raf = requestAnimationFrame(frame);
    }
    wake();
  }

  if (d.readyState === "complete") start(); else w.addEventListener("load", start);
})();
