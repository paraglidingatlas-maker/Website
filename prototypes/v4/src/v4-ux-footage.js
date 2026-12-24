/* THE FOOTAGE'S PAUSE (the usability pass, 23). Inlined at the end of the pages
   that carry footage, by tools/v4_ux.py; no other page carries it. Beside Wind
   sound in the footer (v2-immersive.js puts that there as the page is ready;
   this runs just after it), the page's footage can be paused, and stays paused
   from page to page until it is played again: script.js starts each loop as it
   comes on screen, and a paused visitor's loops are stopped as they start. Not
   offered for reduced motion, which has no footage. */
(function () {
  var d = document, w = window;
  function keep(v) { try { if (v === undefined) return localStorage.getItem("v4-still"); localStorage.setItem("v4-still", v); } catch (e) { return null; } }
  function init() {
    var wind = d.querySelector(".footer-bottom .v2-wind"), row = d.querySelector(".v4f-k");
    if ((!wind && !row) || d.querySelector(".v4u-still") || (w.matchMedia && w.matchMedia("(prefers-reduced-motion: reduce)").matches)) return;
    var still = keep() === "on", b = d.createElement("button");
    // on the footer's edge like the words under it: a framed button with its words now, no longer a bare mark
    // pulled left to line up (audit 22 Dec 2026, 10.4)
    b.type = "button"; b.className = "v2-wind v4u-still";
    function own(v) { return v.tagName === "VIDEO" && !v.closest(".cd-player, .v4-ls"); }
    // the button says what it does to what: "Pause footage", "Play footage" (audit 22 Dec 2026, 4.11: a bare "||"
    // read as a stray mark), in words beside its mark at every width
    function label() {
      var t = still ? "Play footage" : "Pause footage";
      b.setAttribute("aria-label", t); b.title = t;
      b.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
        (still ? '<path d="M7 5l12 7-12 7z"/>' : '<path d="M8 5v14"/><path d="M16 5v14"/>') + '</svg><span class="v4-wind-l" aria-hidden="true">' + t + "</span>";
    }
    function inView(v) {
      var r = v.getBoundingClientRect(), when = v.getAttribute("data-loop-when"), host = when && v.closest(when);
      return r.bottom > 0 && r.top < w.innerHeight && r.width > 0 && (!host || host.classList.contains("is-on"));
    }
    function each(f) { [].forEach.call(d.querySelectorAll("video"), function (v) { if (own(v)) f(v); }); }
    d.addEventListener("play", function (e) { if (still && own(e.target)) e.target.pause(); }, true);
    b.addEventListener("click", function () {
      still = !still; keep(still ? "on" : "off"); label();
      each(function (v) {
        if (still) v.pause();
        else if ((v.currentSrc || v.getAttribute("src")) && inView(v)) { var p = v.play(); if (p && p.catch) p.catch(function () {}); }
      });
    });
    label();
    if (still) each(function (v) { v.pause(); });
    if (wind) wind.parentNode.insertBefore(b, wind.nextSibling); else row.insertBefore(b, row.firstChild);
  }
  if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", init); else init();
})();
