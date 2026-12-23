/* AIR (chat 36, 22 Dec 2026; a PREVIEW, not live until the owner says yes). "Material in the air": a few faint
   specks that move the way the air on the page really moves, and that the cursor pushes aside gently.
   The designers' brief (D, E, F, 22 Dec): only where it is true to the page; 20-40 specks of 1-3 px in the
   picture's own light, never pure white; 10-20 px a second; a soft push within about 120 px that eases back
   over a second or two, never a snap, never a pull; fades in after the page settles; only in the opening art,
   fading out as the page scrolls (scroll is only read, never driven); paused off screen and in a hidden tab;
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
    var cv = d.createElement("canvas");
    cv.className = "air-canvas"; cv.setAttribute("aria-hidden", "true");
    cv.style.cssText = "position:absolute;inset:0;width:100%;height:100%;pointer-events:none;z-index:-1";
    if (getComputedStyle(host).position === "static") host.style.position = "relative";
    host.appendChild(cv);
    var ctx = cv.getContext("2d");
    var specks = [];
    var W = 0, H = 0, dpr = 1, cx = 0, cy = 0, aspect = 1.4, ox = 0, oy = 0;
    function measure() {
      var hb = host.getBoundingClientRect();
      dpr = Math.min(2, w.devicePixelRatio || 1);
      W = hb.width; H = hb.height;
      cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
      ox = hb.left; oy = hb.top + w.scrollY;
      // the low's centre and the isobars' shape, from the innermost ring, in page pixels
      var b = core.getBBox(), m = core.getScreenCTM();
      if (!m) return;
      var p = svg.createSVGPoint();
      p.x = b.x + b.width / 2; p.y = b.y + b.height / 2;
      var c = p.matrixTransform(m);
      cx = c.x - hb.left; cy = c.y - hb.top;
      aspect = Math.max(1, Math.min(2.2, b.width / b.height));
      if (!specks.length) for (var i = 0; i < 60; i++) specks.push(spawn({}, true));   // once the opening has a size
    }
    function spawn(s, fresh) {
      // start anywhere in the opening on the first draw, then always back in from its edge, so the whole
      // opening holds specks evenly (owner, 22 Dec: "all over the thing")
      var px = Math.random() * W, py = Math.random() * H;
      if (!fresh) { var e = Math.random() * 2 * (W + H); if (e < W) py = -4; else if (e < 2 * W) { px = e - W; py = H + 4; } else if (e < 2 * W + H) { px = -4; py = e - 2 * W; } else { px = W + 4; py = e - 2 * W - H; } if (e < W) px = e; }
      var ux = (px - cx) / Math.sqrt(aspect), uy = (py - cy) * Math.sqrt(aspect);
      s.a = Math.atan2(uy, ux); s.r = Math.max(30, Math.sqrt(ux * ux + uy * uy));
      s.z = Math.random();                              // depth: 0 far, 1 near
      s.size = 0.9 + s.z * 1.8;
      s.alpha = 0.18 + s.z * 0.32;
      s.v = 10 + s.z * 9;                               // px a second along the ring
      s.dx = 0; s.dy = 0;                               // the cursor's push, eased
      s.life = fresh ? 1 : 0;                           // fades in when it is born
      return s;
    }
    return {
      host: host, cv: cv, measure: measure,
      step: function (dt, mx, my, fade) {
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        ctx.clearRect(0, 0, W, H);
        var lx = mx - ox, ly = my - (oy - w.scrollY);
        for (var k = 0; k < specks.length; k++) {
          var s = specks[k];
          // anticlockwise round the low (y grows downward, so the angle falls), crossing inward about 20 degrees
          s.a -= (s.v / Math.max(40, s.r)) * dt;
          s.r -= s.v * 0.36 * dt;
          if (s.r < 40) spawn(s, false);
          s.life = Math.min(1, s.life + dt / 1.6);
          var x = cx + Math.cos(s.a) * s.r * Math.sqrt(aspect), y = cy + Math.sin(s.a) * s.r / Math.sqrt(aspect);
          // the cursor pushes within 120 px, and the push eases back over about a second
          var tx = 0, ty = 0, ddx = x - lx, ddy = y - ly, dist = Math.sqrt(ddx * ddx + ddy * ddy);
          if (dist < 120 && dist > 0.1) { var f = (120 - dist) / 120; tx = ddx / dist * f * 46 * (0.6 + s.z * 0.6); ty = ddy / dist * f * 46 * (0.6 + s.z * 0.6); }
          var ease = 1 - Math.exp(-dt / 0.45);
          s.dx += (tx - s.dx) * ease; s.dy += (ty - s.dy) * ease;
          x += s.dx; y += s.dy;
          if (x < -10 || y < -10 || x > W + 10 || y > H + 10) continue;
          // across the whole opening (owner, 22 Dec), but fainter behind the title and text so the words stay clear
          var side = 0.45 + 0.55 * Math.max(0, Math.min(1, (x / W - 0.35) / 0.2));
          var a = s.alpha * s.life * side * fade;
          if (a < 0.01) continue;
          ctx.globalAlpha = a;
          ctx.fillStyle = "#dfe3ea";                    // the isobars' own colour
          ctx.beginPath(); ctx.arc(x, y, s.size, 0, Math.PI * 2); ctx.fill();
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
    var mx = -1e4, my = -1e4, on = true, seen = true, raf = 0, last = 0, born = performance.now(), slow = 0;
    w.addEventListener("pointermove", function (e) { mx = e.clientX; my = e.clientY; }, { passive: true });
    d.addEventListener("pointerleave", function () { mx = my = -1e4; });
    w.addEventListener("resize", function () { air.measure(); }, { passive: true });
    new IntersectionObserver(function (es) { seen = es[0].isIntersecting; wake(); }).observe(air.host);
    d.addEventListener("visibilitychange", wake);
    function wake() {
      on = seen && !d.hidden;
      if (on && !raf) { last = 0; raf = requestAnimationFrame(frame); }
    }
    function frame(t) {
      raf = 0;
      if (!on) return;
      var dt = last ? Math.min(0.05, (t - last) / 1000) : 0;
      if (last && t - last > 34) { if (++slow > 20) { air.thin(); slow = 0; } } else if (slow > 0) slow--;
      last = t;
      // fades in 1.5 s after the page settles, and out as the opening scrolls away
      var hb = air.host.getBoundingClientRect();
      var arrive = Math.max(0, Math.min(1, (t - born - 1500) / 1500));
      var leave = Math.max(0, Math.min(1, hb.bottom / (hb.height * 0.85)));
      air.step(dt, mx, my, arrive * leave * leave);
      raf = requestAnimationFrame(frame);
    }
    wake();
  }
  if (d.readyState === "complete") start(); else w.addEventListener("load", start);
})();
