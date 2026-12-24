/* V2 IMMERSION (prototypes/v4/ only). One flight across the whole site.

   1. DEPTH. Every page sits at an altitude: the homepage highest, the section
      pages (podcast, library, about, Kenya, India, topics, knowledge base) a
      level down, single episodes, topics and categories lowest. Moving to a
      deeper page descends (the old page lifts away, the new one rises from
      below), moving up climbs, same level glides sideways. Direction is
      decided on pageswap, remembered for the next page, and handed to CSS as
      a class on <html> for the length of the transition.
   2. THE INSTRUMENT. A small altitude and heading readout (wide screens)
      that follows the page and the scroll, and a line in it that banks with
      scroll speed. Decorative, aria-hidden.
   3. TOUCH. Under a fine pointer, cards tilt a little towards the pointer and
      carry a soft light; the hero sky shifts with the pointer. The episode
      rails lean with their own momentum.
   4. INTO THE PICTURE. Pressing a destination's picture on the homepage grows
      that picture into the destination's hero.
   5. WIND. An optional wind sound, off until asked for (button in the header),
      made in the browser (filtered noise, no file), gusting with scroll speed,
      silent while the tab is hidden. The choice is remembered.

   Nothing here runs on its own: every frame is caused by a scroll, a pointer
   or a transition, and stops when they do. Reduced motion: 1 to 4 are off
   (the page changes exactly as before); the wind stays available because it
   is sound, not motion. */
