/* The visitor's own language (chat 37, owner 24 Dec 2026). On an English page that has a translation, a visitor
   whose browser asks for German, French, Spanish or Chinese is offered that page in their language: a small card
   under the language menu, never an automatic switch on a first visit (Google's advice; nobody is trapped).
   The choice is kept in this browser (localStorage "pa-lang", no cookie, nothing sent anywhere): a visitor who
   chose a language is taken to it on their next English page that has one; choosing English (in the card or the
   menu) stops both the card and the switch. */
(function () {
  var D = document, KEY = "pa-lang", LANGS = ["de", "fr", "es", "zh"];
  var T = {   // [the link, "stay in English" for the close button]
    de: ["Diese Seite auf Deutsch lesen", "Weiter auf Englisch"],
    fr: ["Lire cette page en français", "Rester en anglais"],
    es: ["Leer esta página en español", "Seguir en inglés"],
    zh: ["阅读本页中文版", "继续浏览英文版"]
  };
  function get() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function set(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }
  function code(h) { h = (h || "").toLowerCase(); return h.indexOf("zh") === 0 ? "zh" : h.slice(0, 2); }

  // a choice made in the language menu (or the translated page's "read the English page" link) is remembered
  D.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest(".v4-lang a[hreflang], .v4-i18n-note a[hreflang]");
    if (a) set(code(a.getAttribute("hreflang")));
  }, true);

  if (code(D.documentElement.lang) !== "en") return;
  var alt = {};
  [].forEach.call(D.querySelectorAll('.v4-lang a[hreflang]'), function (a) { alt[code(a.getAttribute("hreflang"))] = a.href; });

  var saved = get();
  if (saved) {
    // returning visitor who chose a language: go there, keeping the place on the page (#photo-name, ?query)
    if (saved !== "en" && alt[saved] && !/[?&]lang=en\b/.test(location.search)) location.replace(alt[saved] + location.search + location.hash);
    return;
  }
  var want = null, prefs = navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language];
  for (var i = 0; i < prefs.length; i++) {
    var c = code(prefs[i]);
    if (c === "en") return;                 // English comes first for this visitor: no card
    if (LANGS.indexOf(c) > -1) { want = c; break; }
  }
  if (!want || !alt[want]) return;

  var t = T[want], hl = want === "zh" ? "zh-Hans" : want;
  var card = D.createElement("aside");
  card.className = "v4-lhint";
  card.setAttribute("lang", hl);
  card.innerHTML =
    '<a class="v4-lhint-go"><svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true" fill="none" stroke="currentColor" ' +
    'stroke-width="1.5"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.7 3.8 5.7 3.8 9s-1.3 6.3-3.8 9c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3z"/></svg>' +
    '<span></span><i aria-hidden="true">&rarr;</i></a><button type="button" class="v4-lhint-x"><svg viewBox="0 0 24 24" width="12" height="12" ' +
    'aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M6 6l12 12M18 6L6 18"/></svg></button>';
  var go = card.querySelector(".v4-lhint-go");
  go.querySelector("span").textContent = t[0];
  go.href = alt[want] + location.search + location.hash;
  go.hreflang = hl;
  go.addEventListener("click", function () { set(want); });
  var x = card.querySelector(".v4-lhint-x");
  x.setAttribute("aria-label", t[1]);
  x.title = t[1];
  function stay() { set("en"); card.classList.remove("is-in"); setTimeout(function () { card.remove(); }, 500); }
  x.addEventListener("click", stay);
  D.addEventListener("keydown", function (e) { if (e.key === "Escape" && card.isConnected) stay(); });

  // the card hangs under the language menu's globe, its pointer on the globe, and scrolls away with the nav
  function place() {
    var g = D.querySelector(".v4-lang summary");
    if (!g || !card.isConnected) return;
    var r = g.getBoundingClientRect(), vw = D.documentElement.clientWidth, w = card.offsetWidth;
    var cx = r.left + r.width / 2, left = Math.max(12, Math.min(vw - w - 12, cx - w / 2));
    card.style.left = left + "px";
    var nav = g.closest("nav"), below = nav ? Math.max(r.bottom, nav.getBoundingClientRect().bottom) : r.bottom;
    card.style.top = (below + window.scrollY + 10) + "px";
  }
  window.addEventListener("resize", place);
  function show() {
    D.body.appendChild(card);
    place();
    requestAnimationFrame(function () { requestAnimationFrame(function () { card.classList.add("is-in"); }); });
  }
  // let the page's own opening play first
  if (D.readyState === "complete") setTimeout(show, 1200);
  else window.addEventListener("load", function () { setTimeout(show, 1200); });
})();
