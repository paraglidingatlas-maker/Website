/* v4-ux-media.js: the usability pass, item 6 (and 23). Inlined in the head of the
   home page and the trip pages by tools/v4_ux.py, so it runs before the clip
   loader in script.js; edit here, then run python3 tools/v4_ux.py.

   6. Weight on a phone. A picture that waits (data-v4-src, written by
      tools/v4_ux.py) is fetched only when it is about to be seen: a trip hero's
      slide just before the slideshow turns to it (or at once, when a tab or a
      swipe asks for it), the home page's four expedition photographs when the
      fly-through comes near, a breaker's photograph (tools/v4_breakers.py)
      when its band is about 600px away. The hero clips: on a phone held upright, the clip
      cut to what an upright screen shows (img/clips, tools/v4_phone_media.py,
      a third of the bytes); elsewhere the 1080p file only on a wide screen
      (more than 1600px) and the 720p file on a laptop, a tablet or a phone,
      by the width the clip fills, not by the screen (23, 3.11), changed over
      if the window grows; its poster the slide's own photograph, the file
      the page already fetched (3.11). */
(function () {
  "use strict";
  var d = document, w = window;
  var m = location.pathname.match(/^(.*\/prototypes\/v\d+\/)/), BASE = m ? m[1] : "/assets/v4/";
  var PHONE_CLIPS = { bir: 1, hero: 1 };
  function upright() { return w.innerWidth / Math.max(1, w.innerHeight) <= 2 / 3; }
  // the 1080p file only where the clip fills a wide screen (more than 1600px); a laptop, a tablet or a phone takes the
  // 720p file, half the bytes (audit 22 Dec 2026, 3.11: India's laptop hero was 2.7 MB of 1080p, now 1.4 MB)
  function big() { return w.innerWidth > 1600; }
  function want(v) {
    var base = v.getAttribute("data-v4u-base"), name = base.split("/").pop();
    return upright() && PHONE_CLIPS[name] ? BASE + "img/clips/" + name + "-p-720" : base + (big() ? "-1080" : "-720");
  }
  // a hero clip's poster is its slide's own photograph, the very file the browser chose for it (the picture's
  // currentSrc: the upright crop on a phone held upright, the wide one elsewhere), so nothing downloads twice and the
  // clip never stands as an empty box before its first frame (audit 22 Dec 2026, 3.11, rounds 2 to 4 repair)
  function poster(v) {
    var im = v.parentNode && v.parentNode.querySelector("img");
    if (!im || v.hasAttribute("poster")) return;
    var put = function () { if (im.currentSrc && !v.hasAttribute("poster")) v.setAttribute("poster", im.currentSrc); };
    if (im.complete && im.currentSrc) put(); else im.addEventListener("load", put, { once: true });
  }
  function fit(v) {
    if (v.hasAttribute("data-v4u-base") || !v.hasAttribute("data-loop") || v.hasAttribute("data-loop-size")) return;
    if (!v.closest || !v.closest(".khero, .v2-home-hero")) return;
    poster(v);
    v.setAttribute("data-v4u-base", v.getAttribute("data-loop"));
    var t = want(v), i = t.lastIndexOf("-");
    v.setAttribute("data-loop", t.slice(0, i));           // script.js adds "-" + the size
    v.setAttribute("data-loop-size", t.slice(i + 1));
  }
  // the loader in script.js reads these as it runs, at the end of the page: set them as the clips arrive
  var mo = w.MutationObserver && new MutationObserver(function (rs) {
    rs.forEach(function (r) { [].forEach.call(r.addedNodes, function (n) {
      if (n.nodeType !== 1) return;
      if (n.tagName === "VIDEO") fit(n); else if (n.querySelectorAll) [].forEach.call(n.querySelectorAll("video[data-loop]"), fit);
    }); });
  });
  if (mo) mo.observe(d.documentElement, { childList: true, subtree: true });
  var rt = 0;
  w.addEventListener("resize", function () {
    clearTimeout(rt);
    rt = setTimeout(function () {
      [].forEach.call(d.querySelectorAll("video[data-v4u-base]"), function (v) {
        var s = v.currentSrc || "", t = want(v);
        if (!s || s.indexOf(t.split("/").pop() + ".") !== -1) return;
        if (/-1080\./.test(s) && /-720$/.test(t) && t.indexOf("-p-720") === -1) return;     // never trade down for a smaller window
        var at = v.currentTime, on = !v.paused;
        v.src = t + s.slice(s.lastIndexOf("."));
        v.addEventListener("loadedmetadata", function () { try { v.currentTime = at; } catch (e) {} }, { once: true });
        if (on) { var p = v.play(); if (p && p.catch) p.catch(function () {}); }      // preload="none": play is what loads it
      });
    }, 400);
  });

  function wake(el) {
    if (!el) return;
    [].forEach.call(el.querySelectorAll ? el.querySelectorAll("[data-v4-src],[data-v4-srcset]") : [], function (x) {
      if (x.dataset.v4Srcset) { x.srcset = x.dataset.v4Srcset; x.removeAttribute("data-v4-srcset"); }
      if (x.dataset.v4Src) { x.src = x.dataset.v4Src; x.removeAttribute("data-v4-src"); }
    });
  }
  function init() {
    if (mo) { mo.disconnect(); [].forEach.call(d.querySelectorAll("video[data-loop]"), fit); }
    // a trip hero: the slide on screen and the next one, as the slideshow turns
    var slides = [].slice.call(d.querySelectorAll(".khero-slide"));
    if (slides.length > 1) {
      var next = function () {
        var i = slides.findIndex(function (s) { return s.classList.contains("is-on"); });
        wake(slides[i]); wake(slides[(i + 1) % slides.length]);
      };
      slides.forEach(function (s) { new MutationObserver(next).observe(s, { attributes: true, attributeFilter: ["class"] }); });
      // the slideshow first turns 6.5 s after load: the second photograph comes 2 s before that
      var soon = function () { setTimeout(function () { wake(slides[1]); }, 4500); };
      if (d.readyState === "complete") soon(); else w.addEventListener("load", soon, { once: true });
    }
    // a breaker's photograph (tools/v4_breakers.py): when its band comes within about 600px of the screen (audit 3.10)
    var brs = [].slice.call(d.querySelectorAll(".v4br"));
    if (brs.length) {
      if ("IntersectionObserver" in w) {
        var bio = new IntersectionObserver(function (es) {
          es.forEach(function (e) { if (e.isIntersecting) { bio.unobserve(e.target); wake(e.target); } });
        }, { rootMargin: "600px 0px" });
        brs.forEach(function (b) { bio.observe(b); });
      } else brs.forEach(wake);
    }
    // the home page's expedition photographs: on the visitor's first scroll, or when the fly-through shows
    var fb = d.querySelector(".v2-fb-stage");
    if (fb && fb.querySelector("[data-v4-src]")) {
      var go = function () { w.removeEventListener("scroll", go); if (io) io.disconnect(); wake(fb); }, io = null;
      w.addEventListener("scroll", go, { passive: true });
      if ("IntersectionObserver" in w) { io = new IntersectionObserver(function (es) { if (es.some(function (e) { return e.intersectionRatio > 0; })) go(); }); io.observe(fb.closest(".v2-flyby") || fb); }
      else go();
    }
  }
  if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", init); else init();
})();