(function () {
  "use strict";
  var d = document, root = d.documentElement, w = window;
  var mm = function (q) { return w.matchMedia && w.matchMedia(q).matches; };
  var still = mm("(prefers-reduced-motion: reduce)");
  var fine = mm("(hover: hover) and (pointer: fine)");
  var store = { get: function (k) { try { return sessionStorage.getItem(k); } catch (e) { return null; } },
                set: function (k, v) { try { sessionStorage.setItem(k, v); } catch (e) {} } };
  var keep = { get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
               set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} } };

  /* ---------------------------------------------------------------- depth */
  function depthOf(path) {
    var m = /\/prototypes\/v\d+\/(.*)$/.exec(path) || [null, path.replace(/^\//, "")];
    var p = m[1] || "index.html";
    if (p === "" || p === "index.html") return 0;
    if (/^(episodes|tags|knowledge-base)\//.test(p)) return 2;
    if (/^destinations\//.test(p)) return 1;
    return 1;
  }
  var here = depthOf(location.pathname);
  root.setAttribute("data-depth", here);

  w.addEventListener("pageswap", function (e) {
    if (!e.viewTransition || !e.activation || !e.activation.entry) return;
    var to = depthOf(new URL(e.activation.entry.url).pathname);
    var dir = to > here ? "descend" : to < here ? "climb" : "glide";
    root.classList.add("vt-" + dir);
    store.set("v2-vt", dir);
  });
  w.addEventListener("pagereveal", function (e) {
    var dir = store.get("v2-vt"); store.set("v2-vt", "");
    if (!e.viewTransition || !dir) return;
    root.classList.add("vt-" + dir);
    var done = function () { root.classList.remove("vt-descend", "vt-climb", "vt-glide"); };
    e.viewTransition.finished.then(done, done);
  });
  // coming back with the browser's back button restores the page from cache:
  // clear the class the swap left on it
  w.addEventListener("pageshow", function () { root.classList.remove("vt-descend", "vt-climb", "vt-glide"); });

  /* ------------------------------------------------ into the picture (4) */
  if (!still) {
    d.addEventListener("click", function (e) {
      var a = e.target.closest && e.target.closest('a[href*="destinations/"]');
      if (!a || e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey) return;
      var block = a.closest(".v2-flyby");
      var img = block && block.querySelector(".v2-fb-shot.is-on img");
      if (!img) return;
      img.style.viewTransitionName = "v2-dest";
      store.set("v2-dest", "1");
    }, true);
    w.addEventListener("pagereveal", function (e) {
      if (store.get("v2-dest") !== "1") return;
      store.set("v2-dest", "");
      var img = d.querySelector(".khero-slide.is-on img, .khero-slide img");
      if (!img || !e.viewTransition) return;
      img.style.viewTransitionName = "v2-dest";
      var off = function () { img.style.viewTransitionName = ""; };
      e.viewTransition.finished.then(off, off);
    });
    w.addEventListener("pageshow", function () {
      d.querySelectorAll(".v2-fb-shot img").forEach(function (i) { i.style.viewTransitionName = ""; });
    });
  }

  /* the rest needs the page itself; this file loads in the head so that the
     transition listeners above are in place before the first frame */
  var wind = { gust: function () {} };
  function ready() {
  /* --------------------------------------------------- the instrument (2) */
    var hud = null, hudAlt, hudHdg, hudLine, lastY = w.scrollY, lastT = 0, bank = 0, bankRaf = 0;
    var BASE = [4200, 3100, 2200][here] || 3100;
    var HDG = (function () { var h = 0, s = location.pathname; for (var i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) % 360; return h; })();
    // docked in the header's coordinate slot, so it never sits over content
    // v4, the award pass (owner, 4 Oct): no instrument in the header; the bar
    // holds the name, the four places, search and Enquire, nothing else
    var slot = null;
    if (slot) {
      hud = slot;
      slot.classList.add("v2-hud");
      slot.setAttribute("aria-hidden", "true");
      slot.innerHTML = '<span class="v2-hud-att"><i></i></span><span class="v2-hud-row"><b>ALT</b><em class="a"></em></span>' +
                       '<span class="v2-hud-row"><b>HDG</b><em class="h"></em></span>';
      hudAlt = slot.querySelector(".a"); hudHdg = slot.querySelector(".h"); hudLine = slot.querySelector(".v2-hud-att i");
    }
    function pad3(n) { n = ((Math.round(n) % 360) + 360) % 360; return (n < 10 ? "00" : n < 100 ? "0" : "") + n; }
    /* The numbers fly with the hero's footage, not with the scroll: while the
       page's hero video plays, altitude climbs through its loop (the homepage
       clip climbs through cloud and breaks out above the peaks) and heading
       drifts like a slow turn; both start again with the loop. The readout is
       shown only while that footage is moving behind it (v2.css .is-flying):
       not on the nav that returns on the way up, not on pages without a hero
       video. (Decorative instrument numbers; not telemetry from the flight.) */
    function paintHud(f) {
      if (!hud) return;
      f = f || 0;                                   // 0..1 through the loop
      var climb = BASE - 450 + f * 700;             // a climb of 700 m over the clip
      var turn = HDG + Math.sin(f * Math.PI * 2) * 9 + f * 14;
      hudAlt.textContent = (Math.round(climb / 10) * 10).toLocaleString("en-US") + " m";
      hudHdg.textContent = pad3(turn) + "°";
    }
    var heroVid = d.querySelector(":is(.page-wrap,#v4-main)>:is(.kit-hero,header) video,.khero video");
    if (heroVid && hud) {
      // the readout shows only while there is flight footage moving behind it
      var flying = function () { hud.classList.toggle("is-flying", !heroVid.paused && !heroVid.ended); };
      ["playing", "pause", "ended", "emptied"].forEach(function (ev) { heroVid.addEventListener(ev, flying); });
      heroVid.addEventListener("timeupdate", function () {
        var dur = heroVid.duration;
        if (dur && isFinite(dur)) paintHud(heroVid.currentTime / dur);
      });
    }
    function settleBank() {
      bank *= 0.86;
      if (hudLine) hudLine.style.transform = "rotate(" + bank.toFixed(2) + "deg)";
      // (no --v2-gust write here any more: nothing read it, and setting a property on <html>
      //  every scroll frame made the browser restyle the whole page; found on the record page, 19 Oct)
      if (Math.abs(bank) > 0.05) bankRaf = requestAnimationFrame(settleBank); else { bankRaf = 0; bank = 0; }
    }
    var scrollQueued = false;
    w.addEventListener("scroll", function () {
      if (scrollQueued) return; scrollQueued = true;
      requestAnimationFrame(function () {
        scrollQueued = false;
        var t = performance.now(), y = w.scrollY, v = (y - lastY) / Math.max(16, t - lastT);
        lastY = y; lastT = t;
        bank = Math.max(-14, Math.min(14, bank + v * 6));
        wind.gust(Math.min(1, Math.abs(v) / 3));
        if (!bankRaf) bankRaf = requestAnimationFrame(settleBank);
      });
    }, { passive: true });
    paintHud();

    /* ------------------------------------------------------------ touch (3) */
    var CARDS = ".kit-card, .kit-panel, .ep-card, .ep-tile, .tg-v2 .tg-ep, .v2-door, .tile, .cd-box, .ep2-card";
    if (!still && fine) {
      var cur = null, raf = 0, px = 0, py = 0;
      var apply = function () {
        raf = 0; if (!cur) return;
        var r = cur.getBoundingClientRect(), x = (px - r.left) / r.width, y = (py - r.top) / r.height;
        cur.style.setProperty("--mx", (x * 100).toFixed(1) + "%");
        cur.style.setProperty("--my", (y * 100).toFixed(1) + "%");
      };
      var leave = function (el) {
        // ease back to flat, then hand the transition list back to the card
        el.style.transition = "transform .5s cubic-bezier(.2,.8,.2,1), translate .26s cubic-bezier(.2,.8,.2,1), scale .16s cubic-bezier(.2,.8,.2,1)";
        el.style.transform = ""; el.classList.remove("v2-lit");
        setTimeout(function () { if (el !== cur) el.style.transition = ""; }, 520);
      };
      d.addEventListener("pointermove", function (e) {
        if (e.pointerType !== "mouse") return;
        var el = e.target.closest && e.target.closest(CARDS);
        if (el !== cur) {
          if (cur) leave(cur);
          cur = el;
          if (cur) {
            cur.style.transition = "";
            cur.classList.add("v2-lit");
            if (!cur.querySelector(":scope > .v2-glint")) {
              var g = d.createElement("i"); g.className = "v2-glint"; g.setAttribute("aria-hidden", "true"); cur.appendChild(g);
            }
          }
        }
        px = e.clientX; py = e.clientY;
        if (cur && !raf) raf = requestAnimationFrame(apply);
      }, { passive: true });
      d.addEventListener("pointerleave", function () { if (cur) { leave(cur); cur = null; } }, true);

    }
    // rails: drag with the mouse; data-auto rails also drift on their own (audit 22 Dec 2026, 3.7: home-6,
    // podcast-2, home-m3): only once the rail has been fully in view for about 2 s, never for reduced motion;
    // a pointer resting on it, a finger on it or the keyboard in it holds it, and it drifts on 2.5 s after
    // they leave; a pause button you can see, beside its arrows (or under a rail that has none), stops it until
    // it is pressed again (WCAG 2.2.2). A scroll of the visitor's own while it is held, or the keyboard coming
    // into it, ends on the nearest card's edge, as a scroll snap would (a pointer resting on it moves nothing).
    d.querySelectorAll(".v2-rail").forEach(function (rail) {
      var down = false, sx = 0, sl = 0, moved = 0, dragged = 0;
      rail.addEventListener("dragstart", function (e) { e.preventDefault(); });
      rail.addEventListener("pointerdown", function (e) {
        if (e.pointerType !== "mouse" || e.button !== 0) return;
        down = true; moved = 0; sx = e.clientX; sl = rail.scrollLeft;
      });
      w.addEventListener("pointermove", function (e) {
        if (!down) return;
        var dx = e.clientX - sx;
        if (Math.abs(dx) > 4) { rail.classList.add("is-dragging"); moved = Math.max(moved, Math.abs(dx)); }
        if (moved) rail.scrollLeft = sl - dx;
      }, { passive: true });
      var up = function () { if (!down) return; down = false; if (moved > 6) dragged = Date.now(); rail.classList.remove("is-dragging"); };
      w.addEventListener("pointerup", up); w.addEventListener("pointercancel", up);
      rail.addEventListener("click", function (e) { if (Date.now() - dragged < 300) { e.preventDefault(); e.stopPropagation(); } }, true);

      if (!rail.hasAttribute("data-auto") || still) return;
      var kids = [].slice.call(rail.children);
      kids.forEach(function (k) {
        var c = k.cloneNode(true); c.setAttribute("aria-hidden", "true"); c.setAttribute("tabindex", "-1");
        c.querySelectorAll("a,button").forEach(function (a) { a.setAttribute("tabindex", "-1"); });
        rail.appendChild(c);
      });
      rail.classList.add("is-auto");
      var x = rail.scrollLeft, set = x, seen = false, hold = 0, raf = 0, resume = 0, ready = 0, mine = false;
      var half = function () { return rail.scrollWidth / 2; };
      var go = function () {
        raf = 0;
        if (!seen || hold || mine || down || d.hidden) return;   // down: being dragged; mine: paused by its button
        if (Math.abs(rail.scrollLeft - set) > 2) x = rail.scrollLeft;   // the visitor moved it
        x += 0.45; if (x >= half()) x -= half();
        rail.scrollLeft = x; set = rail.scrollLeft;
        raf = requestAnimationFrame(go);
      };
      var wake = function () { if (!raf) raf = requestAnimationFrame(go); };
      // the snap points: every card's start (the elements the stylesheet snaps), measured from the rail's padding
      var snaps = null;
      var settle = function () {
        if (down) return;
        if (!snaps) snaps = [].filter.call(rail.querySelectorAll("*"), function (el) { return /start/.test(getComputedStyle(el).scrollSnapAlign || ""); });
        if (!snaps.length) return;
        var r0 = rail.getBoundingClientRect().left + (parseFloat(getComputedStyle(rail).paddingLeft) || 0), cur = rail.scrollLeft, best = null;
        snaps.forEach(function (el) {
          var at = cur + el.getBoundingClientRect().left - r0;
          if (at >= 0 && at <= rail.scrollWidth - rail.clientWidth + 1 && (best === null || Math.abs(at - cur) < Math.abs(best - cur))) best = at;
        });
        if (best !== null && Math.abs(best - cur) > 1) rail.scrollTo({ left: best, behavior: "smooth" });
      };
      var pause = function () { hold = 1; clearTimeout(resume); };
      var later = function () { clearTimeout(resume); resume = setTimeout(function () { hold = 0; x = rail.scrollLeft; wake(); }, 2500); };
      rail.addEventListener("pointerenter", function (e) { if (e.pointerType === "mouse") pause(); });
      rail.addEventListener("pointerleave", function (e) { if (e.pointerType === "mouse") later(); });
      rail.addEventListener("pointerdown", pause);
      w.addEventListener("pointerup", function () { if (hold && !rail.matches(":hover")) later(); });
      rail.addEventListener("touchstart", pause, { passive: true }); rail.addEventListener("touchend", later);
      rail.addEventListener("focusin", function () { pause(); settle(); }); rail.addEventListener("focusout", later);
      rail.addEventListener("wheel", function () { pause(); later(); }, { passive: true });
      // a scroll of its own while it is held ends on a card's edge too
      var quiet = 0;
      rail.addEventListener("scroll", function () {
        if (hold && rail.scrollLeft >= half()) rail.scrollLeft -= half();   // manual scrolling past the clones wraps, so the strip never runs out
        if (hold || mine) { clearTimeout(quiet); quiet = setTimeout(settle, 160); }
      }, { passive: true });
      // the pause button: beside the rail's arrows, or in a row of its own under the rail (the podcast's listeners)
      var sec = rail.closest("section") || rail.parentNode, nav = sec.querySelector(".v2-rail-nav");
      var pp = d.createElement("button");
      pp.type = "button"; pp.className = "v2-rail-btn v2-rail-pp";
      var mark = function () {
        pp.setAttribute("aria-label", mine ? "Play" : "Pause");
        pp.innerHTML = mine
          ? '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8.5 5.6v12.8a1 1 0 0 0 1.53.85l10.2-6.4a1 1 0 0 0 0-1.7l-10.2-6.4A1 1 0 0 0 8.5 5.6z"/></svg>'
          : '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><rect x="6.5" y="5" width="3.6" height="14" rx="1"/><rect x="13.9" y="5" width="3.6" height="14" rx="1"/></svg>';
      };
      pp.addEventListener("click", function () { mine = !mine; mark(); if (!mine) { hold = 0; clearTimeout(resume); x = rail.scrollLeft; wake(); } });
      mark();
      if (nav) nav.insertBefore(pp, nav.firstChild);
      else { nav = d.createElement("div"); nav.className = "v2-rail-nav is-pp"; nav.appendChild(pp); rail.parentNode.insertBefore(nav, rail.nextSibling); }
      // its arrow buttons sit outside the rail: a press pauses the drift so their smooth scroll can run
      sec.addEventListener("click", function (e) {
        var b = e.target.closest && e.target.closest("button");
        if (b && b !== pp && !rail.contains(b)) { pause(); later(); }
      }, true);
      d.addEventListener("visibilitychange", wake);
      // it starts only once the whole rail (or the whole screen's height of it) has been in view for about 2 s
      var inView = function (on) {
        clearTimeout(ready);
        if (!on) { seen = false; return; }
        if (!seen) ready = setTimeout(function () { seen = true; x = rail.scrollLeft; wake(); }, 2000);
      };
      if ("IntersectionObserver" in w) new IntersectionObserver(function (en) {
        var e = en[0], vis = e.intersectionRect.height, tall = Math.min(e.boundingClientRect.height, w.innerHeight);
        inView(e.isIntersecting && vis >= tall * 0.9);
      }, { threshold: [0, 0.25, 0.5, 0.75, 0.9, 1] }).observe(rail);
      else inView(true);
    });
    wind = makeWind();
  }
  if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", ready); else ready();

  /* ------------------------------------------------------------- wind (5) */
  function makeWind() {
    var ctx = null, gain, filt, on = keep.get("v2-wind") === "on", btn = null, target = 0;
    function build() {
      var AC = w.AudioContext || w.webkitAudioContext; if (!AC) return false;
      ctx = new AC();
      var len = ctx.sampleRate * 4, buf = ctx.createBuffer(2, len, ctx.sampleRate);
      for (var c = 0; c < 2; c++) {             // brown noise: soft, low, like air moving
        var data = buf.getChannelData(c), last = 0;
        for (var i = 0; i < len; i++) { var white = Math.random() * 2 - 1; last = (last + 0.02 * white) / 1.02; data[i] = last * 3.2; }
      }
      var src = ctx.createBufferSource(); src.buffer = buf; src.loop = true;
      filt = ctx.createBiquadFilter(); filt.type = "lowpass"; filt.frequency.value = 420; filt.Q.value = 0.7;
      var lfo = ctx.createOscillator(), lfoGain = ctx.createGain();
      lfo.frequency.value = 0.07; lfoGain.gain.value = 180; lfo.connect(lfoGain); lfoGain.connect(filt.frequency);
      gain = ctx.createGain(); gain.gain.value = 0;
      src.connect(filt); filt.connect(gain); gain.connect(ctx.destination);
      src.start(); lfo.start();
      return true;
    }
    function level(v, t) { if (ctx) gain.gain.setTargetAtTime(v, ctx.currentTime, t || 0.8); }
    function start() {
      if (!ctx && !build()) return;
      if (ctx.state === "suspended") ctx.resume();
      target = 0.16; level(target, 1.2);
    }
    function stop() { target = 0; level(0, 0.4); }
    function set(v) {
      on = v; keep.set("v2-wind", v ? "on" : "off");
      if (btn) { btn.setAttribute("aria-pressed", String(v)); btn.classList.toggle("is-on", v); }
      if (v) start(); else stop();
    }
    function mount() {
      // v4, the award pass: in the footer, beside "Install the app", not in the header
      var foot = d.querySelector(".footer-bottom");
      if (!foot || foot.classList.contains("v4f")) return;    // the shorter footer has no wind sound (owner, 28 Oct 2026)
      btn = d.createElement("button");
      btn.type = "button"; btn.className = "v2-wind"; btn.setAttribute("aria-pressed", String(on));
      btn.setAttribute("aria-label", "Wind sound"); btn.title = "Wind sound";
      btn.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" aria-hidden="true">' +
        '<path d="M3 9h11a3 3 0 1 0-3-3"/><path d="M3 14h15a3 3 0 1 1-3 3"/><path d="M3 19h7"/></svg><span class="v4-wind-l" aria-hidden="true">Wind sound</span>';
      btn.classList.toggle("is-on", on);
      btn.addEventListener("click", function () { set(!on); });
      foot.appendChild(btn);
      // remembered as on: a browser only lets sound start after the visitor
      // touches the page, so it waits for the first press or key
      if (on) {
        var first = function () { d.removeEventListener("pointerdown", first, true); d.removeEventListener("keydown", first, true); if (on) start(); };
        d.addEventListener("pointerdown", first, true); d.addEventListener("keydown", first, true);
      }
    }
    d.addEventListener("visibilitychange", function () {
      if (!ctx) return;
      if (d.hidden) level(0, 0.2); else if (on) level(target, 0.8);
    });
    w.addEventListener("pagehide", function () { if (ctx) level(0, 0.1); });
    mount();
    return {
      gust: function (g) {
        if (!ctx || !on || d.hidden) return;
        level(0.16 + g * 0.22, 0.25);
        filt.frequency.setTargetAtTime(420 + g * 900, ctx.currentTime, 0.3);
        clearTimeout(this._t);
        this._t = setTimeout(function () { level(0.16, 1.4); filt.frequency.setTargetAtTime(420, ctx.currentTime, 1.4); }, 180);
      }
    };
  }
})();

/* THE NAV COMES BACK ON THE WAY UP.
   Past the first screen the nav rides along out of sight; the moment the
   visitor scrolls up it slides down, pinned, on the page's own dark glass,
   and it goes again on the next scroll down. Back at the top it drops into its place in the page. Not on the trip
   pages: their jump bar (.dst-jump) already holds the top of the screen there.
   Scroll-driven only; no frame runs while the page is still. */
(function () {
  var d = document, w = window;
  if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", init); else init();
  function init() {
  var nav = d.querySelector(".page-wrap > nav");
  if (!nav || d.querySelector(".dst-jump")) return;
  var root = d.documentElement, spacer = null, pinned = false, shown = false, lastY = w.scrollY, queued = false;
  function threshold() {
    var hero = d.querySelector(":is(.page-wrap,#v4-main)>:is(.kit-hero,header)");
    var h = hero ? hero.getBoundingClientRect().bottom + w.scrollY : 0;
    return Math.max(nav.offsetHeight * 3, Math.min(h, innerHeight));
  }
  function pin(on) {
    if (on === pinned) return;
    pinned = on;
    if (on) {
      if (getComputedStyle(nav).position === "relative" || getComputedStyle(nav).position === "static") {
        spacer = spacer || d.createElement("div");
        spacer.style.height = nav.offsetHeight + "px"; spacer.setAttribute("aria-hidden", "true");
        nav.parentNode.insertBefore(spacer, nav);
      }
      nav.classList.add("v2-nav-pinned");
      root.style.setProperty("--v2-nav-h", nav.offsetHeight + "px");
    } else {
      nav.classList.remove("v2-nav-pinned");
      if (spacer && spacer.parentNode) spacer.parentNode.removeChild(spacer);
    }
  }
  function show(on) {
    if (on === shown) return;
    shown = on;
    nav.classList.toggle("v2-nav-shown", on);
    root.classList.toggle("v2-nav-up", on);
  }
  function update() {
    queued = false;
    var y = w.scrollY, dy = y - lastY; lastY = y;
    if (nav.classList.contains("is-open")) return;          // the phone menu is open
    if (y <= 2) { show(false); pin(false); return; }
    if (!pinned) { if (y > threshold()) pin(true); else return; }
    if (dy < -4 && Date.now() > hold) show(true);
    else if (dy > 4) show(false);
  }
  /* A card opened over a map (the podcast globe) must never sit under the
     nav: the nav steps aside, and if the card runs off the top or bottom of
     the screen the page moves just enough to show all of it. That move is
     ours, so it does not count as the visitor scrolling up. */
  var hold = 0;
  d.querySelectorAll(".map-popup").forEach(function (card) {
    new MutationObserver(function () {
      if (!card.classList.contains("visible")) return;
      show(false); hold = Date.now() + 900;
      requestAnimationFrame(function () {
        var r = card.getBoundingClientRect(), pad = 16, by = 0;
        if (r.top < pad) by = r.top - pad;
        else if (r.bottom > innerHeight - pad) by = Math.min(r.bottom - innerHeight + pad, r.top - pad);
        if (by) w.scrollBy({ top: by, behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
      });
    }).observe(card, { attributes: true, attributeFilter: ["class"] });
  });
  w.addEventListener("scroll", function () {
    if (queued) return; queued = true; requestAnimationFrame(update);
  }, { passive: true });
  // a click inside the nav (a link, the menu) keeps it where it is
  nav.addEventListener("focusin", function () { if (pinned) show(true); });
  }
})();

/* IMAGES ARRIVE SOFTLY. A lazy image that has not loaded yet is marked, and
   fades up out of a blur when it lands (v2.css .v2-img-wait / .v2-img-in).
   Images that are already there are left alone; one listener per image, and
   nothing runs once they have all arrived. Rails are built at run time, so
   images added later are picked up too. */
(function () {
  var d = document;
  function mark(img) {
    if (img.complete || img.dataset.v2Soft) return;
    img.dataset.v2Soft = "1";
    img.classList.add("v2-img-wait");
    function done() {
      img.classList.add("v2-img-in");
      requestAnimationFrame(function () { img.classList.remove("v2-img-wait"); });
    }
    img.addEventListener("load", done, { once: true });
    img.addEventListener("error", done, { once: true });
  }
  function scan(root) { (root.querySelectorAll ? root : d).querySelectorAll('img[loading="lazy"]').forEach(mark); }
  function init() {
    scan(d);
    if ("MutationObserver" in window) new MutationObserver(function (list) {
      list.forEach(function (m) { m.addedNodes.forEach(function (n) {
        if (n.nodeType !== 1) return;
        if (n.tagName === "IMG" && n.loading === "lazy") mark(n); else scan(n);
      }); });
    }).observe(d.body, { childList: true, subtree: true });
  }
  if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", init); else init();
})();

/* EPISODE TIMELINE (the v2 episode page). A tick plays from its chapter by
   handing the tap to that chapter's own timestamp, which episode-sync.js has
   already made a control; and the ticks follow the chapter rail, which the
   sync keeps on the chapter being played. Nothing runs until one of them moves. */
(function () {
  var d = document;
  function init() {
    var ticks = [].slice.call(d.querySelectorAll(".ep2-tick"));
    if (!ticks.length) return;
    ticks.forEach(function (t) {
      t.addEventListener("click", function (ev) {
        var bt = d.querySelector("#c" + t.dataset.c + " .cd-block-time");
        if (bt) { ev.preventDefault(); bt.click(); }
      });
    });
    var chaps = [].slice.call(d.querySelectorAll(".cd-rail .cd-chap"));
    function follow() {
      var on = chaps.findIndex(function (c) { return c.classList.contains("active"); });
      ticks.forEach(function (t, k) { t.classList.toggle("is-on", k === on); t.classList.toggle("is-done", k < on); });
    }
    follow();
    if ("MutationObserver" in window && chaps.length) {
      var mo = new MutationObserver(follow);
      chaps.forEach(function (c) { mo.observe(c, { attributes: true, attributeFilter: ["class"] }); });
    }
  }
  if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", init); else init();
})();

/* V4 ADDITIONS (prototypes/v4 only)
   6. CARDS OPEN INTO THE PAGE. Pressing an episode card grows its picture into
      the episode's player (a cross-document view transition). The card's
      picture takes the name ep-<slug> as the page is left; the player on the
      episode page carries the same name. Where the browser has no
      cross-document view transitions it is an ordinary link; reduced motion
      turns it off. Going back, the player shrinks into its card
      again (6b), and pages are prerendered from a resting pointer (6c).
   7. THE ALTIMETER. On long pages, a tape down the left edge: ticks, a mark
      at each section, and the glider descending as the page is read.
      Decoration only (aria-hidden), wide screens, off under reduced motion. */
(function () {
  "use strict";
  var d = document, w = window;
  var still = w.matchMedia && w.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var store = { get: function (k) { try { return sessionStorage.getItem(k); } catch (e) { return null; } },
                set: function (k, v) { try { sessionStorage.setItem(k, v); } catch (e) {} } };
  function slugOf(href) {
    var m = /\/episodes\/([^\/?#]+)\.html/.exec(href || "");
    return m ? m[1] : null;
  }

  /* ------------------------------------------ 6. cards open into the page
     Done once, in script.js (only a link that holds its own picture on screen grows into the player). This
     file named a picture too, falling back to any picture nearby, so a text link flew the wrong one across
     the screen (owner's recording, 17 Dec 2026). Removed; only the clean-up on return stays. */
  w.addEventListener("pageshow", function () {
    d.querySelectorAll("[data-v4-vt]").forEach(function (x) { x.style.viewTransitionName = ""; x.removeAttribute("data-v4-vt"); });
  });
  /* The episode player carries its name in the page itself, so a thumbnail can grow into it. It grows only
     when script.js marked a thumbnail press for this very episode (pga-grow); arriving any other way (a text
     link, the menu, a search) it is part of the page and comes with it, or it would pop onto the old page
     first. Here, in the head, because pagereveal comes before the first picture is taken. */
  w.addEventListener("pagereveal", function (e) {
    var grow = store.get("pga-grow"); store.set("pga-grow", "");
    if (!e.viewTransition) return;
    var p = d.querySelector(".cd-player");
    if (!p || grow === slugOf(location.href)) return;
    p.style.viewTransitionName = "none";
    var back = function () { p.style.viewTransitionName = ""; };
    e.viewTransition.finished.then(back, back);
  });

  /* ------------------------------- 6b. back out of an episode, into its card
     Going back from an episode, the player shrinks into the card that opened
     it (the episode page's player carries the name ep-<slug>). Only a card
     on screen takes the name, and only one. */
  if (!still) {
    w.addEventListener("pagereveal", function (e) {
      var nav = w.navigation, act = nav && nav.activation;
      if (!e.viewTransition || !act || act.navigationType !== "traverse" || !act.from) return;
      var slug = slugOf(act.from.url);
      if (!slug) return;
      var vh = w.innerHeight, img = null;
      d.querySelectorAll('a[href*="episodes/' + slug + '.html"]').forEach(function (a) {
        if (img) return;
        var i = a.querySelector(".ep-art img, .ep-th img, .ep2-card-art img, .kit-card-media img, img");
        if (!i) return;
        var r = i.getBoundingClientRect();
        if (r.width && r.bottom > 0 && r.top < vh) img = i;
      });
      if (!img) return;
      d.querySelectorAll("[data-v4-vt]").forEach(function (x) { x.style.viewTransitionName = ""; x.removeAttribute("data-v4-vt"); });
      img.style.viewTransitionName = "ep-" + slug;
      var off = function () { img.style.viewTransitionName = ""; };
      e.viewTransition.finished.then(off, off);
    });
  }

  /* ------------------------------------- 6c. the next page is already there
     Where the browser can, a page in this site is prerendered while the
     pointer rests on its link (or a finger is down on it), so it opens at
     once and the transition plays without a wait. Not on Save-Data. */
  (function () {
    var c = navigator.connection;
    if (c && c.saveData) return;
    if (!(w.HTMLScriptElement && HTMLScriptElement.supports && HTMLScriptElement.supports("speculationrules"))) return;
    var m = /^(.*\/prototypes\/v\d+\/)/.exec(location.pathname);
    var s = d.createElement("script");
    s.type = "speculationrules";
    s.textContent = JSON.stringify({ prerender: [{ where: { and: [
      { href_matches: (m ? m[1] : "/") + "*" },
      { not: { selector_matches: "[target], [download], [href*='enquire']" } }
    ] }, eagerness: "moderate" }] });
    d.head.appendChild(s);
  })();

  /* ------------------------------------------------------- 7. the altimeter */
  function altimeter() {
    return;   // v4, the award pass (owner, 4 Oct): one progress mark, the bar at the top, is enough
    if (still || !w.matchMedia("(min-width: 1180px)").matches) return;
    var H = d.documentElement.scrollHeight, vh = w.innerHeight;
    if (H < vh * 3.5) return;
    var fl = d.querySelector(".flightline");
    if (fl) fl.style.display = "none";
    var el = d.createElement("div");
    el.className = "v4-alti";
    el.setAttribute("aria-hidden", "true");
    var ticks = "";
    for (var i = 0; i <= 20; i++) ticks += '<i class="t' + (i % 5 ? "" : " is-maj") + '" style="--p:' + (i * 5) + '%"></i>';
    el.innerHTML = '<span class="v4-alti-tape">' + ticks + '</span><span class="v4-alti-marks"></span><b class="v4-alti-g"></b>';
    d.body.appendChild(el);
    var marks = el.querySelector(".v4-alti-marks");
    function place() {
      var max = d.documentElement.scrollHeight - w.innerHeight;
      if (max <= 0) return;
      var html = "";
      d.querySelectorAll(":is(.cd-center,main:not(#v4-main),:is(.page-wrap,#v4-main)>section,.dst-main) h2").forEach(function (h) {
        if (h.closest("details:not([open]), footer, nav, [hidden]")) return;
        var y = h.getBoundingClientRect().top + w.scrollY - w.innerHeight * .3;
        var p = Math.max(0, Math.min(1, y / max));
        html += '<i style="--p:' + (p * 100).toFixed(2) + '%"></i>';
      });
      marks.innerHTML = html;
    }
    place();
    w.addEventListener("load", place);
    w.addEventListener("resize", place, { passive: true });
    d.addEventListener("toggle", place, true);
  }
  if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", altimeter); else altimeter();
})();

/* V4 MENU (prototypes/v4 only)
   8. THE FULL-SCREEN MENU AND THE ONE SEARCH (v4-menu.js, loaded the first
      time the menu is opened, so no page carries it on arrival). The search
      button in the header, and on a phone the menu toggle, open it. */
(function () {
  "use strict";
  var d = document, w = window;
  var m = /^(.*\/prototypes\/v\d+\/)/.exec(location.pathname);
  var SRC = m ? m[1] + "v4-menu.js" : "/assets/v4/v4-menu.js";
  var loading = false, failed = false;
  // if v4-menu.js cannot load (offline, blocked, too slow), the tap still does something:
  // the toggle falls back to the small panel (nav-menu.js), the search to the sitemap
  function fallback(from) {
    failed = true;
    if (from && from.classList.contains("nav-toggle")) from.click();
    else location.href = (m ? m[1] : "/") + "sitemap.html";
  }
  // the menu's script, fetched once; each caller is told when it is there (true) or could not come (false)
  var waiting = [];
  function load(cb) {
    if (w.V4_MENU) { cb(true); return; }
    waiting.push(cb);
    if (loading) return;
    loading = true;
    var s = d.createElement("script"), done = false;
    function end(ok) {
      if (done) return;
      done = true; clearTimeout(t); loading = false;
      var q = waiting; waiting = [];
      q.forEach(function (f) { f(ok && !!w.V4_MENU); });
    }
    var t = setTimeout(function () { end(false); }, 6000);
    s.src = SRC;
    s.onload = function () { end(true); };
    s.onerror = function () { end(false); };
    d.head.appendChild(s);
  }
  // a phone opens its keyboard only for a field focused inside the tap itself, and the menu arrives a moment later:
  // a stand-in field takes the focus now and hands it to the menu's search field as the menu opens
  var stand = null;
  function holdKeys() {
    if (stand || w.V4_MENU) return;
    stand = d.createElement("input");
    stand.type = "text"; stand.tabIndex = -1;
    stand.setAttribute("aria-hidden", "true"); stand.setAttribute("autocomplete", "off"); stand.setAttribute("data-v4-stand", "");
    stand.style.cssText = "position:fixed;top:0;left:0;width:1px;height:1px;padding:0;border:0;opacity:0;font-size:16px;pointer-events:none";
    d.body.appendChild(stand);
    try { stand.focus({ preventScroll: true }); } catch (e) { stand.focus(); }
  }
  function dropKeys() { if (stand) { stand.remove(); stand = null; } }
  function open(focusSearch, from) {
    if (w.V4_MENU) { w.V4_MENU.open(focusSearch); return; }
    if (focusSearch) holdKeys();
    load(function (ok) {
      if (ok) w.V4_MENU.open(focusSearch); else fallback(from);
      dropKeys();
    });
  }
  // audit 22 Dec 2026, 10.2: the menu warmed as the pointer reaches Search or the menu button (or a finger touches
  // it, or the keyboard comes to it), so it opens at once on its cards' pictures
  function warm() { load(function (ok) { if (ok && w.V4_MENU.warm) w.V4_MENU.warm(); }); }
  function near(e) { if (!failed && e.target.closest && e.target.closest(".v4-open, .nav-toggle, [data-v4-search]")) warm(); }
  function mount() {
    var nav = d.querySelector(".page-wrap > nav");
    if (!nav) return;
    // the header carries its Search button from the start (tools/v4_nav_fixed.py, audit 1.17), so nothing
    // arrives late and moves the links; a page the pass has not reached still gets one here
    var b = nav.querySelector(".v4-open");
    if (!b) {
      var cta = nav.querySelector(".nav-cta");
      b = d.createElement("button");
      b.type = "button";
      b.className = "v4-open";
      // aria-controls comes with the menu (v4-menu.js), once it exists (the usability pass, 12)
      b.setAttribute("aria-expanded", "false");
      b.setAttribute("aria-label", "Search");
      b.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.2-4.2"/></svg><span>Search</span>';
      if (cta) nav.insertBefore(b, cta); else nav.appendChild(b);
    }
    b.addEventListener("click", function () { open(true, b); });
    // audit 22 Dec 2026, 10.2: on a phone Search sits between Enquire and the menu button; where the row does not fit
    // inside the page's edges (a small phone, larger text, a language's longer word for Enquire) it gives way, and
    // the menu, whose first thing is the search field, holds it (src/v2.css, v4-tight)
    function fit() {
      nav.classList.remove("v4-tight");
      if (w.innerWidth > 940) return;
      var r = nav.getBoundingClientRect().right - (parseFloat(getComputedStyle(nav).paddingRight) || 0), end = 0;
      [].forEach.call(nav.children, function (c) { var x = c.getBoundingClientRect(); if (x.width) end = Math.max(end, x.right); });
      if (end > r + 1) nav.classList.add("v4-tight");
    }
    fit();
    w.addEventListener("resize", fit, { passive: true });
    w.addEventListener("load", fit);
    if (d.fonts && d.fonts.ready) d.fonts.ready.then(fit);
    // the menu button arrives a moment after the page (nav-menu.js)
    if (w.MutationObserver) new MutationObserver(fit).observe(nav, { childList: true });
    // anything marked data-v4-search opens the search (the 404 page's button; a link to the sitemap without JS)
    d.addEventListener("click", function (e) {
      var s = e.target.closest && e.target.closest("[data-v4-search]");
      if (s && !failed) { e.preventDefault(); open(true, s); }
    });
    // the phone's menu toggle opens the full-screen menu instead of the small panel
    d.addEventListener("click", function (e) {
      var t = e.target.closest && e.target.closest(".nav-toggle");
      if (!t || failed) return;
      e.preventDefault(); e.stopImmediatePropagation();
      open(false, t);
    }, true);
    d.addEventListener("pointerover", near, { passive: true });
    d.addEventListener("touchstart", near, { passive: true });
    d.addEventListener("focusin", near);
  }
  if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", mount); else mount();
})();

/* 9. EPISODES ON A PHONE: Play and Next in a bar at the foot of the screen,
      once the opening has scrolled away (like the trips' booking bar). Play
      starts the audio player, or brings the video player into view. */
(function () {
  "use strict";
  var d = document;
  function init() {
  var bar = d.getElementById("v4Epbar");
  if (!bar) return;
  var hero = d.querySelector(".ep2-hero"), foot = d.querySelector("footer");
  bar.querySelector(".v4-play").addEventListener("click", function () {
    var au = d.querySelector(".ep-au-play");
    var pl = d.querySelector(".ep2-hero-media .cd-player");
    if (pl) pl.scrollIntoView({ behavior: "smooth", block: "center" });
    if (au) au.click();
    // a film still showing its picture loads and plays (episode-sync.js, audit 7.3)
    else if (window.cdPlay) window.cdPlay();
    else if (pl) { var f = pl.querySelector("iframe"); if (f) f.focus(); }
  });
  if (!("IntersectionObserver" in window) || !hero) { bar.classList.add("show"); return; }
  var seen = new Set();
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) seen.add(e.target); else seen.delete(e.target); });
    bar.classList.toggle("show", seen.size === 0);
    bar.inert = seen.size !== 0;   // off screen it takes no Tab stops
  }, { threshold: 0 });
  io.observe(hero); if (foot) io.observe(foot);
  }
  if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", init); else init();
})();

/* 9b. AN EPISODE'S CHAPTERS ON A PHONE OR TABLET (audit 7.2): the summary comes first (CSS), then the chapters
      folded under one bar, "Chapters (13)", then the transcript. The bar is the site's long fold (.v4-fold.v4t-more,
      which glides open by 17 below); the chapter links move into it unchanged, so the scrollspy, the player's sync
      and every #c anchor keep working. On a laptop the fold stays open and its bar is hidden (CSS): the rail reads
      as before. With no script nothing is folded. */
(function () {
  "use strict";
  var w = window, d = document;
  function init() {
    var rail = d.querySelector(".cd-v2 .cd-rail");
    if (!rail || !w.matchMedia || rail.querySelector(".cd-rail-fold")) return;
    var chaps = [].slice.call(rail.querySelectorAll(":scope > .cd-chap"));
    if (chaps.length < 2) return;
    var det = d.createElement("details"), sum = d.createElement("summary"), list = d.createElement("div");
    det.className = "v4-fold v4t-more cd-rail-fold";
    sum.textContent = "Chapters (" + chaps.length + ")";
    list.className = "cd-rail-list";
    chaps.forEach(function (a) { list.appendChild(a); });
    det.appendChild(sum); det.appendChild(list);
    rail.appendChild(det);
    rail.classList.add("v4-folded");
    var mq = w.matchMedia("(max-width: 820px)");
    function fit() { det.open = !mq.matches; }
    fit();
    if (mq.addEventListener) mq.addEventListener("change", fit); else if (mq.addListener) mq.addListener(fit);
  }
  if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", init); else init();
})();

/* 10. THE KENYA CHART'S RELIEF, IN THE PREVIEW. The chart (kenya-map.js) is
      fetched and placed in the page; its relief picture is named from the
      live page's folder (../assets/), which misses from the preview's
      deeper folder. In the preview only, point it at the same file. */
(function () {
  "use strict";
  var m = /^(.*\/)prototypes\/v\d+\//.exec(location.pathname);
  function init() {
    var sheet = document.querySelector(".kmap-sheet");
    if (!m || !sheet || !("MutationObserver" in window)) return;
    new MutationObserver(function () {
      sheet.querySelectorAll("image").forEach(function (im) {
        var h = im.getAttribute("href") || "";
        if (h.indexOf("../assets/") === 0) im.setAttribute("href", m[1] + h.slice(3));
      });
    }).observe(sheet, { childList: true });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();

/* 11. THE DRAWINGS DRAW THEMSELVES (owner, 27 Sep 2026). A knowledge base
      drawing, as it comes into view, traces its lines, then its words
      arrive, and the orange lands last. The kit's strokes keep one width at
      any size (vector-effect), so a dash is measured in screen pixels: each
      line's length is measured at the moment it draws, and the dash is
      taken off again once it has drawn, leaving the drawing exactly as made.
      Lines marked .fl keep moving (air along the computed streamlines, a
      climb, a breeze); that is CSS. Reduced motion, or no script: the
      drawing is simply there. */
(function () {
  "use strict";
  var w = window, d = document;
  if (!("IntersectionObserver" in w) || (w.matchMedia && w.matchMedia("(prefers-reduced-motion: reduce)").matches)) return;
  var SHAPES = "path,polyline,line,circle,ellipse,polygon";
  var MAX = 700;                                   // a drawing with more lines than this fades in instead
  function lines(svg) {
    return Array.prototype.filter.call(svg.querySelectorAll(SHAPES), function (s) {
      if (s.closest("defs,pattern,clipPath,mask") || s.classList.contains("fl")) return false;
      var cs = getComputedStyle(s);
      return cs.stroke !== "none" && cs.strokeDasharray === "none" && parseFloat(cs.strokeWidth) > 0;
    });
  }
  function draw(svg) {
    var ls = svg.__kd || [];
    var m = svg.getScreenCTM && svg.getScreenCTM();
    var k = m ? Math.sqrt(m.a * m.a + m.b * m.b) : 0;
    ls.forEach(function (s) {
      var L = 0;
      try { L = s.getTotalLength() * k; } catch (e) { L = 0; }
      if (!(L > 1)) { s.classList.remove("kd-h"); return; }
      s.style.strokeDasharray = L + " " + L;
      s.style.strokeDashoffset = L;
    });
    svg.getBoundingClientRect();                    // commit the start before the change
    ls.forEach(function (s, i) {
      var cs = getComputedStyle(s);
      var late = /255, 117, 23|#ff7517/i.test(cs.stroke);
      s.style.transition = "stroke-dashoffset 1.5s cubic-bezier(.65,0,.2,1) " + ((late ? .55 : 0) + Math.min(i * .006, .35)) + "s";
      s.classList.remove("kd-h");
      s.style.strokeDashoffset = 0;
      s.addEventListener("transitionend", end);
      s.addEventListener("transitioncancel", end);   // cut short (hidden by the wide/phone swap): end clean too
      function end() {
        s.removeEventListener("transitionend", end);
        s.removeEventListener("transitioncancel", end);
        s.style.strokeDasharray = s.style.strokeDashoffset = s.style.transition = "";
      }
    });
    svg.classList.add("kd-in");
  }
  function init() {
    var svgs = d.querySelectorAll("svg.kbd");
    if (!svgs.length) return;
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        // most drawings wait until a fifth is on screen; one wider than the screen (a hero
        // shifted sideways on a phone) may never get there, so it draws once its box is in view
        var r = e.boundingClientRect, wide = r.width > (w.innerWidth || 0) * 1.2;
        if (e.intersectionRatio < .2 && !wide) return;
        io.unobserve(e.target);
        draw(e.target);
      });
    }, { threshold: [0, .05, .2] });
    Array.prototype.forEach.call(svgs, function (svg) {
      var ls = lines(svg);
      svg.classList.add("kd", ls.length > MAX ? "kd-fade" : "kd-draw");
      svg.__kd = ls.length > MAX ? [] : ls;
      svg.__kd.forEach(function (s) { s.classList.add("kd-h"); });
      io.observe(svg);
    });
  }
  // printing: every drawing finished, whether or not it was scrolled to
  function finish() {
    Array.prototype.forEach.call(d.querySelectorAll("svg.kd:not(.kd-in)"), function (svg) {
      (svg.__kd || []).forEach(function (s) { s.classList.remove("kd-h"); });
      svg.classList.add("kd-in");
    });
  }
  w.addEventListener("beforeprint", finish);
  if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", init); else init();
})();

