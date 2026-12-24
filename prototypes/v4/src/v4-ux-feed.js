/* THE FEED NEVER SHOWS AN ERROR (podcast, audit 22 Dec 2026, 7.5). The page arrives with the newest seven
   episodes of the saved archive (tools/v4_ux.py podcast_feed), drawn as the live feed draws its rows, so "Live
   From The Feed" is full before the feed answers and stays full if it never does. rss-feed.js (never edited)
   adds its rows to the same list: the moment they arrive the saved rows go and the feed's own "pulled live"
   line shows. If it fails it empties the list and says so: the saved rows come back and the line stays hidden,
   so no error is ever printed. The saved rows play here as the feed's rows do (one player at a time: the
   newest episode at the top pauses them, as it pauses the feed's). Inlined at the end of the podcast page only
   (tools/v4_ux.py). */
(function () {
  var d = document;
  var grid = d.getElementById("liveFeedGrid"), st = d.getElementById("liveFeedStatus");
  if (!grid) return;
  var saved = [].slice.call(grid.querySelectorAll(".ep-row.is-saved"));
  if (!saved.length) return;
  /* one title per episode (audit 2.6, repair): the saved rows carry the site's clean title of each episode; the
     feed's own rows take it as they come (matched by their audio), and a row the page has no title for loses the
     feed's " | " and spaced " : " (rss-feed.js is never edited) */
  var clean = {};
  saved.forEach(function (r) { var t = r.querySelector(".ep-row-title"); if (t) clean[r.getAttribute("data-audio")] = t.textContent; });
  function tidy(t) {
    t = t.replace(/\s+/g, " ").trim().replace(/\s+:\s*/g, ": ");
    var i = t.indexOf(" | ");
    if (i > 0) { var h = t.slice(0, i), tl = t.slice(i + 3); t = h + (/:/.test(h + tl) ? " \u00b7 " : ": ") + tl; }
    return t;
  }
  function titles() {
    [].forEach.call(grid.querySelectorAll(".ep-row:not(.is-saved):not([data-tidy])"), function (r) {
      var t = r.querySelector(".ep-row-title");
      if (t) t.textContent = clean[r.getAttribute("data-audio")] || tidy(t.textContent);
      r.setAttribute("data-tidy", "");
    });
  }
  var audio = null, active = null;
  var PLAY = '<path d="M8 5v14l11-7Z"/>', PAUSE = '<path d="M7 5h4v14H7zM13 5h4v14h-4z"/>';
  function clock(s) {
    if (!isFinite(s) || s < 0) return "0:00";
    var m = Math.floor(s / 60), x = Math.floor(s % 60);
    return m + ":" + (x < 10 ? "0" : "") + x;
  }
  function icon(row, on) {
    [].forEach.call(row.querySelectorAll(".ep-play-btn svg, .ep-play-btn-lg svg"), function (s) { s.innerHTML = on ? PAUSE : PLAY; });
  }
  function mark(row, on) { row.classList.toggle("playing", on); icon(row, on); }
  function ensure() {
    if (audio) return audio;
    audio = new Audio();
    audio.preload = "none";
    audio.addEventListener("timeupdate", function () {
      if (!active) return;
      var f = active.querySelector(".ep-progress-fill");
      if (f) f.style.width = (audio.duration ? audio.currentTime / audio.duration * 100 : 0) + "%";
      var a = active.querySelector(".ep-time.start"), b = active.querySelector(".ep-time.end");
      if (a) a.textContent = clock(audio.currentTime);
      if (b && audio.duration) b.textContent = clock(audio.duration);
    });
    audio.addEventListener("pause", function () { if (active) mark(active, false); });
    audio.addEventListener("play", function () { if (active) mark(active, true); });
    audio.addEventListener("ended", function () { if (active) mark(active, false); });
    return audio;
  }
  function toggle(row) {
    var a = ensure();
    if (active === row) { if (a.paused) a.play(); else a.pause(); return; }
    if (active) mark(active, false);
    active = row;
    a.src = row.getAttribute("data-audio");
    var p = a.play();
    if (p && p.catch) p.catch(function () { mark(row, false); });
  }
  saved.forEach(function (row) {
    [].forEach.call(row.querySelectorAll(".ep-play-btn, .ep-play-btn-lg"), function (b) {
      b.addEventListener("click", function () { toggle(row); });
    });
    [].forEach.call(row.querySelectorAll(".ep-skip-btn"), function (b) {
      b.addEventListener("click", function () {
        if (active !== row || !audio) return;
        audio.currentTime = Math.max(0, Math.min(audio.duration || Infinity, audio.currentTime + parseInt(b.getAttribute("data-skip"), 10)));
      });
    });
    var track = row.querySelector(".ep-progress-track");
    if (track) track.addEventListener("click", function (e) {
      if (active !== row || !audio || !audio.duration) return;
      var r = track.getBoundingClientRect();
      audio.currentTime = (e.clientX - r.left) / r.width * audio.duration;
    });
  });
  function check() {
    if (grid.querySelector(".ep-row:not(.is-saved)")) {
      titles();
      // the live rows are here: they replace the saved ones (and a saved one playing stops)
      if (saved[0].parentNode) {
        if (audio && !audio.paused) audio.pause();
        saved.forEach(function (r) { if (r.parentNode) r.parentNode.removeChild(r); });
      }
      if (st && st.hidden && /Pulled live/.test(st.textContent)) st.hidden = false;
      return;
    }
    // the feed failed (or gave up): no error line, the saved rows stay
    if (st && !/Pulled live/.test(st.textContent)) st.hidden = true;
    if (!saved[0].parentNode) saved.forEach(function (r) { grid.appendChild(r); });
  }
  if (window.MutationObserver) {
    new MutationObserver(check).observe(grid, { childList: true });
    if (st) new MutationObserver(check).observe(st, { childList: true, characterData: true, subtree: true });
  }
})();
/* The YouTube rail above it, the same way: if youtube-feed.js cannot reach YouTube it says so under the heading
   and leaves an empty rail; the line and the empty rail go instead (the episodes are all in the library, which
   the heading's own link opens). */
(function () {
  var d = document, st = d.getElementById("ytStatus"), rail = d.querySelector(".yt-rail");
  if (!st || !window.MutationObserver) return;
  function check() {
    if (!/Could not reach|did not load/.test(st.textContent)) return;
    st.hidden = true;
    if (rail && !rail.querySelector(".yt-card, a")) rail.hidden = true;
  }
  new MutationObserver(check).observe(st, { childList: true, characterData: true, subtree: true });
  check();
})();
