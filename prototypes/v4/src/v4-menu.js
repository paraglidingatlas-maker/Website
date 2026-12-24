/* v4-menu.js: the full-screen menu and the search (loaded on first use by
   v2-immersive.js, 8). */
/* V4 MENU (prototypes/v4 only)
   8. THE FULL-SCREEN MENU AND THE ONE SEARCH. The menu button (and on a
      phone the header's menu toggle) opens a full-screen menu: the four
      sections, each with its photograph, and one search across episodes, the
      knowledge base, trips and topics, from an index of the pages' own titles
      and descriptions (search-index.js, loaded when the search first opens).
      The photographs load only when the menu opens. Focus stays inside, Escape
      closes it and gives focus back. Reduced motion: it appears without the
      slide. */
(function () {
  "use strict";
  var d = document, w = window;
  // the usability pass (18): the matching line under each result, styled here, so no page carries it on arrival
  var hs = d.createElement("style");
  hs.textContent = ".v4-hit-s{display:block;color:var(--gray);font-size:var(--fs-small);line-height:1.45;margin-top:.15rem}";
  d.head.appendChild(hs);
  var m = /^(.*\/prototypes\/v\d+\/)/.exec(location.pathname);
  var BASE = m ? m[1] : "/";                        // the prototype's root
  var LIVE = m ? BASE.replace(/prototypes\/v\d+\/$/, "") : "/"; // the site's root (the assets)
  // after the switch-over the pages sit at the root and this folder's files under assets/v4/
  var IDX = m ? BASE + "search-index.js" : "/assets/v4/search-index.js";
  var KB = m ? BASE + "img/kb/" : "/assets/v4/img/kb/";   // the kit's drawings (@kb/ in a picture's path)
  var IMG = m ? BASE + "img/" : "/assets/v4/img/";        // v4's own pictures (@img/ in a picture's path)
  // each section: its name, its page, its card's picture (the photographs cut small for the card by
  // tools/v4_menu_thumbs.py, about 40 KB at most: audit 22 Dec 2026, 10.2), its pages and, for the trips still
  // being planned, the form that registers interest in them (they have no page yet)
  var SECTIONS = [
    ["Expeditions", "expeditions.html", "@img/menu/expeditions.webp", [["India", "destinations/india.html"], ["Kenya", "destinations/kenya.html"],
      ["Panchgani", "destinations/panchgani.html"], ["Norway", "destinations/norway.html"]], [["Kazakhstan", "enquire.html?trip=kazakhstan"], ["Peru", "enquire.html?trip=peru"]]],
    ["Podcast", "podcast.html", "@img/menu/podcast.webp", [["Library", "library.html"], ["Topics", "tags.html"]]],
    ["Knowledge Base", "knowledge-base.html", "@kb/kb-flight-mechanics-art.svg", [["Questions A to Z", "knowledge-base/encyclopedia/index.html"],
      ["Flight Mechanics", "knowledge-base/flight-mechanics.html"], ["Meteorology", "knowledge-base/meteorology.html"]]],
    ["About", "about.html", "assets/images/partners-aninder.webp", [["Mission Statement", "mission.html"], ["Partner With Me", "partners.html"], ["Media", "media.html"]]]
  ];
  function pic(s) { return s.indexOf("@kb/") === 0 ? KB + s.slice(4) : s.indexOf("@img/") === 0 ? IMG + s.slice(5) : LIVE + s; }
  // the cards' pictures, fetched before the menu is first opened (v2-immersive.js calls this as the pointer reaches
  // Search or the menu button), so the cards open on their pictures
  var warmed = false;
  function warm() {
    if (warmed) return;
    warmed = true;
    SECTIONS.forEach(function (s) { var i = new Image(); i.decoding = "async"; i.src = pic(s[2]); });
  }
  var menu = null, lastFocus = null, idx = null;

  function esc(s) { return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;"); }
  function build() {
    menu = d.createElement("div");
    menu.className = "v4-menu";
    menu.id = "v4Menu";
    menu.setAttribute("role", "dialog");
    menu.setAttribute("aria-modal", "true");
    menu.setAttribute("aria-label", "Menu and search");
    menu.hidden = true;
    var here = location.pathname.slice(BASE.length);
    function links(list) { return list.map(function (x) { return '<a href="' + BASE + x[1] + '">' + x[0] + '</a>'; }).join(""); }
    var go = SECTIONS.map(function (s, i) {
      var cur = d.querySelector('.v4-nav a.is-here');
      var on = cur && cur.textContent.trim() === s[0];
      return '<li class="v4-mg' + (on ? " is-here" : "") + '"><a class="v4-mg-a" href="' + BASE + s[1] + '"' + (on ? ' aria-current="page"' : "") + '>' +
        '<span class="v4-mg-img' + (s[2].indexOf("@kb/") === 0 ? " is-drawing" : "") + '" data-bg="' + pic(s[2]) + '" aria-hidden="true"></span>' +
        '<span class="v4-mg-n" aria-hidden="true">0' + (i + 1) + '</span><span class="v4-mg-t">' + s[0] + '</span></a>' +
        (s[3].length ? '<span class="v4-mg-sub">' + links(s[3]) +
          (s[4] ? '<span class="v4-mg-plan"><span class="v4-mg-plan-l">Register interest</span>' + links(s[4]) + '</span>' : "") + '</span>' : "") +
        '</li>';
    }).join("");
    // the header's own logo in the menu bar, at the same size and place,
    // so the name does not jump from the logo to plain text as the menu opens
    function homeMark() {
      var lg = d.querySelector(".page-wrap > nav .wordmark img");
      return lg ? '<img src="' + lg.getAttribute("src") + '" alt="Paragliding Atlas" width="480" height="100">' : "Paragliding Atlas";
    }
    menu.innerHTML =
      '<div class="v4-menu-in">' +
      '<div class="v4-menu-bar"><a class="v4-menu-home" href="' + BASE + 'index.html">' + homeMark() + '</a>' +
      '<button type="button" class="v4-menu-x" aria-label="Close menu"><span aria-hidden="true"></span></button></div>' +
      '<div class="v4-menu-search" role="search"><label class="v4-menu-lab" for="v4q">Search episodes, the knowledge base and trips</label>' +
      '<input id="v4q" type="search" autocomplete="off" placeholder="Search" role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="v4hits">' +
      '<ol class="v4-hits" id="v4hits" aria-label="Results"></ol><p class="v4-hits-n" role="status"></p></div>' +
      // Now: what is on at the moment, in one strip above the sections (audit 22 Dec 2026, 10.2; the calendar sat
      // above the sections and the record attempt under them). Each only while the header carries it, with the
      // header's own mark and words (so a translated page's too).
      (function (items) {
        items = items.filter(Boolean);
        return items.length ? '<div class="v4-menu-now"><p class="v4-menu-lab">Now</p>' + items.join("") + '</div>' : "";
      })([
        // the header's slot after Speed Record (tools/v4_nav_live.py): Live from SRS while a comp runs, else the SRS
        // 2027 calendar
        (function (a) {
          if (!a) return "";
          var mark = a.querySelector("svg, i"), words = a.querySelector(".v4-live-l"), sub = a.getAttribute("data-sub");
          return '<a class="' + (a.classList.contains("v4-cal") ? "v4-live v4-cal" : "v4-live") + ' v4-menu-live" href="' + a.getAttribute("href") + '">' +
            (mark ? mark.outerHTML : "") + '<span>' + (words ? words.innerHTML : "") + (sub ? ' <small>' + sub + '</small>' : "") + '</span></a>';
        })(d.querySelector(".v4-nav .v4-live")),
        // the record attempt, as in the header (tools/v4_nav_record.py), so it goes with the header's item at the
        // switch-over while the record page is prototype-only
        d.querySelector(".v4-nav .v4-wr") ? '<a class="v4-wr v4-menu-wr" href="' + BASE + 'record-attempt.html">' +
          d.querySelector(".v4-nav .v4-wr svg").outerHTML + 'Speed Record <small>Kerio Valley, Kenya &middot; 18 Jan to 12 Feb 2028</small></a>' : ""
      ]) +
      '<ul class="v4-menu-go">' + go + '</ul>' +
      '<div class="v4-menu-foot"><a class="btn-solid" href="' + BASE + 'enquire.html"><span>Enquire Now</span></a>' +
      '<a class="btn-lines" href="' + BASE + 'sitemap.html">Sitemap</a></div>' +
      // the page's languages, where the header has its language menu (audit 1.17: on a small phone that menu is not
      // in the header, so it is here), with the header's own words and links (a translated page's too)
      (function (dl) {
        if (!dl) return "";
        var sm = dl.querySelector("summary"), lab = sm ? (sm.getAttribute("aria-label") || "").split(":")[0].trim() : "";
        return '<nav class="v4-menu-lang" aria-label="' + esc(lab || "Language") + '"><span class="v4-menu-lab">' + esc(lab || "Language") + '</span>' +
          [].map.call(dl.querySelectorAll("li a"), function (a) { return a.outerHTML; }).join("") + '</nav>';
      })(d.querySelector(".page-wrap > nav .v4-lang")) +
      '</div>';
    d.body.appendChild(menu);
    menu.querySelector(".v4-menu-x").addEventListener("click", close);
    // a link to a place on this same page closes the menu too
    menu.addEventListener("click", function (e) {
      var l = e.target.closest && e.target.closest("a[href]");
      if (l && l.hash && l.pathname === location.pathname) close();
    });
    menu.addEventListener("keydown", function (e) {
      if (e.key === "Escape") { e.preventDefault(); close(); return; }
      if (e.key !== "Tab") return;
      var f = [].slice.call(menu.querySelectorAll("a[href], button, input")).filter(function (x) { return x.offsetParent !== null && x.tabIndex >= 0; });
      if (!f.length) return;
      if (e.shiftKey && d.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
      else if (!e.shiftKey && d.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
    });
    var q = menu.querySelector("#v4q"), hits = menu.querySelector("#v4hits");
    q.addEventListener("input", function () { pending = false; search(q.value); });
    q.addEventListener("focus", loadIndex, { once: true });
    // 1.19 (audit sw-2): Enter opens the highlighted result, the first until an arrow moves the highlight; the
    // arrows move it (wrapping round), the field keeps the focus and names the result (aria-activedescendant).
    // Enter before the search has loaded opens the first result as soon as it has. Not while an input method
    // is still composing a word (the Chinese pages).
    q.addEventListener("keydown", function (e) {
      if (e.isComposing || e.keyCode === 229 || e.altKey) return;
      var o = opts();
      if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        if (!o.length) return;
        e.preventDefault();
        var i = o.indexOf(hits.querySelector(".is-active"));
        pick(o, e.key === "ArrowDown" ? (i + 1) % o.length : (i <= 0 ? o.length : i) - 1, true);
      } else if (e.key === "Enter") {
        e.preventDefault();
        if (o.length) openHit(hits.querySelector(".is-active") || o[0], e);
        else if (q.value.trim() && !idx) pending = true;   // the search is still loading
      }
    });
    // the pointer moves the same highlight, so Enter and the eye agree
    hits.addEventListener("mousemove", function (e) {
      var a = e.target.closest && e.target.closest('[role="option"]');
      if (a && !a.classList.contains("is-active")) pick(opts(), opts().indexOf(a), false);
    });
  }
  var pending = false;                          // Enter pressed before the search could load
  function opts() { return menu ? [].slice.call(menu.querySelectorAll('#v4hits [role="option"]')) : []; }
  function pick(o, i, scroll) {
    var q = menu.querySelector("#v4q");
    o.forEach(function (a, k) { a.classList.toggle("is-active", k === i); a.setAttribute("aria-selected", k === i ? "true" : "false"); });
    if (o[i]) {
      q.setAttribute("aria-activedescendant", o[i].id);
      if (scroll) o[i].scrollIntoView({ block: "nearest" });
    } else q.removeAttribute("aria-activedescendant");
  }
  function openHit(a, e) {
    if (e && (e.metaKey || e.ctrlKey || e.shiftKey)) { w.open(a.href, "_blank", "noopener"); return; }
    a.click();   // as a click: a place on this page closes the menu, a page change runs as it does for a click
  }
  // the menu's own list: a listbox of options (the links), the first highlighted, the count said once
  function wire(ol) {
    var q = menu.querySelector("#v4q"), n = menu.querySelector(".v4-hits-n");
    var o = [].slice.call(ol.querySelectorAll("li > a[href]")).filter(function (a) { return !a.closest(".v4-hit-none"); });
    if (o.length) {
      ol.setAttribute("role", "listbox");
      ol.querySelectorAll("li").forEach(function (li) { li.setAttribute("role", "none"); });
      o.forEach(function (a, k) { a.id = "v4hit-" + k; a.setAttribute("role", "option"); a.tabIndex = -1; });
    } else ol.removeAttribute("role");
    q.setAttribute("aria-expanded", o.length ? "true" : "false");
    pick(o, o.length ? 0 : -1, false);
    var all = +ol.getAttribute("data-total") || o.length;
    n.textContent = !last[0] ? "" : o.length ? all + (all === 1 ? " result" : " results") :
      ol.querySelector(".v4-hit-none") ? (idx ? "Nothing found" : "The search could not load") : "";
    if (pending && o.length) { pending = false; openHit(o[0]); }
    else if (pending && idx) pending = false;
  }
  var loadingIdx = false, last = null;          // last: the search waiting for the index ([words, list])
  function loadIndex() {
    if (idx || w.V4_SEARCH) { idx = w.V4_SEARCH; return; }
    if (loadingIdx) return;
    loadingIdx = true;
    var s = d.createElement("script");
    s.src = IDX;
    s.onload = function () { idx = w.V4_SEARCH || []; if (last) render(last[0], last[1]); };
    s.onerror = function () {
      loadingIdx = false;
      if (last) last[1].innerHTML = '<li class="v4-hit-none">The search could not load. The <a href="' + IDX.replace(/[^\/]*$/, "") + 'sitemap.html">sitemap</a> lists every page.</li>';
      pending = false;
      if (last && menu && last[1].id === "v4hits") wire(last[1]);
    };
    d.head.appendChild(s);
  }
  function search(v) { render(v, menu.querySelector("#v4hits")); }
  // the usability pass (15): the same search can fill any list (the knowledge base's own search field)
  // ---- the one search (audit 22 Dec 2026, 10.3) ----
  // A word is found where a word of the page starts with it ("therm" finds "thermals", "ice" no longer finds
  // "price"), in a simple form of itself ("flying" finds "fly", "collapsed" "collapse", "stories" "story"); a word
  // of five letters or more that is found nowhere is looked for once more with one letter wrong, missing, extra or
  // two swapped ("thermla", "meteorolgy"). The words found are marked in the results; each kind of page has a
  // limit, so one kind never fills the list; the count says how many were found, the library takes the rest of the
  // episodes, and when nothing is found the topics with the most conversations are offered.
  function fold(x) { x = String(x).toLowerCase(); return x.normalize ? x.normalize("NFD").replace(/[\u0300-\u036f]/g, "") : x; }
  function flat(x) { return " " + fold(x).replace(/[^a-z0-9]+/g, " ").trim() + " "; }
  function prep(e) {
    if (e._t === undefined) { e._t = flat(e.t); e._d = flat(e.d); e._h = flat(e.h || ""); }
    return e;
  }
  function stem(x) {
    if (x.length > 5 && /ies$/.test(x) && x !== "series") return x.slice(0, -3) + "y";
    if (x.length > 5 && /ing$/.test(x)) { x = x.slice(0, -3); return /([b-df-hj-np-tv-z])\1$/.test(x) ? x.slice(0, -1) : x; }
    if (x.length > 5 && /ed$/.test(x)) { x = x.slice(0, -2); return /([b-df-hj-np-tv-z])\1$/.test(x) ? x.slice(0, -1) : x; }
    if (x.length > 3 && /[^su]s$/.test(x)) return x.slice(0, -1);
    return x;
  }
  // one letter wrong, missing, extra, or two side by side swapped
  function near1(a, b) {
    if (a === b) return true;
    var la = a.length, lb = b.length, i = 0;
    if (Math.abs(la - lb) > 1) return false;
    while (i < la && i < lb && a.charAt(i) === b.charAt(i)) i++;
    if (la === lb) return a.slice(i + 1) === b.slice(i + 1) || (a.charAt(i) === b.charAt(i + 1) && a.charAt(i + 1) === b.charAt(i) && a.slice(i + 2) === b.slice(i + 2));
    return la > lb ? a.slice(i + 1) === b.slice(i) : a.slice(i) === b.slice(i + 1);
  }
  // a term in a folded text: a short word whole, a longer one at a word's start, a phrase at a word's start
  function has(text, f) { return text.indexOf(" " + f + (f.length <= 2 ? " " : "")) !== -1; }
  var CAP = { "Trip": 4, "Knowledge base": 3, "Topic": 3, "Page": 3, "Episode": 5 }, MAX = 10;
  function foot(ol, html) {
    var f = ol.nextElementSibling;
    if (!f || !f.classList.contains("v4-hits-foot")) {
      f = d.createElement("div"); f.className = "v4-hits-foot";
      ol.parentNode.insertBefore(f, ol.nextSibling);
    }
    f.innerHTML = html; f.hidden = !html;
  }
  function render(v, ol) {
    v = v.trim();
    last = [v, ol];
    if (!v) { ol.innerHTML = ""; foot(ol, ""); if (menu && ol.id === "v4hits") wire(ol); return; }
    if (!idx) { loadIndex(); return; }
    // the little words of a question ("how much does") do not count; a word about booking also finds its usual
    // neighbours ("cost" finds "price"); a question that names a trip or asks about booking puts the trip pages
    // first; one or two words must all be found, a longer question most of them ("india trip cost")
    var STOP = " a an and are can do does for how i in is it me much my of on or the to what when where which who why will with you your ";
    var NEAR = { cost: ["price", "fee"], costs: ["price", "fee"], price: ["cost", "fee"], prices: ["cost", "fee"], fee: ["price", "cost"],
                 date: ["departure", "when"], dates: ["departure", "when"], departure: ["date"], book: ["booking", "hold a place"], booking: ["book", "hold a place"] };
    var TRIPWORDS = /\b(kenya|india|panchgani|norway|bir|billing|trip|trips|tour|tours|expedition|expeditions|cost|costs|price|prices|fee|date|dates|departure|departures|book|booking|deposit|cancellation|refund|visa|insurance|hold)\b/;
    var q = fold(v).replace(/[^a-z0-9]+/g, " ").trim();
    var all = q ? q.split(" ") : [];
    var words = all.filter(function (x) { return STOP.indexOf(" " + x + " ") === -1; });
    if (!words.length) words = all;
    var need = words.length <= 2 ? words.length : Math.ceil(words.length * 0.6);
    var tripQ = TRIPWORDS.test(q);
    var forms = words.map(function (x) {
      var f = [x], st = stem(x);
      if (st !== x && st.length >= 3) f.push(st);
      return f.concat(NEAR[x] || []);
    });
    idx.forEach(prep);
    // a word found nowhere, five letters or more: the words one letter away from it (or from its start)
    var typo = words.map(function (x, k) {
      if (x.length < 5 || idx.some(function (e) { return forms[k].some(function (f) { return has(e._t, f) || has(e._d, f) || has(e._h, f); }); })) return null;
      var seen = {};
      idx.forEach(function (e) {
        (e._t + e._d + e._h).split(" ").forEach(function (w) {
          if (w.length >= 4 && !seen[w] && (near1(x, w) || (w.length > x.length && (near1(x, w.slice(0, x.length)) || near1(x, w.slice(0, x.length + 1)))))) seen[w] = 1;
        });
      });
      var list = Object.keys(seen);
      return list.length ? list : null;
    });
    function weigh(e, k) {
      var w = 0;
      forms[k].forEach(function (f) { w = Math.max(w, has(e._t, f) ? 3 : has(e._d, f) ? 2 : has(e._h, f) ? 1 : 0); });
      if (!w && typo[k]) typo[k].forEach(function (f) { w = Math.max(w, has(e._t, f) ? 1.5 : has(e._d, f) ? 1 : has(e._h, f) ? .5 : 0); });
      return w;
    }
    var hits = [];
    idx.forEach(function (e) {
      var found = 0, score = 0;
      words.forEach(function (x, k) { var w = weigh(e, k); if (w) { found++; score += w + (e._t.indexOf(" " + x + " ") !== -1 ? .5 : 0); } });
      if (found >= need) hits.push([score + found * 2 + (tripQ && e.k === "Trip" ? 100 : 0), e]);
    });
    hits.sort(function (a, b) { return b[0] - a[0]; });
    // each kind up to its limit, the best first
    var count = {}, list = [];
    hits.forEach(function (h) {
      var k = h[1].k, c = count[k] || 0;
      if (list.length < MAX && c < (CAP[k] || 3)) { count[k] = c + 1; list.push(h[1]); }
    });
    // what is marked: a word a term starts (a short term: the whole word), or a word the typo search found
    var marks = [], fixed = {};
    forms.forEach(function (f) { f.forEach(function (t) { if (t.indexOf(" ") < 0) marks.push(t); }); });
    typo.forEach(function (t) { if (t) t.forEach(function (w) { fixed[w] = 1; }); });
    function mark(text) {
      return String(text).replace(/[A-Za-z0-9\u00C0-\u024F]+|[^A-Za-z0-9\u00C0-\u024F]+/g, function (tok) {
        var f = fold(tok), n = 0;
        if (fixed[f]) n = tok.length;
        else marks.forEach(function (t) { if (t.length <= 2 ? f === t : f.indexOf(t) === 0) n = Math.max(n, t.length); });
        n = Math.min(n, tok.length);
        return n ? '<mark class="v4-hit-m">' + esc(tok.slice(0, n)) + "</mark>" + esc(tok.slice(n)) : esc(tok);
      });
    }
    // the line that matched: the heading or question with most of the words, else the description
    function line(e) {
      function hits(x) { var lx = flat(x), c = 0; forms.forEach(function (f, k) { if (f.some(function (y) { return has(lx, y); }) || (typo[k] && typo[k].some(function (y) { return has(lx, y); }))) c++; }); return c; }
      var best = "", n = 0;
      (e.h || "").split(" \u00b7 ").forEach(function (x) { var c = hits(x); if (c > n) { n = c; best = x; } });
      var out = hits(e.d) >= n && e.d ? e.d : best || e.d;
      return out.length > 140 ? out.slice(0, 137).replace(/\s+\S*$/, "") + "\u2026" : out;
    }
    if (list.length) {
      ol.innerHTML = list.map(function (e) {
        var l = line(e);
        return '<li><a href="' + BASE + e.u + '"><span class="v4-hit-k">' + esc(e.k) + '</span><span class="v4-hit-t">' + mark(e.t) +
          (l ? '<span class="v4-hit-s">' + mark(l) + "</span>" : "") + "</span></a></li>";
      }).join("");
      // the count, and the library for the rest of the episodes (it reads #q= in its address); not for a word found
      // only with a letter wrong, which the library's own search would not find
      var eps = hits.filter(function (h) { return h[1].k === "Episode"; }).length, epsShown = count.Episode || 0;
      var lib = eps && (eps > epsShown || hits.length > list.length) && !typo.some(Boolean);
      foot(ol, '<span class="v4-hits-c">' + (hits.length > list.length ? list.length + " of " + hits.length + " results" : hits.length === 1 ? "1 result" : hits.length + " results") + "</span>" +
        (lib ? '<a class="v4-hits-all" href="' + BASE + "library.html#q=" + encodeURIComponent(v) + '">Show all in the library <span aria-hidden="true">&rarr;</span></a>' : ""));
    } else {
      // nothing found: the topics with the most conversations, and the library
      var top = idx.filter(function (e) { return e.k === "Topic"; }).map(function (e) { return [parseInt(e.d, 10) || 0, e]; })
        .sort(function (a, b) { return b[0] - a[0]; }).slice(0, 6);
      ol.innerHTML = '<li class="v4-hit-none"><p>Nothing found for \u201c' + esc(v) + '\u201d. Try one of the topics with the most conversations, or the <a href="' +
        BASE + 'library.html">library</a>.</p><span class="v4-hit-chips">' +
        top.map(function (x) { return '<a href="' + BASE + x[1].u + '">' + esc(x[1].t) + "</a>"; }).join("") +
        '<a href="' + BASE + 'tags.html">Every topic</a></span></li>';
      foot(ol, "");
    }
    ol.setAttribute("data-total", hits.length);
    if (menu && ol.id === "v4hits") wire(ol);
  }
  function open(focusSearch) {
    if (!menu) build();
    menu.querySelectorAll("[data-bg]").forEach(function (x) { x.style.backgroundImage = "url('" + x.getAttribute("data-bg") + "')"; x.removeAttribute("data-bg"); });
    lastFocus = d.activeElement;
    // the stand-in field that kept a phone's keyboard up while the menu came (v2-immersive.js): back to Search on close
    if (lastFocus && lastFocus.hasAttribute && lastFocus.hasAttribute("data-v4-stand")) lastFocus = d.querySelector(".page-wrap > nav .v4-open");
    menu.hidden = false;
    d.documentElement.classList.add("v4-menu-open");
    requestAnimationFrame(function () { menu.classList.add("is-open"); });
    (focusSearch ? menu.querySelector("#v4q") : menu.querySelector(".v4-menu-x")).focus();
    syncButtons(true);
  }
  function close() {
    if (!menu || menu.hidden) return;
    menu.classList.remove("is-open");
    d.documentElement.classList.remove("v4-menu-open");
    menu.hidden = true;
    syncButtons(false);
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }
  function syncButtons(o) {
    // the usability pass (12): the buttons name the menu only now that it exists
    d.querySelectorAll(".v4-open, .nav-toggle").forEach(function (b) { b.setAttribute("aria-expanded", o ? "true" : "false"); b.setAttribute("aria-controls", "v4Menu"); });
  }
  window.V4_MENU = { open: open, close: close, warm: warm, find: function (v, ol) { loadIndex(); render(v, ol); } };
  return;
  function mount() {
    var nav = d.querySelector(".page-wrap > nav");
    if (!nav) return;
    var cta = nav.querySelector(".nav-cta");
    var b = d.createElement("button");
    b.type = "button";
    b.className = "v4-open";
    b.setAttribute("aria-controls", "v4Menu");
    b.setAttribute("aria-expanded", "false");
    b.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.2-4.2"/></svg><span>Search</span>';
    b.addEventListener("click", function () { open(true); });
    if (cta) nav.insertBefore(b, cta); else nav.appendChild(b);
    // the phone's menu toggle opens the full-screen menu instead of the small panel
    d.addEventListener("click", function (e) {
      var t = e.target.closest && e.target.closest(".nav-toggle");
      if (!t) return;
      e.preventDefault(); e.stopImmediatePropagation();
      open(false);
    }, true);
  }
})();