/* 12. KEYBOARD (docs/v4-stress-test.md). A skip link past the header, and any
      open dialog that says it is modal keeps Tab inside it: the knowledge
      base door, the photo lightbox, the episode card. */
(function () {
  "use strict";
  var d = document;
  function skip() {
    // the page's one main (the usability pass, 21)
    var h = d.querySelector("main") || d.querySelector("h1");
    if (!h || d.querySelector(".v4-skip")) return;
    var t = h.tagName === "MAIN" ? h : (h.closest("header, section, article") || h);
    if (!t.id) t.id = "v4-main";
    if (!t.hasAttribute("tabindex")) t.setAttribute("tabindex", "-1");
    var a = d.createElement("a");
    a.className = "v4-skip"; a.href = "#" + t.id; a.textContent = "Skip to content";
    d.body.insertBefore(a, d.body.firstChild);
  }
  var FOC = 'a[href],button:not([disabled]),input:not([disabled]),select,textarea,summary,[tabindex]:not([tabindex="-1"])';
  function shown(el) {
    if (!el.getClientRects().length) return false;
    var cs = getComputedStyle(el);
    return cs.visibility !== "hidden" && cs.display !== "none";
  }
  d.addEventListener("keydown", function (e) {
    if (e.key !== "Tab") return;
    var ms = [].filter.call(d.querySelectorAll('[aria-modal="true"]'), shown);
    var m = ms[ms.length - 1];
    if (!m) return;
    var f = [].filter.call(m.querySelectorAll(FOC), shown);
    if (!f.length) { e.preventDefault(); return; }
    var a = d.activeElement, first = f[0], last = f[f.length - 1];
    if (!m.contains(a)) { e.preventDefault(); (e.shiftKey ? last : first).focus(); }
    else if (e.shiftKey && a === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && a === last) { e.preventDefault(); first.focus(); }
  });
  if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", skip); else skip();
})();

/* 13. SMALL ACCESSIBILITY REPAIRS (docs/v4-stress-test.md): a box that scrolls
      sideways can be reached and scrolled by keyboard and has a name; an icon
      inside a link or button is not read out on top of its label. */
(function () {
  "use strict";
  var d = document;
  function run() {
    d.querySelectorAll(".iroute-scroll, .pol-tablewrap").forEach(function (el) {
      if (el.scrollWidth <= el.clientWidth + 1 || el.hasAttribute("tabindex")) return;
      el.setAttribute("tabindex", "0");
      if (!el.getAttribute("role")) el.setAttribute("role", "region");
      if (!el.getAttribute("aria-label")) {
        var h = el.closest("section") && el.closest("section").querySelector("h2, h3");
        el.setAttribute("aria-label", (h ? h.textContent.trim() + ", " : "") + "scrolls sideways");
      }
    });
    // an svg read as one picture cannot hold things to press (the sitemap's graph): it is a group
    d.querySelectorAll('svg[role="img"]').forEach(function (s) {
      if (s.querySelector('a[href], [tabindex]:not([tabindex="-1"]), button')) s.setAttribute("role", "group");
    });
    // the podcast page's feeds: if they have not arrived after 12 s, "Connecting" goes quietly, and an empty rail
    // with it; no error is printed (audit 22 Dec 2026, 7.5: the feed's box keeps the saved episodes the page
    // arrived with, the heading's own link opens the library)
    var st = [d.getElementById("ytStatus"), d.getElementById("liveFeedStatus")].filter(Boolean);
    if (st.length) setTimeout(function () {
      st.forEach(function (el) {
        if (!/^Connecting/.test(el.textContent.trim())) return;
        el.hidden = true;
        var rail = el.id === "ytStatus" && d.querySelector(".yt-rail");
        if (rail && !rail.querySelector("a")) rail.hidden = true;
      });
    }, 12000);
    d.querySelectorAll("a svg:not([role]):not([aria-label]):not([aria-hidden]), button svg:not([role]):not([aria-label]):not([aria-hidden])").forEach(function (s) {
      var host = s.closest("a, button");
      if (host && host.textContent.trim()) s.setAttribute("aria-hidden", "true");
    });
  }
  if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", run); else run();
})();

/* 14. THE FLY-THROUGH (tools/v4_flythrough.py): on the trip pages, the
      photographs pass one at a time while the section holds still; each
      drifts slowly closer, the counter and the gold line follow. Reduced
      motion: the CSS shows a column and this does nothing. */
(function () {
  "use strict";
  var d = document, w = window;
  function init() {
    var sec = d.querySelector(".gxa");
    if (!sec || (w.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches)) return;
    var track = sec.querySelector(".gxa-track"), figs = [].slice.call(sec.querySelectorAll(".gxa-f"));
    var count = sec.querySelector(".gxa-count b"), rail = sec.querySelector(".gxa-rail"), n = figs.length, at = -1, want = -1, raf = 0;
    if (!n) return;
    // the photographs two ahead of the one on screen are asked for and decoded, so the next is ready when it comes;
    // a photograph not ready yet waits under the one before, which stays on until it has loaded (audit 22 Dec 2026,
    // 4.4: a frame came up dark on a quick scroll); the counter and the Share go with the photograph on screen
    function warm(k) {
      var im = figs[k] && figs[k].querySelector("img");
      if (!im || im._warm) return;
      im._warm = 1;
      if (im.loading === "lazy") im.loading = "eager";
      var go = function () { if (im.decode) im.decode().catch(function () {}); };
      if (im.complete) go(); else im.addEventListener("load", go, { once: true });
    }
    function show(i) {
      figs.forEach(function (f, k) { f.classList.toggle("is-on", k === i); });
      count.textContent = (i < 9 ? "0" : "") + (i + 1);
      at = i;
    }
    function swap(i) {
      var im = figs[i].querySelector("img");
      if (at < 0 || !im || (im.complete && im.naturalWidth)) { show(i); return; }
      var done = function () { if (want === i) show(i); };
      im.addEventListener("load", done, { once: true });
      im.addEventListener("error", done, { once: true });
    }
    function frame() {
      raf = 0;
      var r = track.getBoundingClientRect(), span = r.height - w.innerHeight;
      // the first three are asked for two screens before the run, so it never opens on a dark frame
      if (r.top < w.innerHeight * 2.5 && r.bottom > 0) { warm(0); warm(1); warm(2); }
      if (r.bottom < -200 || r.top > w.innerHeight + 200) return;
      var p = Math.min(1, Math.max(0, -r.top / Math.max(1, span)));
      var x = Math.min(n - .0001, p * n), i = Math.floor(x), t = x - i;
      if (i !== want) {
        want = i;
        warm(i); warm(i + 1); warm(i + 2);
        swap(i);
      }
      figs[i].style.setProperty("--t", t.toFixed(3));
      rail.style.setProperty("--p", (n > 1 ? x / n : 1).toFixed(4));
    }
    w.addEventListener("scroll", function () { if (!raf) raf = requestAnimationFrame(frame); }, { passive: true });
    w.addEventListener("resize", frame);
    // a shared photo's link (page#photo-name, v4-share.js): the section scrolls to where that frame is on screen
    function land() {
      var f = /^#photo-/.test(location.hash) ? d.getElementById(decodeURIComponent(location.hash.slice(1))) : null;
      var k = figs.indexOf(f);
      if (k < 0) return;
      var r = track.getBoundingClientRect(), span = r.height - w.innerHeight;
      w.scrollTo(0, w.pageYOffset + r.top + Math.max(1, span) * (k + .5) / n);
    }
    w.addEventListener("hashchange", land);
    if (d.readyState === "complete") setTimeout(land, 60); else w.addEventListener("load", function () { setTimeout(land, 60); });
    frame();
  }
  if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", init); else init();
})();

/* 15. THE TRIP MAP (tools/v4_tripmap.py): the camera falls from the continent
      to the country to the flying region, then follows the route site by
      site while the line diagram along the foot slides to each station and
      fills. Map marks keep their size at every zoom (--u, map units a pixel).
      Reduced motion: the CSS shows it all still and this only frames the map. */
(function () {
  "use strict";
  var d = document, w = window;
  function init() {
    var sec = d.querySelector(".tm");
    if (!sec) return;
    var keys = JSON.parse(sec.dataset.keys), kms = JSON.parse(sec.dataset.km || "[]"), xs = JSON.parse(sec.dataset.x), W = +sec.dataset.w;
    var svg = sec.querySelector(".tm-map"), track = sec.querySelector(".tm-track"), route = sec.querySelector(".tm-route");
    var sites = [].slice.call(sec.querySelectorAll(".tm-site")), cards = [].slice.call(sec.querySelectorAll(".tm-card"));
    var sts = [].slice.call(sec.querySelectorAll(".tm-st")), line = sec.querySelector(".tm-line svg"), move = sec.querySelector(".tm-move"), l1 = sec.querySelector(".tm-l1");
    var head = sec.querySelector(".tm-head"), km = sec.querySelector(".tm-km b"), n = cards.length, F = keys.focus, raf = 0, at = -2;
    var len = route ? route.getTotalLength() : 0;
    // India: the page's own schematic is the route; each card lights its line on it
    var schem = sec.querySelector(".tm-schem"), hl = JSON.parse(sec.dataset.hl || "[]");
    var cum = [0]; for (var i = 1; i < F.length; i++) cum.push(cum[i - 1] + Math.hypot(F[i][0] - F[i - 1][0], F[i][1] - F[i - 1][1]));
    function lerp(a, b, t) { return a + (b - a) * t; }
    function cam(a, b, t) { t = t * t * (3 - 2 * t); return [lerp(a[0], b[0], t), lerp(a[1], b[1], t), Math.exp(lerp(Math.log(a[2]), Math.log(b[2]), t))]; }
    function view(c) {
      var r = svg.getBoundingClientRect(), vw = c[2], vh = vw * r.height / Math.max(1, r.width);
      if (r.width < r.height) { vh = c[2] * 1.15; vw = vh * r.width / r.height; }
      svg.setAttribute("viewBox", (c[0] - vw / 2).toFixed(2) + " " + (c[1] - vh * (w.innerWidth < 760 ? .24 : .45)).toFixed(2) + " " + vw.toFixed(2) + " " + vh.toFixed(2));
      svg.style.setProperty("--u", (vw / Math.max(1, r.width)).toFixed(4));
    }
    function show(i) {
      if (i === at) return; at = i;
      cards.forEach(function (c, k) { c.classList.toggle("is-on", k === i); });
      sites.forEach(function (s, k) { s.classList.toggle("is-on", k === Math.min(i, sites.length - 1) && i >= 0); s.classList.toggle("is-past", i >= 0 && k <= i); });
      sts.forEach(function (s, k) { s.classList.toggle("is-on", k === i); s.classList.toggle("is-past", i >= 0 && k <= i); });
    }
    if (w.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches) { view(keys.region); return; }
    if (route) { route.style.strokeDasharray = len; route.style.strokeDashoffset = len; }
    if (l1) { l1.style.strokeDasharray = W; l1.style.strokeDashoffset = W; }
    function frame() {
      raf = 0;
      var r = track.getBoundingClientRect();
      if (r.bottom < -100 || r.top > w.innerHeight + 100) return;
      var p = Math.min(1, Math.max(0, -r.top / Math.max(1, r.height - w.innerHeight)));
      var c, fine = 0, ter = 0, cn = 0, rt = 0, cur = -1, x = 0;
      if (p < .2) { c = cam(keys.world, keys.country, p / .2); cn = Math.max(0, (p - .08) / .12); }
      else if (p < .32) { var t = (p - .2) / .12; c = cam(keys.country, keys.region, t); cn = 1 - t; fine = t; ter = t * .85; }
      else {
        fine = 1; ter = .85; rt = Math.min(1, (p - .32) / .05);
        var q = Math.min(1, (p - .32) / .64);
        x = Math.min(n - 1, q * (n - 1) * 1.06); cur = Math.min(n - 1, Math.round(x));
        var i0 = Math.floor(x), t2 = x - i0, f0 = F[Math.min(F.length - 1, i0)], f1 = F[Math.min(F.length - 1, i0 + 1)];
        c = cam(keys.region, [lerp(f0[0], f1[0], t2), lerp(f0[1], f1[1], t2), keys.region[2] * keys.zoom], Math.min(1, q * 5));
        if (route) {
          var g0 = cum[Math.min(cum.length - 1, i0)], g1 = cum[Math.min(cum.length - 1, i0 + 1)];
          route.style.strokeDashoffset = (len * (1 - lerp(g0, g1, t2) / Math.max(1, cum[cum.length - 1]))).toFixed(1);
        }
        if (schem) {
          schem.setAttribute("data-on", hl[cur] || "");
          // on a phone the schematic is framed on the line being described, at a size its words can be read
          var sv = schem.querySelector("svg"), crop = { "ir-home": "400 40 500 330", "ir-west": "200 60 600 330", "ir-east": "470 60 500 330", "ir-over": "460 20 500 330" };
          if (sv) {
            if (!sv.dataset.vb) sv.dataset.vb = sv.getAttribute("viewBox");
            sv.setAttribute("viewBox", w.innerWidth < 760 && crop[hl[cur]] ? crop[hl[cur]] : sv.dataset.vb);
          }
        }
        else {
          var pos = xs[i0] + ((xs[Math.min(n - 1, i0 + 1)]) - xs[i0]) * t2;
          var vb = line.viewBox.baseVal, scale = line.getBoundingClientRect().height / vb.height;
          move.style.setProperty("--sx", ((w.innerWidth * (w.innerWidth < 760 ? .5 : .62)) / scale + vb.x - pos).toFixed(1) + "px");
          l1.style.strokeDashoffset = (W - pos).toFixed(1);
        }
        if (km && kms.length) km.innerHTML = Math.round(lerp(kms[i0], kms[Math.min(n - 1, i0 + 1)], t2)) + "<small>km</small>";
      }
      if (cur < 0) { if (route) route.style.strokeDashoffset = len; if (km) km.innerHTML = "0<small>km</small>"; }
      view(c);
      svg.style.setProperty("--fine", fine.toFixed(3)); svg.style.setProperty("--ter", ter.toFixed(3)); svg.style.setProperty("--cn", Math.min(1, cn).toFixed(3));
      sec.style.setProperty("--route", rt.toFixed(3));
      sec.classList.toggle("is-route", rt > 0);
      head.style.opacity = p < .2 ? 1 : Math.max(0, 1 - (p - .2) / .05);   // gone before the map lands under it
      show(cur);
    }
    w.addEventListener("scroll", function () { if (!raf) raf = requestAnimationFrame(frame); }, { passive: true });
    w.addEventListener("resize", frame);
    frame();
  }
  if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", init); else init();
})();

/* 10. LISTENING MODE (v4-listen.js, loaded the first time it is opened, so
       no page carries it on arrival). A button under the player on episode
       pages with a transcript; #listen opens it straight away. */
(function () {
  "use strict";
  var d = document, w = window;
  var m = /^(.*\/prototypes\/v\d+\/)/.exec(location.pathname);
  var SRC = m ? m[1] + "v4-listen.js" : "/assets/v4/v4-listen.js";
  function init() {
    if (d.body.getAttribute("data-v2") !== "ep") return;
    var player = d.querySelector(".cd-player");
    if (!player || !d.querySelector(".cd-line")) return;
    // the usability pass (11): the button is in the page (tools/v4_ux.py), so the hero does not grow
    // under the reader; (12) v4-listen.js names the screen it opens once that screen exists
    var b = d.querySelector(".v4-ls-open"), loading = false;
    if (!b) return;
    function open() {
      if (w.V4_LISTEN) { w.V4_LISTEN.open(b); return; }
      if (loading) return;
      loading = true;
      var s = d.createElement("script");
      s.src = SRC;
      s.onload = function () { loading = false; if (w.V4_LISTEN) w.V4_LISTEN.open(b); };
      s.onerror = function () { loading = false; b.hidden = true; };
      d.head.appendChild(s);
    }
    b.addEventListener("click", open);
    if (location.hash === "#listen") open();
  }
  if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", init); else init();
})();

/* 16. THE GLOW AND THE GROUND (owner, 4 Oct 2026: "the immersiveness to the
       max"). The episode's own picture, blurred, glows behind its player and
       behind the listening screen. Hero pictures, footage and the episode
       globe shift a few pixels against the pointer, or against a phone's
       tilt where the phone gives it without asking (an iPhone asks first, so
       there it stays still). Reduced motion: nothing moves. */
(function () {
  "use strict";
  var d = document, w = window, root = d.documentElement;
  function glow() {
    var p = d.querySelector(".ep2-hero-media .cd-player");
    var v = p && p.style.getPropertyValue("--cd-poster");
    if (!v) return;
    p.parentNode.style.setProperty("--v4-glow", v);
    var mo = new MutationObserver(function () {
      var ls = d.getElementById("v4Listen");
      if (ls) { ls.style.setProperty("--v4-glow", v); mo.disconnect(); }
    });
    mo.observe(d.body, { childList: true });
  }
  function ground() {
    if (w.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    var tx = 0, ty = 0, x = 0, y = 0, raf = 0, on = false;
    function loop() {
      x += (tx - x) * 0.08; y += (ty - y) * 0.08;
      root.style.setProperty("--px", x.toFixed(3));
      root.style.setProperty("--py", y.toFixed(3));
      raf = (Math.abs(tx - x) + Math.abs(ty - y) > 0.002) ? requestAnimationFrame(loop) : 0;
    }
    function aim(a, b) {
      tx = Math.max(-1, Math.min(1, a)); ty = Math.max(-1, Math.min(1, b));
      if (!on) { on = true; root.classList.add("v4-px"); }
      if (!raf) raf = requestAnimationFrame(loop);
    }
    if (w.matchMedia("(hover: hover) and (pointer: fine)").matches) {
      w.addEventListener("pointermove", function (e) { aim(e.clientX / w.innerWidth * 2 - 1, e.clientY / w.innerHeight * 2 - 1); }, { passive: true });
      return;
    }
    if (!("DeviceOrientationEvent" in w) || typeof DeviceOrientationEvent.requestPermission === "function") return;
    var b0 = null;
    w.addEventListener("deviceorientation", function (e) {
      if (e.gamma === null || e.beta === null) return;
      if (b0 === null) b0 = e.beta;
      b0 += (e.beta - b0) * 0.01;          // the way it is held drifts back to level
      aim(e.gamma / 22, (e.beta - b0) / 22);
    }, { passive: true });
  }
  // the ground parallax is off (the award pass, owner 4 Oct: one motion language);
  // ground() stays for a later look
  function init() { glow(); }
  if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", init); else init();
})();

/* ===========================================================================
   LIVE FROM THE FEED (podcast, "Night flight"): the ring around the playing
   episode's art fills with the episode. rss-feed.js (do-not-modify, untouched)
   already writes the progress bar's width; this copies it into --p on the row,
   which the ring in v2.css reads.
   ========================================================================= */
(function () {
  // this script loads in the head: the list is looked for once the page is read (it was looked for before it
  // existed, and the ring never filled; audit 7.5)
  function init() {
    var grid = document.getElementById("liveFeedGrid");
    if (!grid || !window.MutationObserver) return;
    new MutationObserver(function (list) {
      for (var i = 0; i < list.length; i++) {
        var t = list[i].target;
        if (!t.classList || !t.classList.contains("ep-progress-fill")) continue;
        var row = t.closest(".ep-row");
        if (row) row.style.setProperty("--p", ((parseFloat(t.style.width) || 0) / 100).toFixed(4));
      }
    }).observe(grid, { subtree: true, attributes: true, attributeFilter: ["style"] });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();

/* 17. FOLDS THAT GLIDE (owner, 20 Oct 2026: "every time i click read more it
      opens up without any smoothness, feels very abrupt"). Every fold on a v4
      page (Read more, the trip notes, Why fly with us, What you can expect,
      the trips' questions, the sitemap's series) opens and closes on the
      site's curve: its height eases from the summary to the whole, and what
      it opens fades up into place; closing eases it back. The knowledge base
      questions glide by their own page's script (tools/v4_polish.py) and are
      left to it. Reduced motion: a fold opens at once, as before. */
(function () {
  "use strict";
  var w = window, d = document;
  if (!d.addEventListener || (w.matchMedia && w.matchMedia("(prefers-reduced-motion: reduce)").matches)) return;
  var EASE = "cubic-bezier(.2,.8,.2,1)";
  d.addEventListener("click", function (e) {
    var sum = e.target.closest && e.target.closest("summary");
    if (!sum || e.defaultPrevented || e.button) return;
    var det = sum.parentNode;
    if (!det || det.tagName !== "DETAILS" || det.closest(".faq-r") || !det.animate) return;
    if (e.target.closest("a,button,input,select,textarea") && e.target.closest("a,button,input,select,textarea") !== sum) return;
    e.preventDefault();
    if (det.__fold) det.__fold.cancel();
    var start = det.offsetHeight, kids, end;
    // both heights measured as the page lays the fold out, before it is clipped for the glide
    if (det.open) { det.open = false; end = det.offsetHeight; det.open = true; }
    else { det.open = true; end = det.offsetHeight; }
    det.style.overflow = "hidden"; det.style.boxSizing = "border-box";
    function done() { det.__fold = null; det.style.overflow = det.style.boxSizing = ""; }
    // a long fold takes longer than a short one, so neither rushes nor drags
    var dur = Math.max(360, Math.min(820, 300 + Math.abs(end - start) * 0.45));
    det.__fold = det.animate({ height: [start + "px", end + "px"] }, { duration: dur, easing: EASE });
    if (end < start) {
      det.__fold.onfinish = function () { det.open = false; done(); };
    } else {
      det.__fold.onfinish = done;
      kids = [].slice.call(det.children).filter(function (k) { return k !== sum; });
      kids.forEach(function (k, i) {
        if (k.animate) k.animate({ opacity: [0, 1], transform: ["translateY(8px)", "none"] }, { duration: 460, delay: 70 + i * 40, easing: EASE, fill: "backwards" });
      });
    }
  });
})();

/* 18. THE PLAYER THAT STAYS (owner, 15 Dec 2026: "it should play like spotify or any other application even when
       the user goes to home screen or some other window and of course when they are browsing the site, and the
       drop down thingy which plays in the top bar in the phone should have those 15 sec forward and rewind
       buttons"). One audio element, owned by the window the visitor opened, plays every episode: listening mode
       (v4-listen.js) plays through it. While it plays:
         - the phone's and the computer's own media controls (lock screen, the drop-down, the notification) show
           the episode with 15 seconds back and forward, play and pause, and a scrubber (the Media Session API);
         - a bar at the foot of every page shows it: the episode, its time, 15 back, play or pause, 15 forward,
           a way back to its listening mode, and a close;
         - a link to another page of the site does not stop it: the page stays where it is, hidden, and the next
           pages open in a frame over it, the address bar following them, Back and Forward too. A new tab, a link
           off the site, a download or a reload leaves as before;
         - a reload or a page the frame could not keep remembers where it was (this tab only), and the bar comes
           back paused at that point, or playing again if the browser allows it.
       In the frame this script finds the window's player and uses it, so there is only ever one sound. */
(function () {
  "use strict";
  var w = window, d = document, top0 = null;
  try { if (w.top !== w && w.top.location.origin === location.origin) top0 = w.top; } catch (e) {}
  if (top0) {
    // a page in the frame: the window's player is the player
    var hook = function () { if (top0.V4_DOCK) { w.V4_DOCK = top0.V4_DOCK; top0.V4_DOCK.frame(w); top0.V4_DOCK.adoptWindow(w); } };
    if (top0.V4_DOCK) hook(); else top0.addEventListener("v4dockready", hook);
    return;
  }
  var KEY = "v4-dock", ms = "mediaSession" in navigator ? navigator.mediaSession : null;
  var audio = new Audio(); audio.preload = "metadata";
  var cur = null;            // { src, title, page, art }
  var bar = null, shell = null, home = location.href, homeTitle = d.title, lastSave = 0, lastPos = 0;
  function abs(u) { try { return new URL(u, location.href).href; } catch (e) { return u; } }
  function clock(s) {
    s = Math.max(0, Math.floor(s || 0));
    var h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60, x = s % 60;
    return (h ? h + ":" + (m < 10 ? "0" : "") : "") + m + ":" + (x < 10 ? "0" : "") + x;
  }
  function store(force) {
    var now = Date.now();
    if (!force && now - lastSave < 2000) return;
    lastSave = now;
    try {
      if (!cur) { sessionStorage.removeItem(KEY); return; }
      sessionStorage.setItem(KEY, JSON.stringify({ src: cur.src, title: cur.title, page: cur.page, art: cur.art,
        t: audio.currentTime || cur.t || 0, playing: !audio.paused && !audio.ended, at: now }));
    } catch (e) {}
  }
  function meta() {
    if (!ms || !cur || !w.MediaMetadata) return;
    try {
      ms.metadata = new MediaMetadata({ title: cur.title, artist: "Paragliding Atlas Podcast", album: "Paragliding Atlas",
        artwork: cur.art ? [{ src: cur.art, sizes: "1200x630" }] : [] });
    } catch (e) {}
  }
  function position() {
    var a = (typeof active !== "undefined" && active) || audio;
    if (!ms || !ms.setPositionState || !isFinite(a.duration) || !a.duration) return;
    try { ms.setPositionState({ duration: a.duration, playbackRate: a.playbackRate || 1, position: Math.min(a.duration, a.currentTime || 0) }); } catch (e) {}
  }
  function play() { if (!cur) return; var p = audio.play(); if (p && p.catch) p.catch(function () { paint(); }); }
  function pause() { audio.pause(); }
  function by(s) {
    if (!cur) return;
    var dur = isFinite(audio.duration) ? audio.duration : Infinity;
    try { audio.currentTime = Math.max(0, Math.min(dur - 0.5, (audio.currentTime || 0) + s)); } catch (e) {}
    position(); paint();
  }
  /* The phone's controls follow whichever player plays: this one, or another on the page (the podcast page's newest
     episode, the feed's rows). Every start sets the 15-second skips again: an iPhone keeps only the controls set
     while something plays, and shows the skips only when there is no previous or next track. */
  var active = audio;
  function other() { return active && active !== audio; }
  function aPlay() { if (other()) { var p = active.play(); if (p && p.catch) p.catch(function () {}); } else play(); }
  function aPause() { if (other()) active.pause(); else pause(); }
  function aBy(x) {
    if (!other()) { by(x); return; }
    var dur = isFinite(active.duration) ? active.duration : Infinity;
    try { active.currentTime = Math.max(0, Math.min(dur - 0.5, (active.currentTime || 0) + x)); } catch (e) {}
    position();
  }
  function aTo(e) {
    if (!e || typeof e.seekTime !== "number") return;
    if (e.fastSeek && active.fastSeek) active.fastSeek(e.seekTime); else active.currentTime = e.seekTime;
    position(); paint();
  }
  function handlers(session) {
    if (!session) return;
    var act = function (a, f) { try { session.setActionHandler(a, f); } catch (e) {} };
    act("play", aPlay);
    act("pause", aPause);
    act("stop", function () { if (other()) active.pause(); else stop(); });
    act("seekbackward", function (e) { aBy(-((e && e.seekOffset) || 15)); });
    act("seekforward", function (e) { aBy((e && e.seekOffset) || 15); });
    act("seekto", aTo);
    act("previoustrack", null); act("nexttrack", null);
  }
  handlers(ms);
  function named(el, win) {
    var dd = win.document, src = el.currentSrc || el.src || "", t = el._v4title || "";
    if (!t) { var box = el.closest ? el.closest("[data-title]") : null; if (box) t = box.getAttribute("data-title"); }
    if (!t && src) {
      // the card that holds this file (the podcast page's newest episode, a feed row)
      var hit = [].filter.call(dd.querySelectorAll("[data-audio]"), function (x) { try { return new URL(x.getAttribute("data-audio"), dd.baseURI).href === src; } catch (e) { return false; } })[0];
      if (hit) { var h = hit.querySelector("h2, h3, .ep-title, a[href*='episodes/'], b, strong"); t = hit.getAttribute("data-title") || (h && h.textContent) || ""; }
    }
    if (!t) { var row = dd.querySelector(".ep-row.playing .ep-title, .ep-row.playing h3"); if (row) t = row.textContent; }
    if (!t) { var h1 = dd.querySelector(".ep2-h1, h1"); t = h1 ? h1.textContent : dd.title; }
    var og = dd.querySelector('meta[property="og:image"]');
    return { title: (t || "Paragliding Atlas Podcast").replace(/\s+/g, " ").trim(), art: og ? og.content : "" };
  }
  function take(el, win, session) {
    if (el === audio) { if (other() && !active.paused) active.pause(); active = audio; meta(); }
    else {
      if (!audio.paused) audio.pause();
      if (other() && active !== el && !active.paused) active.pause();
      active = el;
      if (!el._v4seen) {
        el._v4seen = 1;
        ["timeupdate", "play", "pause", "ratechange", "durationchange"].forEach(function (ev) {
          el.addEventListener(ev, function () {
            if (active !== el) return;
            var now = Date.now();
            if (ev !== "timeupdate" || now - lastPos > 4000) { lastPos = now; position(); }
            if (ms) try { ms.playbackState = el.paused ? "paused" : "playing"; } catch (e) {}
          });
        });
      }
      var n = named(el, win || w);
      [ms, session].forEach(function (m) {
        if (!m || !w.MediaMetadata) return;
        try { m.metadata = new (win || w).MediaMetadata({ title: n.title, artist: "Paragliding Atlas Podcast", album: "Paragliding Atlas", artwork: n.art ? [{ src: n.art, sizes: "1200x630" }] : [] }); } catch (e) {}
      });
    }
    handlers(ms); if (session && session !== ms) handlers(session);
  }
  // every audio player in a window reports here as it starts
  function adoptWindow(win) {
    try {
      var P = win.HTMLMediaElement && win.HTMLMediaElement.prototype, session = "mediaSession" in win.navigator ? win.navigator.mediaSession : null;
      if (!P || P._v4dock) return;
      var op = P.play;
      P.play = function () {
        if (this.tagName === "AUDIO" || this === audio) take(this, win, win === w ? null : session);
        return op.apply(this, arguments);
      };
      P._v4dock = 1;
      if (session && win !== w) handlers(session);
    } catch (e) {}
  }
  adoptWindow(w);
  /* load(src, info, at): this episode in the player (the same one carries on where it is) */
  function load(src, info, at) {
    src = abs(src);
    info = info || {};
    if (!cur || cur.src !== src) {
      cur = { src: src, title: info.title || d.title, page: abs(info.page || location.href).split("#")[0], art: info.art ? abs(info.art) : "" };
      audio.src = src;
      if (at) {
        var go = function () { try { audio.currentTime = at; } catch (e) {} audio.removeEventListener("loadedmetadata", go); };
        if (audio.readyState >= 1) go(); else audio.addEventListener("loadedmetadata", go);
      }
    } else {
      if (info.title) cur.title = info.title;
      if (info.art) cur.art = abs(info.art);
      if (typeof at === "number" && Math.abs((audio.currentTime || 0) - at) > 1) try { audio.currentTime = at; } catch (e) {}
    }
    meta(); show(); store(true);
    return audio;
  }
  function is(src) { return !!cur && cur.src === abs(src); }
  function stop() {
    audio.pause();
    cur = null;
    try { audio.removeAttribute("src"); audio.load(); } catch (e) {}
    if (ms) { try { ms.metadata = null; ms.playbackState = "none"; } catch (e) {} }
    store(true);
    if (bar) bar.hidden = true;
    d.documentElement.classList.remove("v4-dock-on");
    if (shell) { var u = here(); location.replace(u); }   // leave the frame: its page, as a page of its own
  }

  /* ---- the bar ---- */
  var I = {
    back: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5a7 7 0 1 1-6.6 4.7" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/><path d="M4.6 4.2 5.2 9.5l5.1-1.6" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/><text x="12" y="15.2" text-anchor="middle" font-size="7.4" font-weight="700" fill="currentColor" font-family="inherit">15</text></svg>',
    fwd: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5a7 7 0 1 0 6.6 4.7" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/><path d="M19.4 4.2 18.8 9.5l-5.1-1.6" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/><text x="12" y="15.2" text-anchor="middle" font-size="7.4" font-weight="700" fill="currentColor" font-family="inherit">15</text></svg>',
    pp: '<svg viewBox="0 0 24 24" aria-hidden="true"><path class="i-play" d="M8 5l12 7-12 7z" fill="currentColor"/><path class="i-pause" d="M7 5h4v14H7zM14 5h4v14h-4z" fill="currentColor"/></svg>',
    x: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" stroke="currentColor" stroke-width="1.6" fill="none" stroke-linecap="round"/></svg>'
  };
  function build() {
    if (bar) return;
    bar = d.createElement("div");
    bar.className = "v4-dock";
    bar.hidden = true;
    bar.setAttribute("role", "region");
    bar.setAttribute("aria-label", "Now playing");
    bar.innerHTML =
      '<i class="v4-dk-p" aria-hidden="true"></i>' +
      '<a class="v4-dk-open" href="#"><span class="v4-dk-art" aria-hidden="true"></span><span class="v4-dk-tx"><span class="v4-dk-t"></span><span class="v4-dk-time"></span></span></a>' +
      '<button type="button" class="v4-dk-b" aria-label="Back 15 seconds">' + I.back + '</button>' +
      '<button type="button" class="v4-dk-pp" aria-label="Play">' + I.pp + '</button>' +
      '<button type="button" class="v4-dk-f" aria-label="Forward 15 seconds">' + I.fwd + '</button>' +
      '<button type="button" class="v4-dk-x" aria-label="Close the player">' + I.x + '</button>';
    d.body.appendChild(bar);
    bar.querySelector(".v4-dk-b").addEventListener("click", function () { by(-15); });
    bar.querySelector(".v4-dk-f").addEventListener("click", function () { by(15); });
    bar.querySelector(".v4-dk-pp").addEventListener("click", function () { if (audio.paused) play(); else pause(); });
    bar.querySelector(".v4-dk-x").addEventListener("click", stop);
    bar.querySelector(".v4-dk-open").addEventListener("click", function (e) {
      e.preventDefault();
      if (!cur) return;
      var to = cur.page + "#listen";
      if (shell) { go(to); return; }
      if (abs(location.href).split("#")[0] === cur.page && w.V4_LISTEN) { w.V4_LISTEN.open(); return; }
      if (abs(location.href).split("#")[0] === cur.page) { var lb = d.querySelector(".v4-ls-open"); if (lb) lb.click(); return; }
      if (!audio.paused) { go(to); return; }
      store(true); location.href = to;
    });
  }
  function show() {
    build();
    if (!cur) return;
    bar.hidden = false;
    d.documentElement.classList.add("v4-dock-on");
    bar.querySelector(".v4-dk-t").textContent = cur.title;
    bar.querySelector(".v4-dk-open").href = cur.page + "#listen";
    bar.querySelector(".v4-dk-open").setAttribute("aria-label", "Open listening mode: " + cur.title);
    var art = bar.querySelector(".v4-dk-art");
    art.style.backgroundImage = cur.art ? 'url("' + cur.art.replace(/"/g, "%22") + '")' : "";
    paint();
  }
  function paint() {
    if (!bar || !cur) return;
    var on = !audio.paused && !audio.ended;
    bar.classList.toggle("is-playing", on);
    bar.querySelector(".v4-dk-pp").setAttribute("aria-label", on ? "Pause" : "Play");
    var dur = isFinite(audio.duration) ? audio.duration : 0;
    bar.querySelector(".v4-dk-time").textContent = clock(audio.currentTime) + (dur ? " / " + clock(dur) : "");
    bar.style.setProperty("--p", dur ? Math.min(1, (audio.currentTime || 0) / dur).toFixed(4) : "0");
    if (ms) { try { ms.playbackState = on ? "playing" : "paused"; } catch (e) {} }
  }
  ["play", "pause", "ended", "seeked", "loadedmetadata", "durationchange"].forEach(function (ev) {
    audio.addEventListener(ev, function () { paint(); position(); store(true); });
  });
  audio.addEventListener("timeupdate", function () {
    paint(); store();
    var now = Date.now(); if (now - lastPos > 4000) { lastPos = now; position(); }
  });
  w.addEventListener("pagehide", function () { store(true); });

  /* ---- the frame: the site goes on over the page that holds the player ---- */
  function here() {
    if (!shell) return location.href;
    try { return shell.contentWindow.location.href; } catch (e) { return location.href; }
  }
  function go(url) {
    if (!shell) {
      if (w.V4_LISTEN && d.documentElement.classList.contains("v4-ls-on")) try { w.V4_LISTEN.close(); } catch (e) {}
      home = location.href; homeTitle = d.title;
      shell = d.createElement("iframe");
      shell.className = "v4-shell";
      shell.title = "Paragliding Atlas";
      shell.setAttribute("allow", "autoplay; fullscreen; picture-in-picture; clipboard-write; web-share");
      shell.setAttribute("allowfullscreen", "");
      shell.addEventListener("load", synced);
      shell.src = url;
      d.body.appendChild(shell);
      d.documentElement.classList.add("v4-shelled");
      try { history.pushState({ v4shell: 1 }, "", url); } catch (e) {}
    } else {
      try { shell.contentWindow.location.href = url; } catch (e) { shell.src = url; }
    }
  }
  function synced() {
    var f = shell.contentWindow, u;
    try { u = f.location.href; } catch (e) { return; }
    if (u === "about:blank") return;
    try { if (u !== location.href) history.replaceState({ v4shell: 1 }, "", u); } catch (e) {}
    try { d.title = f.document.title; } catch (e) {}
    try { f.focus(); } catch (e) {}
  }
  w.addEventListener("popstate", function () {
    if (!shell) return;
    // Back to the page that holds the player: show it again
    if (location.href.split("#")[0] === home.split("#")[0]) {
      shell.remove(); shell = null;
      d.documentElement.classList.remove("v4-shelled");
      d.title = homeTitle;
      return;
    }
    try { if (shell.contentWindow.location.href !== location.href) shell.contentWindow.location.replace(location.href); } catch (e) {}
  });
  function leaves(a, e) {
    if (!a || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return null;
    if ((a.target && a.target !== "_self" && a.target !== "_top") || a.hasAttribute("download")) return null;
    var u; try { u = new URL(a.href, location.href); } catch (x) { return null; }
    if (u.origin !== location.origin || !/^https?:$/.test(u.protocol)) return null;
    if (/\.(pdf|ics|mp3|m4a|zip|jpe?g|png|webp|svg|xml|txt|json)$/i.test(u.pathname)) return null;
    var me = new URL(location.href);
    if (u.pathname === me.pathname && u.search === me.search && u.hash) return null;   // a place on this page
    return u.href;
  }
  // a page of the site, while something plays: open it in the frame
  d.addEventListener("click", function (e) {
    if (shell || !cur || audio.paused) { adopt(e); if (shell || !cur || audio.paused) return; }
    var a = e.target.closest && e.target.closest("a[href]");
    var u = leaves(a, e); if (!u) return;
    e.preventDefault();
    go(u);
  }, true);
  d.addEventListener("submit", function (e) {
    var f = e.target;
    if (shell || !cur || audio.paused || !f || (f.method || "get").toLowerCase() !== "get" || (f.target && f.target !== "_self")) return;
    var u; try { u = new URL(f.action || location.href, location.href); } catch (x) { return; }
    if (u.origin !== location.origin) return;
    e.preventDefault();
    u.search = new URLSearchParams(new FormData(f)).toString();
    go(u.href);
  }, true);
  // another player on this page (the home page's latest episode, an audio-only episode's own player) is playing as
  // a link is followed: the player takes it over where it is, so it carries on
  function adopt(e) {
    var a = e.target.closest && e.target.closest("a[href]");
    if (!leaves(a, e)) return;
    var el = [].filter.call(d.querySelectorAll("audio"), function (x) { return !x.paused && !x.ended && x.currentSrc; })[0];
    if (!el) return;
    var box = el.closest("[data-title]"), h1 = d.querySelector(".ep2-h1, h1");
    var og = d.querySelector('meta[property="og:image"]');
    var t = el.currentTime;
    load(el.currentSrc, { title: (box && box.getAttribute("data-title")) || el.getAttribute("aria-label") || (h1 ? h1.textContent.trim() : d.title),
      page: (box && box.getAttribute("data-page")) || location.href, art: og ? og.content : "" }, t);
    el.pause();
    play();
  }
  // a page in the frame: its links off the site open beside it, and its own sound pauses the player
  function frame(fw) {
    var fd = fw.document;
    fd.addEventListener("click", function (e) {
      var a = e.target.closest && e.target.closest("a[href]");
      if (!a || e.defaultPrevented) return;
      var u; try { u = new URL(a.href, fw.location.href); } catch (x) { return; }
      if (/^https?:$/.test(u.protocol) && u.origin !== location.origin && (!a.target || a.target === "_self" || a.target === "_top")) {
        a.target = "_blank"; a.rel = "noopener";
      }
    }, true);
    fd.addEventListener("play", function (e) { if (e.target !== audio) pause(); }, true);
    // the bar is outside the frame; a page's own player that plays the same file hands over to it
  }

  /* ---- coming back after a reload, or a page that was not kept ---- */
  function resume() {
    var s; try { s = JSON.parse(sessionStorage.getItem(KEY) || "null"); } catch (e) { s = null; }
    if (!s || !s.src) return;
    load(s.src, { title: s.title, page: s.page, art: s.art }, s.t || 0);
    if (s.playing && Date.now() - s.at < 15000) play();
  }
  w.V4_DOCK = { audio: audio, load: load, is: is, play: play, pause: pause, by: by, stop: stop, frame: frame, go: go, adoptWindow: adoptWindow };
  function ready() { build(); resume(); try { w.dispatchEvent(new Event("v4dockready")); } catch (e) {} }
  if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", ready); else ready();
})();

/* The travelling orange lead on each section rule (owner, 20 Dec 2026; back on its own, without the smooth
   scroll, 22 Dec). As a section head moves up the screen, its orange lead glides right, grows a little,
   softens at both ends, and fades away as the head nears the top; scrolling back brings it home. Heads inside
   the opening (hero) are left alone. Only heads on screen are measured, once per frame, and only while the
   page scrolls. prefers-reduced-motion: nothing runs and the lead stays as it is. CSS: src/v2.css (.kh-run). */
(function () {
  "use strict";
  var w = window, d = document;
  if (!("IntersectionObserver" in w) || !w.CSS || !CSS.supports("color", "color-mix(in srgb, red 50%, transparent)")) return;
  var still = w.matchMedia ? w.matchMedia("(prefers-reduced-motion: reduce)") : null;
  if (still && still.matches) return;
  var live = new Set(), queued = false;
  var ease = function (t) { return t * t * (3 - 2 * t); };
  function run() {
    queued = false;
    var vh = w.innerHeight;
    live.forEach(function (h) {
      var r = h.getBoundingClientRect();
      if (h.classList.contains("v4-call")) {
        // the booking band: 0 as its top line enters low on the screen, 1 by the time it is a fifth of the way down
        var q = Math.max(0, Math.min(1, (vh * 0.92 - r.top) / (vh * 0.72)));
        var lw = parseFloat(getComputedStyle(h, "::after").width) || r.width;   // the top line, bleed included
        var g = ease(Math.min(1, q * 3)), seg = lw * 0.3;
        h.style.setProperty("--kh-x", (ease(q) * (lw - seg)).toFixed(1) + "px");
        h.style.setProperty("--kh-w", seg.toFixed(1) + "px");
        h.style.setProperty("--kh-s", g.toFixed(3));
        h.style.setProperty("--kh-gx", (ease(q) * 100).toFixed(2) + "%");
        return;
      }
      var p = Math.max(0, Math.min(1, (vh * 0.72 - r.bottom) / (vh * 0.72)));   // 0 low on screen, 1 at the top
      var grow = ease(Math.min(1, p * 3));
      h.style.setProperty("--kh-x", (p * r.width * 0.55).toFixed(1) + "px");
      h.style.setProperty("--kh-w", (2.5 + 4 * grow).toFixed(3) + "rem");
      h.style.setProperty("--kh-s", grow.toFixed(3));
      h.style.setProperty("--kh-a", (1 - ease(Math.max(0, (p - 0.6) / 0.4))).toFixed(3));
    });
  }
  function queue() { if (!queued) { queued = true; requestAnimationFrame(run); } }
  function arm() {
    var hero = d.querySelector(":is(.page-wrap,#v4-main)>:is(.kit-hero,header)");
    var heads = [].filter.call(d.querySelectorAll(".kit-head:not(.is-center)"), function (h) { return !(hero && hero.contains(h)); });
    if (!heads.length && !d.querySelector(".sl .v4-call")) return;
    var seen = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) live.add(e.target); else live.delete(e.target); });
      queue();
    });
    heads.forEach(function (h) { h.classList.add("kh-run"); seen.observe(h); });
    [].forEach.call(d.querySelectorAll(".sl .v4-call"), function (b) { b.classList.add("kh-run"); seen.observe(b); });
    w.addEventListener("scroll", queue, { passive: true });
    w.addEventListener("resize", queue, { passive: true });
  }
  if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", arm); else arm();
})();

/* 19. A LONE EPISODE'S PLAY BUTTON PLAYS (audit 22 Dec 2026, 8.7). A knowledge base page with a single episode shows
   it as a feature, its still large under the site's video button (src/v2.css). The tile is the pop-up's link
   (episode-modal.js opens it on any press); a press on the play button itself opens the pop-up with the film already
   playing, by pressing the pop-up's own play once it is there. A modified press (a new tab) is left alone. */
(function () {
  var d = document;
  d.addEventListener("click", function (e) {
    var p = e.target.closest && e.target.closest(".ep-tile .md-play");
    if (!p || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;
    setTimeout(function () {
      var b = d.querySelector("#epModalOverlay.active button.kb-med");
      if (b) b.click();
    }, 0);
  }, true);
})();

/* 20. THE KNOWLEDGE BASE HUB'S ROWS OF EPISODES (audit 22 Dec 2026, 8.8): the site's rail arrows under each row (the home
   page's, v2-home.js), shown only when the row holds more than fits, each disabled at its end; the row's fade at its
   right goes when its end is in view (src/v2.css). The row stays a native scroller: finger, trackpad, keyboard. */
(function () {
  var d = document, w = window;
  function arm() { [].forEach.call(d.querySelectorAll(".clb-strip"), one); }
  if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", arm); else arm();
  function one(rail) {
    var more = rail.nextElementSibling, nav = more && more.querySelector(".clb-nav");
    var btns = nav ? nav.querySelectorAll("button[data-dir]") : [];
    function sync() {
      var max = rail.scrollWidth - rail.clientWidth - 2;
      rail.classList.toggle("is-end", rail.scrollLeft >= max);
      if (btns.length < 2) return;
      nav.hidden = max <= 0;
      btns[0].disabled = rail.scrollLeft <= 2;
      btns[1].disabled = rail.scrollLeft >= max;
    }
    [].forEach.call(btns, function (b) {
      b.addEventListener("click", function () {
        var reduce = w.matchMedia && w.matchMedia("(prefers-reduced-motion: reduce)").matches;
        rail.scrollBy({ left: +b.getAttribute("data-dir") * rail.clientWidth * 0.8, behavior: reduce ? "auto" : "smooth" });
      });
    });
    rail.addEventListener("scroll", sync, { passive: true });
    w.addEventListener("resize", sync);
    w.addEventListener("load", sync);
    sync();
  }
})();

/* 21. A STILL SMALLER THAN ITS BOX (audit 22 Dec 2026, 8.8). YouTube answers a film's missing large still
   (maxresdefault, sddefault) with a 120 x 90 grey placeholder, not an error, so the onerror fallbacks never ran and a
   film without one showed that smudge blown up to its box. A still that arrives that small is swapped for the film's
   480px still (hqdefault, which every film has; its 4:3 bands fall outside a 16:9 crop). */
(function () {
  var d = document;
  function check(img) {
    var m = /i\.ytimg\.com\/vi\/([\w-]+)\/(maxresdefault|sddefault)\.jpg/.exec(img.currentSrc || img.src);
    if (!m || !img.naturalWidth) return;
    // the placeholder is 4:3 where a large still is 16:9; read from the shape, because an image chosen from a srcset
    // reports a size scaled to its slot, not its own
    var w = img.naturalWidth, h = img.naturalHeight || 1;
    if (m[2] === "maxresdefault" ? w / h >= 1.5 : (w > 120 || img.hasAttribute("srcset"))) return;
    img.removeAttribute("srcset"); img.removeAttribute("sizes");
    img.src = "https://i.ytimg.com/vi/" + m[1] + "/hqdefault.jpg";
  }
  function arm(img) {
    if (img.complete) check(img);
    else img.addEventListener("load", function () { check(img); }, { once: true });
  }
  function all() { [].forEach.call(d.querySelectorAll('img[src*="i.ytimg.com/vi/"],img[srcset*="i.ytimg.com/vi/"]'), arm); }
  if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", all); else all();
})();

/* 22. THE IN-PAGE BARS (audit 22 Dec 2026, 10.1): the trips' chapters and the knowledge base's "On this page".
   A bar that runs past the screen fades only where more of it follows, over as much as is hidden there (is-l, is-r,
   --fl, --fr; src/v2.css), so a word whole in view is never faded and the bar's end shows it is the end. The knowledge base's bar marks the chapter being read
   and brings it into view with the one before it whole at the bar's left inset, as the trips' bar does
   (src/v4-calm.js), and it lets go when its last chapter ends: past the questions it leaves with the page, as if
   its box ended with the article, and comes back on the way up. Reduced motion: the bar jumps instead of gliding. */
(function () {
  "use strict";
  var d = document, w = window;
  function init() {
    var bar = d.querySelector(".dst-jump"), sc = bar && bar.querySelector(".dst-jump-in");
    if (!sc) return;
    // the fade on each side as wide as what is hidden there, 40px at most (src/v2.css)
    function edges() {
      var max = sc.scrollWidth - sc.clientWidth, l = max > 1 ? Math.max(0, sc.scrollLeft) : 0, r = max > 1 ? Math.max(0, max - sc.scrollLeft) : 0;
      sc.classList.toggle("is-l", l > 1);
      sc.classList.toggle("is-r", r > 1);
      sc.style.setProperty("--fl", Math.round(Math.min(40, l)) + "px");
      sc.style.setProperty("--fr", Math.round(Math.min(40, r)) + "px");
    }
    sc.addEventListener("scroll", edges, { passive: true });
    w.addEventListener("resize", edges, { passive: true });
    w.addEventListener("load", edges);
    if (d.fonts && d.fonts.ready) d.fonts.ready.then(edges);
    edges();
    // the trips' bar marks its chapter itself (src/v4-calm.js)
    if (!bar.classList.contains("v4u-jump") || d.documentElement.classList.contains("v4-calm")) return;
    var reduce = w.matchMedia && w.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var secs = [], links = [].slice.call(sc.querySelectorAll('a[href^="#"]')).filter(function (a) {
      var s = d.getElementById(decodeURIComponent(a.getAttribute("href").slice(1)));
      if (s) secs.push(s);
      return !!s;
    });
    if (!links.length) return;
    var cur = -1, off = 0, queued = false;
    function set(c) {
      if (c === cur) return;
      cur = c;
      links.forEach(function (a, k) { if (k === c) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); });
      var max = sc.scrollWidth - sc.clientWidth, a = links[c], l = a.offsetLeft - sc.scrollLeft;
      if (max <= 1 || (l >= 0 && l + a.offsetWidth <= sc.clientWidth)) return;   // already whole in view
      var to = Math.max(0, Math.min(max, links[Math.max(0, c - 1)].offsetLeft - links[0].offsetLeft));
      if (Math.abs(to - sc.scrollLeft) > 1) sc.scrollTo({ left: to, behavior: reduce ? "auto" : "smooth" });
    }
    function frame() {
      queued = false;
      // the chapter being read: the last whose top is above the middle of the screen (before the first, the first)
      var mid = w.innerHeight * 0.5, c = 0;
      for (var k = 0; k < secs.length; k++) if (secs[k].getBoundingClientRect().top <= mid) c = k;
      set(c);
      // past the last chapter the bar goes up with it
      var h = bar.offsetHeight, end = secs[secs.length - 1].getBoundingClientRect().bottom;
      var to = Math.max(-h - 2, Math.min(0, Math.round(end - h)));
      if (to !== off) {
        off = to;
        bar.style.transform = off ? "translate3d(0," + off + "px,0)" : "";
        bar.style.visibility = off <= -h - 2 ? "hidden" : "";
      }
    }
    function kick() { if (!queued) { queued = true; w.requestAnimationFrame(frame); } }
    w.addEventListener("scroll", kick, { passive: true });
    w.addEventListener("resize", kick, { passive: true });
    d.addEventListener("toggle", kick, true);
    frame();
  }
  if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", init); else init();
})();

/* 23. THE FOOTER ON A PHONE (audit 22 Dec 2026, 10.4, the parts that leave its contents as the owner chose them): its
   four menus fold, each under its own heading, so the footer is about half as tall, and a press on a heading opens
   its links. A wider screen, and a page without script, show every menu open, as before. The headings keep their
   words (a translated page's too); each becomes a button inside its heading, which says whether it is open. */
(function () {
  "use strict";
  var d = document, w = window;
  function init() {
    var cols = [].slice.call(d.querySelectorAll("footer .v4f-on .footer-col:not(.footer-brand)")).filter(function (c) { return c.querySelector("h2"); });
    if (!cols.length || !w.matchMedia) return;
    var mq = w.matchMedia("(max-width:35em)");
    cols.forEach(function (c, i) {
      var h = c.querySelector("h2"), box = d.createElement("div");
      box.className = "v4f-c"; box.id = "v4f-c" + i;
      while (h.nextSibling) box.appendChild(h.nextSibling);
      c.appendChild(box);
      c._h = h; c._words = h.innerHTML;
    });
    function fold(on) {
      cols.forEach(function (c) {
        var h = c._h;
        if (on && !c.classList.contains("v4f-fold")) {
          var b = d.createElement("button");
          b.type = "button"; b.className = "v4f-t";
          b.setAttribute("aria-expanded", "false"); b.setAttribute("aria-controls", c.lastChild.id);
          b.innerHTML = c._words + '<i aria-hidden="true"></i>';
          b.addEventListener("click", function () {
            var open = c.classList.toggle("is-open");
            b.setAttribute("aria-expanded", open ? "true" : "false");
          });
          h.innerHTML = ""; h.appendChild(b);
          c.classList.add("v4f-fold");
        } else if (!on && c.classList.contains("v4f-fold")) {
          h.innerHTML = c._words;
          c.classList.remove("v4f-fold", "is-open");
        }
      });
    }
    fold(mq.matches);
    if (mq.addEventListener) mq.addEventListener("change", function (e) { fold(e.matches); });
    else if (mq.addListener) mq.addListener(function (e) { fold(e.matches); });
  }
  if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", init); else init();
})();
