# Paragliding Atlas: the committee's fix plan (22 Dec 2026)

## 1. Summary

**Where the site stands.** The ideas are already distinctive: the 3D trip flights, the record-attempt film, the constellation sitemap and a searchable podcast library. The finish is uneven, though. The committee confirmed about 310 findings across 8 page groups, 4 of them critical, and merged them below into 110 fixes in 10 rounds. Five things hold the site back from world-class:

1. **No single page edge.** Sections and pages each use their own left margin (16, 19, 24, 41, 64, 70, 72 or 134 px). Above 1440 px the home departures and the booking band touch the screen edge. This is the "text on the edge" you keep finding.
2. **Effects that stop in hard lines or sit behind text.** Glows, tints and textures end on straight box edges. Moving guest names, speed lines, shooting stars and dust specks run behind text people are reading.
3. **The same part built several ways.** Outline buttons have 3 px side padding and some orange buttons show a grey bevel. The booking card exists in more than one version, there are two footers and four heading styles, and Kenya, Panchgani and Norway use a different design from India.
4. **Facts that disagree or promise too much.** The site says 92, 86 or 78 episodes. Norway is missing from Expeditions and the enquiry form. Some episodes say "Full transcript" and have none. Sticky bars say "From Coming soon", and About says "I found Paragliding Atlas".
5. **First impressions that wait or jump.** The loading screen waits for the slowest file. The header jumps when Search appears. The record page opens on black and shifts while it loads. The Media page scrolls by itself on phones, and the home page weighs 2.5 MB.

---

## Before Round 1: what is already waiting on branch claude/chat36

- **Two commits are not pushed yet:** 977e0980 (handover notes) and 9a83151c ("Booking band breathes", which uses `--call-bleed`, plus the air preview running down the whole page). Both answer your last screenshot.
- **Do not push the `--call-bleed` part as it is.** Above 1440 px the band has no side margin (fix 1.1), so a negative bleed would push the box off-screen. Fix 1.2 replaces it with padding on the band itself. The box and its top line still reach past the text, which is what you asked for.
- **The air layer is still a preview.** It is your "throughout the page, with some fade or immersion": specks drifting through the whole page and fading out. It goes live only on your separate yes. The designers' order is Meteorology first, then Flight Mechanics, then the 404 page.

## How to read this plan

- **Lanes.** "Quick" means `tools/quick_lane.sh`: style or one-line text, fast checks. "Full" means `./check.sh` plus the browser smoke test, for layout, scripts, generators or new markup. If a round contains any Full item, the whole round gets the full checks once, then one push.
- **Owner tags.** [Owner yes] means you choose a wording or a direction. [Owner supplies] means you provide facts or photos. Nothing is invented: a missing fact stays `[to supply]`.
- **Where edits go.** Edit the generators, not the built HTML: `tools/v4_build.py` rewrites the pages. `prototypes/v4/src/v2.css` is the source and `prototypes/v4/v2.css` is built from it. `rss-feed.js` is never edited.
- **Push rules.** No pushes between 02:30 and 08:00 UTC. Merge origin/main just before each push, give a link after it, and tell you how long it took.
- **Ids.** Ids are the auditors' ids. `-m1`, `-m2` … are the skeptics' additions, numbered in the order each group listed them.

---

## 2. Fix rounds

### Round 1: your screenshot, the critical bugs, and the rules that fix many pages at once (19 items)

**1.1 Home on wide screens: the departures and booking band touch the screen edge.** `home-m1` (critical). Home, all 5 languages. **Full.**
- **What visitors see:** on 1536 to 2560 px screens (most desktops), "Dates & prices", the next-departure card, the chart and the booking band start at x=0 and end at the right edge. Every other section sits 72 px in.
- **Fix:** the ONE WIDTH block in `src/v2.css` (`@media (min-width:1441px)`, about line 2974) sets `.kit-band` side padding to 0 because bands usually wrap their content in `.kit-in`. `#destinations` doesn't.
  - Preferred: wrap its children in `<div class="kit-in">` in `tools/v4_home_departures.py`, which writes all languages.
  - Fallback, one line in the same @media: `html body .kit-band.sl{padding-left:var(--gutter);padding-right:var(--gutter)}`.
  - Check at 1440, 1536, 1920 and 2560. **This must ship before 1.2.**

**1.2 Home booking band: text on the box edge, glow ending in a straight line.** `home-1`, `home-5`, `home-29`. Home and languages. **Full.**
- **What visitors see:**
  - The kicker and title start exactly on the box's left edge, and WhatsApp ends on its right edge.
  - The corner glow ends in a hard vertical line.
  - On phone, the slanted Book a Call pokes 5 px out of the box, and its label is left-aligned while WhatsApp is centred.
  - About 110 px of flat dark sits between the band and the Himalaya photo.
- **Fix,** in the inline style of `tools/v4_home_departures.py`, replacing `src/v2.css` 1265-1267 (`--call-bleed`):
  - `section.sl .v4-call{padding:clamp(24px,3vw,40px) clamp(20px,3vw,44px);border-radius:4px}`
  - `.sl .v4-call::before{inset:0;border-radius:4px;-webkit-mask-image:linear-gradient(90deg,#000 80%,transparent);mask-image:linear-gradient(90deg,#000 80%,transparent)}`
  - At ≤759 px: `.sl .v4-call{padding:24px 20px}` and `.sl .v4-call-actions :is(.btn-solid,.btn-lines){justify-content:center;text-align:center;min-height:52px}`.
  - Keep the live travelling orange top line (`::after`) running the full width of the padded box.
  - Then `#destinations:has(+ .v4br){padding-bottom:var(--sp-3)}`, so the photo's fade starts right under the band.

**1.3 Home booking band: it arrives late and the buttons come last.** `home-3`. Home and languages. **Quick.**
- **What visitors see:** at normal scrolling speed they pass a mostly empty band. "Book a Call" appears last, and in the DE/FR and tablet captures not at all.
- **Fix,** in `tools/v4_home_departures.py`:
  - IntersectionObserver rootMargin `'0px 0px -18% 0px'` becomes `'0px 0px -5% 0px'` (index.html:503).
  - `.is-in` delays: kicker 0s, title .08s, actions .16s, fold .24s. Text durations .5s.
  - The glow (2.4 s) and the line (1.4 s) stay slow, since they are decoration. Reduced motion is already handled.

**1.4 The booking card on trip pages, About and Media.** `trips-15`, `about-13`, `media-13`, `sw-m1`. India, Kenya, Panchgani, Norway, About, Media and the 4 event pages. **Full.**
- **What visitors see:**
  - "WE'LL BREAK DOWN ⌄" floats in the middle of the card, under neither column.
  - There are 100-150 px of empty card below the text, and a lone orange L-bracket in the bottom-right corner.
  - On phone, the buttons come before the sentence that explains the call, and "BOOKING OPEN" floats at the top right.
  - WhatsApp is 52 px tall next to a 44 px "Send a Media Enquiry".
- **Fix:**
  - `src/v2.css` ~2654: `html .cta-band .cta-card{grid-template-areas:"eyebrow eyebrow" "title buttons" "fold fold";grid-template-rows:auto auto auto}`. This removes the 1fr row that leaves the empty strip.
  - At ≤820 px (~2665): areas `"eyebrow" "title" "body" "buttons" "fold"`.
  - `.cta-hud-tag`: on the eyebrow row, left-aligned, `margin-bottom:var(--sp-2)`.
  - Delete `styles.css:592-593 .cta-card::after`. You already removed this corner on India (`v4-calm.css:410`).
  - `.cta-buttons>*{min-height:48px;display:inline-flex;align-items:center}`.
  - [Owner yes] Rename the fold to "What we'll cover on the call".

**1.5 Buttons everywhere: lines touching the label, grey bevels, slants poking out.** `home-2`, `site-1`, `media-9`, `podcast-8` (buttons), `podcast-9` (padding), `site-2`, `record-srs-32`, `sw-15`, `trips-29`, `media-21` (slant), `episodes-6` (slant), `home-5` (buttons). Every page. **Quick,** checked at 390, 820 and 1440.
- **What visitors see:**
  - Outline buttons' top and bottom lines end exactly where the label ends (3 px side padding).
  - Orange `<button>`s show the browser's grey 3D bevel.
  - Slanted buttons poke about 4 px past the text edge.
  - In trip heroes, the "Book a Call" text sits 4 px higher than "Hold a place".
- **Fix:**
  - Padding: `styles.css:324 .btn-lines{padding:.7rem 1.1rem}`; `src/v2.css:1286 html .listen-btn{padding:.7rem 1.1rem}`.
    - Delete the overrides at `:1292` (.2rem) and `:1362-1363` (.1rem). On phone use `html .listen-btn{padding:.8rem 1rem}`.
    - `tools/v4_home_opening.py`: `#held .btn-lines{padding:.95rem 1.1rem}`. Give `.gffv-end-a .btn-lines` (v4-gallery.css) and `.e-nl .btn-lines` (v4-media.css:553) the same padding.
    - The lines stay on the column edge; only the text moves in.
  - Bevel: `button.btn-solid{border:0;font:inherit;-webkit-appearance:none;appearance:none}` in styles.css.
  - Slant: `.btn-solid{transform-origin:0 100%}` in styles.css, and the same on `#held .btn-solid::before`. The bottom-left corner stays on the gutter and the slant leans out only at the top right. Right-aligned solid buttons (card footers, `justify-self:end`) get `transform-origin:100% 0`.
  - Pairs: a solid and a lines button side by side get the same font-size and line-height, `display:inline-flex;align-items:center`, and the same min-height.
  - Check the home band, an episode hero's three-button row at 1024, the trip heroes and the media package cards.

**1.6 Words left alone on the last line, everywhere.** `knowledge-14`, `sw-29`, `record-srs-14` (wrap), `media-m2`, `legal-m1`, `podcast-m5` (eyebrow), `legal-m3`. Every page. **Quick.**
- **What visitors see:** "…stable / wing", "Unsubscribe any / time.", "…come out of / it.", "Legal / Basis", "HOST OF THE / PODCAST".
- **Fix:** next to `src/v2.css:2686-2687`, add `p,li,figcaption,dd,.src{text-wrap:pretty}` and `h1,h2,h3,.pol-body h2,.kit-kicker{text-wrap:balance}`. On About, put "Host of the podcast" in a nowrap span.

**1.7 Home page left edge.** `home-4`, `home-15` (edge), `home-21` (edge), `home-6` (phone gutter), `sw-8` (home), `sw-m3`. Home and languages. **Full.**
- **What visitors see:**
  - On phone and tablet the hero text is 16 px from the screen edge, while the logo and the other sections sit at 24 or 41 px.
  - PANCHGANI ends 13 px from the edge. On tablet the timeline runs to 4 px from the right.
  - The pause control's tap area runs off the screen.
  - On phone the podcast section and "More conversations" sit at 16 px.
- **Fix,** in the `#held` style in `tools/v4_home_opening.py`:
  - Replace `--gutter:clamp(16px,5vw,72px)` with the site's `var(--edge-x)`.
  - In the ≤860 px block, replace the hard-coded 16px: `#held .w{left:calc(var(--edge-x) - .05em)}`, and `var(--edge-x)` in the `#held .dock` margin.
  - Keep the route rail inside `var(--edge-x)` on both sides. End-align the last label (text-anchor end) instead of raising it.
  - `button.play{right:0}` (it is -17px today).
  - On phone: `.v2-listen>.kit-in{padding-inline:var(--edge-x)}`, and `padding-inline` / `scroll-padding-inline:var(--edge-x)` on `.v2-rail`.
  - Not the "one container for every section" refactor; that is too broad.

**1.8 One left edge on every other page, part 1: library, Expeditions, knowledge base, SRS calendar, Tapalpa.** `library-2`, `trips-20`, `knowledge-8`, `knowledge-m2`, `record-srs-23`, `media-19` (alignment), `sw-8`. **Full.**
- **What visitors see:**
  - The library hero and Expeditions sit 16 px from the phone edge; other pages use 24 px.
  - The knowledge-base hero is at 64 px while its headings are at 70.
  - The KB hub's phone gutters are 19 px on the left and 35 px on the right.
  - The calendar's month sheets are 43 px from the laptop edge and 5 px from the phone edge.
  - Tapalpa Talks and the podium start at 160 px while the page is at 70.
- **Fix:**
  - Library (library-e1.html / library-live.html and their generator): delete `.v4l1-hero{--lgut:16px}`, set `.v4l{--lgut:var(--edge-x)}` and `.v4l-guests{padding-inline:var(--lgut);scroll-padding-inline:var(--lgut)}`.
  - `tools/v4_expeditions.py`: every `.ex-*` chapter, hero caption and the timeline get `padding-inline:var(--edge-x)` at ≤999 px.
  - KB topic pages: `.k-hero-copy` and `.bf-q` use `var(--edge-x)`. KB hub at ≤600 px: `.clb-stations{padding-inline:var(--edge-x)}`, with `.clb-topic{width:100%}`.
  - `v4-calendar.css:66`: sheet width `min(1640px, calc(100vw - 2*var(--gutter)), calc((100svh - 7rem)*1.415 + 20rem))`. At `:141` (phone), use either a true full bleed (radius 0) or an inset to `var(--gutter)`.
  - `v4-gallery.css:643` `.gt-in` and the `.gr` inner wrapper: `max-width:var(--measure)` on the page gutter.

**1.9 One left edge, part 2: record hero, sitemap, Partners, plus a gate so it can't come back.** `record-srs-5`, `record-srs-30`, `sitemap-1`, `sitemap-2`, `sw-8` (gate). **Full.**
- **What visitors see:**
  - The record hero's on-screen readouts sit 37 px (laptop) and 16 px (phone) from the edge, while the page column is at 134 / 24 px.
  - The sitemap's altitude scale is 22 px from the laptop edge, and its sky controls 13 px from the phone edge. "CORE SERIES" and "Kazakhstan" are cut off by the phone screen.
  - Partners uses six different left edges.
- **Fix:**
  - `record-hero.css:4`: `--srh-gut:max(var(--gutter,24px),calc((100vw - var(--wr-max,1172px))/2))`, used by `.srh-read`, `.srh-leg`, `.srh-warp`, `.srh-credit` and `.srh-end`.
  - sitemap.html:
    - `.sky-alt-sc{left:var(--edge-x)}`, and shift the star field right by the scale's width.
    - `.sky-actions`, `.sky-mk` and the zoom group at `var(--edge-x)`.
    - The horizon list becomes a flex row: gap 1.25rem, overflow-x:auto, padding-inline and scroll-padding-inline `var(--edge-x)`.
  - Partners (`tools/v4_partners.py`): one `--pw-x:max(var(--gutter),calc((100vw - 1172px)/2))`, used by `.pw-air-copy` (`justify-self:start`), the reel track's start padding, the journey rail and the contact card's outer edge.
  - `tools/v4_gates.py`: fail when any h1/h2 left edge differs from the logo's by more than 2 px at 390, 820 or 1440, with an allow-list for deliberate centred or article columns.

**1.10 Every glow, tint and texture fades out before its edge.** `home-25`, `podcast-6`, `knowledge-1`, `media-10`, `record-srs-3`, `about-6` (ridge), `record-m1`, `library-8` (band edge). **Quick.**
- **What visitors see:** effects that stop in ruler-straight lines, your "cut down below":
  - the glow on the Join / newsletter panel;
  - an orange band above the footer ridge on 13 KB topic pages;
  - the Tapalpa podium backdrop;
  - the record hero's last frame;
  - the About ridge strip;
  - the top and bottom of the Partners Oslo photo;
  - the library films band.
- **Fix:**
  - `.v2-nl` is one component (home "Join The Atlas List" and podcast "Never Miss An Episode"). At `src/v2.css:272-274`, move its glow to `.v2-nl::before{content:"";position:absolute;inset:-4rem -4rem -2rem -2rem;z-index:-1;pointer-events:none;background:radial-gradient(closest-side at 80% 20%,rgba(255,117,23,.10),transparent)}`, with `.v2-nl{isolation:isolate;overflow:visible}`.
  - KB topic pages: delete `.k-next::before` (a 220 px solid var(--bg) gradient) from the immersive `<style>` block of all 13 topic pages.
  - `v4-gallery.css:529-535`: `.gr-bg{mask-image:linear-gradient(180deg,transparent 0,#000 14%,#000 82%,transparent)}` (and the -webkit- version), `.gr{background:var(--bg)}`, and the glow's centre moved up to about 70%.
  - `record-hero.css`: `.srh-stage::after{content:"";position:absolute;inset:auto 0 0;height:28vh;pointer-events:none;background:linear-gradient(to bottom,transparent,<top colour of .wr-mark>)}`. Fade the `.wr-sky` stars in over the first 20vh of `.wr-mark`.
  - about.html: `.ab2-track{mask-image:linear-gradient(90deg,transparent,#000 6%,#000 94%,transparent)}`.
  - Partners `.pw-air-photo`: add `linear-gradient(180deg,transparent,#000 12%,#000 88%,transparent)` to the existing left fade, with `mask-composite:intersect` (`-webkit-mask-composite:source-in`).
  - Library `.v4l-films`: fade its background out over the last 8rem.

**1.11 No motion behind reading text (standing rule).** `podcast-1`, `record-srs-8`, `sitemap-5`, `knowledge-2`, `episodes-4`. **Full.**
- **What visitors see:**
  - Guest names light up inside the podcast intro paragraph.
  - Speed lines cross the record page's "Gregory Knudson…" rows and the orange "36".
  - A shooting star crosses the sitemap's intro text.
  - Dust specks sit under FAQ answers and episode transcripts.
- **Fix:**
  - Podcast: keep the wall and its motion, which you approved on 20 Oct; only move it.
    - At ≥1000 px, mask `.v4-voices` with `linear-gradient(90deg,transparent 0 50%,#000 68%),linear-gradient(180deg,transparent 0,#000 12%)`.
    - Light only names to the right of the copy column (the `--n` index, podcast.html ~1110).
    - Below 1000 px, move the wall under the stats as its own band, or set opacity .3 and mask it to the right 35%.
    - Mask the drifting cloud (`v2.css` 549-554) to the top 60% of the hero.
  - Record `.wr-air`: mask it to the band between the two numbers and keep its strokes inside the column. Add `@media (prefers-reduced-motion:reduce){.wr-air{display:none}}`.
  - `v4-sitemap-sky.js` 278-282: start shooting stars only below the bottom of `.sky-hud`.
  - `src/v2.css`: remove `#questions .faq` from the dust selector, in the base rule and the 700 px rule.
  - Episodes: show `.cd-center::after` dust only at `@media (min-width:1100px)` and keep the warm glow. This is a recommendation; the reading light was a deliberate addition.

**1.12 Panels stay blurred while you read them.** `site-3`. Podcast, episodes, topics and every page using these panels. **Quick.**
- **What visitors see:** panels stay 6 px blurred until they are 70% on screen. On phone the question form stayed blurred after scrolling stopped.
- **Fix:** `src/v2.css:565-567` becomes `@keyframes v2-surface{from{opacity:0;transform:translateY(16px)}}` with no blur and no scale, and `animation-range:entry 0% entry 30%`. Exclude `.ep2 .cd-summary` and phone `.tg-ep`, which are taller than the screen. The motion stays; only the blur goes.

**1.13 Media page: it scrolls by itself on phones and tablets.** `media-2` (critical). **Full.**
- **What visitors see:** after a small swipe past the hero, the page jumps to the four cards, or back to the top. This is the same "glitchy scroll" you had removed.
- **Fix:** `v4-media.js:344` set `G.snap=false`, or delete `settle()` (452-466) and its listeners (467-477). The camera move still follows the finger 1:1. No CSS scroll-snap replacement without your yes.

**1.14 Media page: "Photos and films →" is printed over the view counts.** `media-1` (critical). **Quick.**
- **Fix:** `v4-media.css:395` `.e-row{grid-template-columns:8.6rem minmax(0,1.25fr) minmax(0,1fr) minmax(5rem,10rem) max-content max-content;column-gap:1.5rem}`. Apply the same idea to the 1100 px rule at `:599`, and check the Bassano row, which has only 7 px of room today.

**1.15 A Share button on every photo and film (standing rule).** `home-12`, `trips-4`, `media-7`, `media-8` (Share), `record-srs-18`, `sw-17`, `trips-5` (play and share). **Full.**
- **What visitors see:** no Share at all on the home page, record attempt, Partners, About or Expeditions. None on India's "Bir Billing In Pictures" or its terrain photo cards, on Norway's films, on Tapalpa's two talks, or in the Media stills viewer.
- **Fix:** load v4-share.css and v4-share.js where they are missing, and add `<button type="button" data-share data-share-url="…"></button>` to:
  - Home: the Himalaya photo break `.v4br` (`https://paraglidingatlas.com/#himalaya`), in the corner opposite the caption. Not on the hero's art-directed backgrounds.
  - India: every figcaption in `.v4i-fl-row-g` and `.v4i-fl-card` (`#photo-<slug>`), as Kenya's gallery already has.
  - Norway: every `.nw-film`. Add the `.md-play` rounded-rectangle play badge (never round). Share the film's YouTube link if the episode has one, else the episode page.
  - Tapalpa `.gt-c` talk cards: "Watch on YouTube ↗" plus Share for NBqwZBe0yBU and yhHoRUJtyOY, as the Coupe films have.
  - Media stills viewer (`.v4i-fl-lb`, `v4-media.js` 160-205): Share and the credit line now. The full switch to the event viewer is 5.5.
  - Record attempt: the Kerio plate (id `kerio-valley`), the Audience portrait and the Partner photo.
  - Partners: the hero, OverOslo and Trust photos.
  - About: the glacier still and the founder portrait.
  - Expeditions: the "last light" photo.
  - Give every figure an id, so page#photo-name opens it.
  - `tools/v4_gates.py`: every content `<figure>` or image of 280 px or wider inside main (hero backgrounds exempt) must have a `[data-share]`.

**1.16 One footer on every page.** `record-srs-17`, `trips-21` (old footer), `record-m4`. Record attempt, expeditions (and drafts -a/-b/-c), record-a/b/c, sitemap. **Full.**
- **What visitors see:** 9 pages still carry the old footer you replaced on 28-29 Oct (About Me, Terms & Conditions, Wind sound, Instagram, a 4-line address). On the record page, stars are drawn over the footer links, and at tablet "Instagram" sits alone on a line.
- **Fix:** add the `<!--v4f-->` marks to those 9 pages so `tools/v4_footer.py` writes the shared footer. On the record page add `footer{position:relative;z-index:2;background:var(--bg)}`.

**1.17 A header that never jumps.** `home-7`, `home-9`, `home-m4`, `sw-7`, `sw-9`, `trips-22`. Every page. **Full.**
- **What visitors see:**
  - About 0.5 s after load, Search is inserted and every link jumps 134 px to the left.
  - The links start at 253, 300 or 332 px depending on the page, so the menu ghosts when you change page.
  - In DE/FR between 941 and 1699 px, and in English between 941 and 1099 px, Speed Record shows only three orange lines, like a stray hamburger.
  - On the home page on phone, the hamburger is 10 px from the edge and its close X jumps 18 px.
  - Enquire has a header of its own.
- **Fix:**
  - Put Search in the static nav (the `tools/v4_build.py` nav template), not injected from `src/v2-immersive.js` (~620).
  - Make the nav a grid (logo | 1fr links | actions), so changes to the buttons can't move the links.
  - Give the language switcher the same slot on every page, or put it on none [Owner yes].
  - On Enquire, keep the CTA slot (fill it with "Book a Call") instead of removing it.
  - At ≤420 px, move the language choice into the phone menu.
  - Speed Record: replace the icon-only rules (`src/v2.css:2936`; `v4-i18n.css:46-51`) with short labels ("Record" / "Rekord") and tighter gaps, so Enquire still fits; that was the reason for the icon form [Owner yes on the labels].

**1.18 The loading screen gets out of the way.** `sw-1`, `library-1`, `record-srs-29`. Every page except home. **Full.**
- **What visitors see:** on a first visit, a full-screen loader for 1.7 to 6.5 s even after the page has painted. It waits for the 2.7 MB India video, three.js and YouTube. On phone its percentage is cut off ("10") and the title wraps unevenly.
- **Fix,** in `tools/v4_loader.py` (you approved the loader, so it stays):
  - Finish on DOMContentLoaded plus decode() of the first eager image or poster, not on window load.
  - Skip it entirely if that is ready by 500 ms. Cap it at 1.5 s (8 s today).
  - Make progress time-based (it reaches 100 within 300 ms of ready), not `P+=(a-P)*.12` per frame.
  - Label `left:min(x%,calc(100% - 3.5rem))`; letter-spacing .3em on phone.
  - [Owner yes, option] Keep the loader only on India and Kenya.

**1.19 Search: pressing Enter does nothing.** `sw-2`. Every page. **Full.**
- **Fix:** in the keydown handler of `src/v4-menu.js` (88-94), Enter opens the first or highlighted `#v4hits` link, and the up and down arrows move a highlight (aria-activedescendant). Give `#v4q` role="combobox" and aria-expanded.

---

### Round 2: facts, words and broken promises (14 items)

**2.1 One number for "how many episodes".** `sw-16`, `library-5`, `knowledge-21`, `knowledge-m1`. **Full.**
- **What visitors see:** 92, 86 or 78 episodes depending on the page. "Twenty topics" where there are 13. Topic counts that disagree (Safety 29 vs 30, Competition 30 vs 28). Pop-ups saying "5 of 7" on a page that says 8 conversations.
- **Fix:** one helper in `tools/v4_build.py` reads episode-meta.json (conversations, numbered episodes, films and reels, guests, topics) and fills a token in:
  - `tools/generate_404.py`, enquire.html (and de/es/fr/zh), the sitemap JSON, media.html;
  - the home and podcast meta / og descriptions;
  - the KB hub hero (knowledge-base.html:687), counted from `.clb-topic` and distinct episodes, and the KB atlas;
  - the library ridge text and library chips;
  - `tools/v4_topics.py` and `generate_tag_pages.py`.
  - KB pop-ups compute "N of M" from the tiles on the page.
  - [Owner yes] Decide whether "conversations" includes films and reels, and label both counts where both appear ("92 conversations, 86 numbered episodes").

**2.2 Norway is missing where trips are listed.** `trips-2`, `trips-3`. Expeditions, Enquire. **Full.**
- **Fix:**
  - `tools/v4_expeditions.py`: add Norway (Oslo to Lofoten, 7 to 17 June 2027, 11 days, price [to supply], a map stop and a June timeline bar; check the June cell can hold two bars, since Kazakhstan is also June). The lead line counts from the data.
  - Enquire generator: build the destination list from the trip data, so ?trip=norway preselects Norway. Norway's hold data and Hold link use `when=7+to+17+June+2027`.

**2.3 "From Coming soon" in the sticky price bar.** `trips-7`, `about-12` (FROM). **Full.**
- **Fix:** in the generator that writes `.dst-jump` and `#dstMobar`, drop "From" when the price is [to supply] and show "Price to follow" (or the dates). On About's trip cards, drop the FROM column when there is no price, and sort cards by date within each status (they are already sorted by status).

**2.4 Episodes that promise a transcript they don't have.** `episodes-1`. Six episodes. **Full.**
- **Fix:** `generate_chapter_deck.py` ~1027 becomes `if transcript_expected(meta) and paras:`. With no transcript, skip the Chapters rail and put one quiet line under the heading: "Transcript coming soon. Listen in the player above."

**2.5 About page words.** `about-1`, `about-3`, `about-4`, `about-8`, `about-2`. **Quick.**
- "I found" becomes "I founded" (about.html:432).
- "Himalayas" throughout (lines 415 and 451).
- "specialise" (:531).
- "Nordic‑Registered Operator" with a non-breaking hyphen in a nowrap span, in the hero eyebrow (:396) and the Security card.
- [Owner yes] Who is speaking: the subtitle "guided by seasoned experts" (:398 and meta lines 42/46/57) and the "Why Choose Us" eyebrow. The suggestion is "Why Fly With Me".

**2.6 Clean titles everywhere: one display-title helper.** `library-4`, `knowledge-17`, `knowledge-18`, `knowledge-m4`, `episodes-9` (cards), `home-23` (raw title), `podcast-m9`. **Full.**
- **What visitors see:** "Navigating Australia : Godfrey Wenness", "… : Vistasp Kharas" right next to the guest name, "| Explained by / Shams", titles cut mid-phrase, and a guest name on some tiles but not others.
- **Fix:** one helper used by `tools/v4_library_e.py`, `generate_chapter_deck.py` (subtitle, `<title>`, More From cards), `generate_tag_pages.py`, the KB builder (`.clb-face-t`, `.ep-tile`) and `episode-search.js`. It:
  - removes a trailing " : Guest" when the guest is shown separately;
  - removes " | …" YouTube suffixes;
  - turns " :" into ":";
  - applies one capitalisation rule.
  - KB tiles show `data-title` clamped to 2 lines and always print `data-guest` on its own line.
  - Fix the short titles that end mid-phrase in the strip data.

**2.7 One name per guest.** `podcast-m1`, `library-3` (Finsterwalder). **Full.**
- **Fix:** one alias map shared by the podcast wall, the library's "Who Is Talking" and its count: Beni Kälin (not also Beni Kalin), Charly Finsterwalder (not "Finsterwalder" and "Charly"). [Owner yes] Helmut / Heli Schrempf; Ouka left out, or listed as "Shams & Ouka".

**2.8 Wrong date on the Day 1 thumbnail.** `media-11`. Media, Pegalajar. [Owner task]
- The YouTube thumbnail for FOuAWMeoxs4 says 12.05.2027-23.05.2027, but it was May 2026. Only you can fix it on YouTube. A corrected local poster as a stopgap only on your yes.

**2.9 "Coming soon" in the middle of sentences.** `trips-8` (facts), `media-14`, `record-srs-12`, `trips-26` (testimonial row). **Full.**
- **Rule:** a missing fact is never shown mid-sentence. Hide the half-filled item, or show a small muted chip on its own line.
- **Norway:** the seven "The flying here: Coming soon" lines become one note under the grid.
- **Norway and Panchgani key facts:** show only the known facts, plus one line "More details to follow".
- **Media:** "Social clips: 9:16, per task day". Drop item 03 of "What we need" and Pegalajar's "Official event" until supplied.
- **Record Window card:** a chip "FAI observer · to be confirmed". Give "The Claim" one sentence [Owner supplies], and give the titles min-height:2lh so the four cards line up.
- **India and Kenya:** hide "From past pilots" until a real quote exists.
- [Owner supplies] the missing facts.

**2.10 Notes and filler visitors shouldn't see.** `tags-safety-1`, `record-srs-22`, `media-m5`, `knowledge-22`, `knowledge-29`, `knowledge-m6`. **Quick.**
- Delete the sort note in tags-sort.js (91-98).
- Delete the calendar's `.cal-status` box (srs-2027-calendar.html:165, v4-calendar.css:30).
- Season footnote on event pages: drop it with the bars (5.8), or reword it in plain language with space above it.
- KB hub "How to use": rewrite it to say what the page actually does [Owner yes].
- Delete Meteorology's second hero paragraph.
- On Flight Mechanics, "band 04" becomes words.

**2.11 Links that lead somewhere other than they say.** `home-17`, `media-18`, `tags-safety-2` (list), `trips-36`. **Full.**
- Home globe list: Kazakhstan and Peru "See the trip →" become "Register interest →".
- Tapalpa: skip cancelled tasks in the previous/next links; after the last flown task, "Next: The Podium ↓" (#results).
- Topic pages: leave the three featured episodes out of the list below them.
- `/book`: a 301 to `/enquire` in cloudflare-worker.js until the booking page goes live.

**2.12 Spelling and typesetting.** `legal-10`, `trips-17` (spelling), `media-m1`, `home-11` (non-breaking spaces), `record-srs-14` (6 to 7, unit), `about-4` (gate). **Quick.**
- `generate_policies.py`: curly quotes, "120-day", "two-factor".
- India terrain data: "Dharamsala" becomes "Dharamshala" (3 places).
- "Saint‑Hilaire‑du‑Touvet" with non-breaking hyphens.
- A non-breaking space between number and unit everywhere (3,6&nbsp;km, 6&nbsp;Plätze).
- Record: "6&nbsp;to&nbsp;7", and "m/s" on the thermal axis.
- `tools/v4_gates.py`: a check for UK spelling.

**2.13 The Sanskrit verse.** `mission-1`, `legal-m4`. Mission. **Quick.**
- mission.html:254-255:
  - Line 1: `नभःस्पृशं दीप्तमनेकवर्णं व्यात्ताननं दीप्तविशालनेत्रम् ।`
  - Line 2: `दृष्ट्वा हि त्वां प्रव्यथितान्तरात्मा धृतिं न विन्दामि शमं च विष्णो ॥`
- A no-break space before each danda, so it never wraps onto a line alone.
- Caption "Bhagavad Gita 11.24", and `.pol-verse p{text-wrap:balance}`.
- Optional: a Noto Serif Devanagari subset for the verse only (Full lane).

**2.14 Copy that needs your yes (one checklist).** `home-18`, `home-19`, `podcast-9`, `episodes-7`, `legal-6`, `legal-11`, `legal-12`, `legal-13`, `about-5`, `trips-35`, `404-3`, `trips-33`, `record-srs-32` (casing). [Owner yes]
- Sentence-case kickers on the home page.
- "Touch The Sky With Glory" only in the hero and the footer, plus one line each for Kazakhstan, Peru and Panchgani [Owner supplies].
- Podcast hero "Click A Pin…" becomes "Explore the map".
- Miguel's episode: "Tapalpa, Mexico, during SRS Advance Edition 2026".
- One casing for "Book a free 30-minute… call" everywhere.
- The legal "On this page" labels match their headings' casing.
- Terms section 5 no longer names "a Kenya departure".
- Mission: "Last updated" becomes "Aninder Singh, founder".
- "Aviate, Navigate, Communicate" order, plus a one-line explanation. The current order was set deliberately, so you decide.
- One display currency for all trips (Kenya shows US$, the others €).
- The 404 page's Trips line, Kenya's photo-band title, and one casing for "Send enquiry".

---

### Round 3: home page finish and first-impression speed (11 items)

**3.1 Every Departure on phone.** `home-8`. **Full.** In `tools/v4_home_departures.py`, below 600 px: hide the month grid (`.nx-top`, `.nx-tr`). Each row shows name and dates on one line and price and status chip on the next (about 64 px). Shorten the next-departure card to about 380 px. A thin season bar is optional.

**3.2 Hero order on phone and tablet.** `home-14`, `home-15` (hint). **Quick.** `#held .op-kicker{order:0}` puts the site's description above the H1. "Listen to the podcast" beside the trip button is optional. Add 8 px above the swipe hint.

**3.3 Hero season timeline.** `home-15` (rest). **Full.** One baseline for all names. Quarter months in 3 letters on narrow screens. 6 px more space under the ticks. The orange ring never covers the active letter.

**3.4 A pause control you can see.** `home-21`. **Full.** A 28-32 px outlined control (progress ring optional). Auto-advance pauses on hover or focus inside the trip card.

**3.5 Dates never split across lines.** `sw-m2`. **Quick.** A nowrap span on each date range in the hero ("3 to 12 Nov 2027"), plus text-wrap:balance.

**3.6 German and French home pages.** `home-10`, `home-11`, `home-26`. **Full.**
- [Owner yes] The giant word: the English brand word at every width, or translated at every width (today it disagrees by width).
- Months through the locale dictionary.
- German band title max-width 40ch, `hyphens:manual` on h1/h2 (v4-i18n.css:38-39).
- Prices formatted per language at build: 1.300 € and 1 300 €.

**3.7 Auto-moving rails (home and podcast).** `home-6`, `podcast-2`, `home-m3`. **Full.**
- In `src/v2-immersive.js` 214-245, the drift starts after about 2 s fully in view.
- It pauses on hover, focus or touch, and resumes 2.5 s after the pointer leaves.
- A small visible pause/play button sits beside the arrows (WCAG 2.2.2).
- Scroll snap, with card 1 starting on the heading's edge.
- Series labels wrap to two lines instead of being cut, which fixes the FR/DE truncation.
- The motion stays (you asked on 20 Oct that motion only ever be added to).

**3.8 Podcast section on the home page.** `home-13`, `home-16`, `home-22`, `home-23` (results). **Full.**
- The lead episode's round play disc becomes the `.md-play` rounded rectangle in the photo corner, off the face.
- Globe column: sticky (top:15vh) or `align-items:end`, stacked on tablet.
- Bigger tap areas: chapter ticks `::before{inset:-12px -6px}`, 40 px globe buttons, padding on "See the trip".
- Search results as rows: thumbnail, clean title, guest, length, and "See all results in the Library →".

**3.9 Price column in Every Departure.** `home-27`. **Full.** A fixed right-hand price and status column with tabular numbers; only the bar moves along the timeline.

**3.10 Home page weight.** `sw-22`, `home-m2`, `sw-m5`. **Full.**
- Preload the scene that opens (India ground and wing, with imagesrcset), not the Kenya ground.
- srcset 800/1280/1920 for every ground photo. Scenes not showing load on idle.
- The Himalaya photo at 640 px and lazy-loaded.
- hqdefault or the site's own 640 px images instead of maxresdefault on episode cards.
- An inline blurred placeholder of the India ground, so the first frame is already the mountain.
- Target: under 900 KB, LCP under 2.5 s.

**3.11 Trip page weight.** `sw-23`. **Full.** India's laptop hero video at 720p (about 1 MB) with `preload="none"` and a poster. three.js and fly.js loaded with a dynamic import when the route section is one screen away (India and Kenya).

---

### Round 4: trip pages, Expeditions and Enquire (12 items)

**4.1 One trip design.** `trips-1`, `trips-m6`. **Full.** Run `tools/v4_trip_calm.py` on kenya.html, panchgani.html and norway.html, then check each page; the calm layer makes the story copy sticky, so check phones. Don't cherry-pick rules into v2.css. FAQ numbers get a fixed slot (`.kfaq-n` tabular-nums, `min-width:2.2ch`).

**4.2 Norway page.** `trips-5`, `trips-6`, `trips-8` (photos and grid).
- **Quick, now:** `.nw-film img{height:auto;aspect-ratio:16/9}`.
- **Then Full:**
  - Clean 16:9 film stills without burned-in text, alt text from the titles, 2 columns on phone.
  - The hero re-exported at 2400 px landscape and 1080x1620 portrait, with srcset [Owner supplies the original if there is none].
  - Places grid as 4+3, or Lofoten across the full width.
  - One photo per stop [Owner supplies; a Wikimedia photo only with a visible credit].

**4.3 Kenya 3D section.** `trips-10`, `trips-9`. **Full.**
- `#flight:not(.is-ready)` hides `.v4i-fl-ov`, `.v4i-fl-mks` and the step rail until the terrain is ready.
- The fallback is a rendered terrain still (as India's f023), not the Kerio photo. Start the textures loading earlier, lighter ones first on phones.
- Hide animal figures that touch a label, and give the 01-06 rail a dark backing.
- [Owner yes] Replace the emoji animals with flat silhouettes, or drop them.

**4.4 Pictures that arrive late.** `trips-13`, `trips-m4`, `trips-12`. **Full.**
- India story frame 01 gets a real src, eager loading, fetchpriority=high and a preload.
- Kenya and Panchgani pinned galleries decode the next 2 frames ahead and keep the previous frame visible until the next one is ready.
- The ridge counter pads to the total's digits ("12 / 60", not "012 / 60"), in the sans with tabular numbers.

**4.5 Expeditions map.** `trips-m1` (major), `trips-18`, `trips-m5`, `trips-19`. **Full,** in `tools/v4_expeditions.py`.
- At ≥1000 px, mask the map and route under the text column while a chapter is active (`.ex-map{mask-image:linear-gradient(90deg,transparent 0 38%,#000 52%)}`), or put a scrim card above it.
- Keep labels above the bottom timeline.
- On phone, flip a label to the left of its dot near the right edge.
- Shorten the empty transits between Kazakhstan and Peru to about half a screen.
- [Owner supplies] licensed photos, or a "Planned" register-interest card, for those two trips.

**4.6 The enquiry form actually sends.** `trips-23`.
- **Quick, now:** a 22 px consent checkbox, wrapped with its sentence in one `<label>`.
- [Owner task] Set up Cloudflare email routing for enquiry-worker.js.
- **Then Full:** the form posts to the worker, shows an on-page confirmation with next steps, and keeps mailto as the no-JavaScript fallback. Rewrite the "no database" text.

**4.7 Phone galleries and strips.** `trips-24`, `trips-25`, `trips-28`. **Full.**
- India "In Pictures" at ≤700 px: a swipe rail (each photo 78% wide), title only, the long caption in the lightbox, Share kept.
- Kenya and Panchgani frames: a 4:5 cover crop on phone, and the counter clear of the sub-nav. [Owner supplies] a place name for every frame.
- The trust strip in one column below 480 px.

**4.8 Story text over bright photos.** `trips-16`. **Quick.** A soft local scrim, or a text-shadow (0 1px 12px rgba(20,21,25,.8)), on labels and eyebrows. Stat values in the body sans with tabular numbers instead of the typewriter mono (v4-calm.css).

**4.9 Kenya image quality.** `trips-m3`. **Full.** Re-export the Kenya story and gallery images from the originals at 2400 and 1600 px, webp q≈80, with srcset. Check the skies at 100% for banding [Owner supplies the originals if they are not in the repo].

**4.10 Small trip fixes.** `trips-27`, `trips-30`, `trips-31`, `trips-32`, `trips-33` (credit), `trips-37`, `trips-m2`, `trips-17` (restyle, optional). Mostly **Quick.**
- Panchgani's phone photo credit moves to the bottom right, 11 px, with a shadow.
- India date cards top-aligned, "leave 3 Apr" kept together, a simple month list on phone.
- The etiquette button gets `margin-bottom:var(--sp-5)`, ending the double line.
- A tighter gap between the Overview heading and frame 01.
- Kenya's terrain credit goes into a collapsed "About this map".
- Terrain rings get an invisible hit area (`::before{inset:-8px}`), and at most 6 show on phone.
- At ≤820 px, lift the step card above the booking bar (`bottom:calc(var(--sp-4) + 4.5rem + env(safe-area-inset-bottom,0px))`).

**4.11 The footage pause button gets a label.** `trips-21` (the "||" button). **Quick.** `src/v4-ux-footage.js` shows "Pause footage" / "Play footage". You kept this button on purpose (moving pictures need a way to stop), so it gets a label, not removed.

**4.12 Guides with faces.** `trips-26` (portraits). [Owner supplies] a 3:4 portrait and a two-line bio for each guide, shown without a toggle.

---

### Round 5: Media hub and event pages (10 items)

**5.1 Event hero eyebrow readable.** `media-3`. **Quick.**
- A left-to-right scrim behind the hero text column: `linear-gradient(90deg,rgba(14,15,18,.78) 0,rgba(14,15,18,.45) 45%,transparent 70%)`.
- `.gf-kicker` and "← Media" get text-shadow 0 1px 12px rgba(0,0,0,.6), at 12-13 px.
- Laptop and tablet only; on phone the text is already on dark.

**5.2 Sticky stand/task line solid.** `media-4`. **Quick.** `v4-gallery.css:42-44` `.gf-line{background:url(img/dither.webp) 0 0/128px repeat,#141519;box-shadow:0 8px 16px -8px rgba(0,0,0,.5)}`. Check by eye afterwards; the cause may be a stacking quirk.

**5.3 Stand names on phone.** `media-5`. **Quick.** At ≤480 px, `.gf-tp b{white-space:normal;text-wrap:balance;font-size:11px;line-height:1.15}` on Coupe and Tapalpa. No sideways scrolling.

**5.4 Lost spacing in gallery sections.** `media-6`. **Quick.** `.gf .gt-h{margin:.35rem 0 clamp(1.5rem,3vw,2.25rem)}` and `.gf .gt-k{margin-top:1rem}`. Check `.gr`, `.ev-foot` and other `.gf` headings for the same reset (v4-gallery.css:7).

**5.5 One photo viewer.** `media-8` (viewer), `media-m4`. **Full.** The Media page's stills open in the event viewer (`.gfv`, v4-gallery.js) with Share, Download, the credit and controls outside the photo. Drop the instruction strip.

**5.6 Galleries that start with the best frames.** `media-12`. **Full.**
- Safe now: the last row fills the width when it has two or more photos.
- [Owner yes] "Selects first, Show all 185" per task, with the whole archive kept and nothing deleted.
- Piedrahita Task 3 opens on in-air frames, or its caption changes.

**5.7 "Watch The Coverage" list.** `media-15`. **Quick.** Chips fit (gap .4rem, padding .55rem .8rem) or wrap. The playlist fades out at the bottom, and its height shows whole rows so the cut reads as "scroll for more".

**5.8 Season timeline.** `media-16`, plus its footnote from 2.10. **Quick.**
- On Media, the pills sit centred on the axis, at least 4 px apart.
- On event pages, the date bars move to their own month axis at the top of the table, or go (and their footnote with them).
- The "You are here" tint stays inside the content edge.

**5.9 Viewer title and player details.** `media-17`, `media-22`. **Quick.**
- The viewer title becomes "Task 6 · Fri 13 Nov", with the file name small and grey beside Copy name.
- The dots between player details are drawn by CSS, so no line starts with a stray "·".
- Share goes in its own row with Watch on YouTube.

**5.10 Media small fixes and photo-hero headers.** `media-21` (footers), `media-23`, `media-24`, `media-m3`, `media-19` (colour, optional). **Quick.**
- Package card footers share one height and centre their contents.
- The year stays attached to the event title on phone.
- A dark gradient behind the header over photo heroes.
- The Coupe hero cropped so the burned-in ATLAS watermark is out of frame.
- [Owner yes] One call-to-action pattern for the Media family.
- Podium colours toned to the site's charcoal and orange (optional).

---

### Round 6: Speed Record, SRS 2027 Calendar, Partners (10 items)

**6.1 Record: the opening opens by itself.** `record-srs-1`. **Full.** In `record-hero.js` frame(): `eOt = 0.42*io(clamp((now - tLoad)/1600))`, and use `max(eO,eOt)` for bar height and brightness. The letterbox then opens on the photo within about 1.5 s; scroll still drives the rest, and reduced motion is unchanged.

**6.2 Record: the page jumps while loading (CLS 0.29).** `record-srs-2`, `record-m3`. **Full.**
- Set the hero's negative margin in CSS before the first paint (`.wr-pin #wr-goal{margin-top:calc(-1*var(--nav-h,92px))}`); the script only corrects a different height.
- The black bars get a fixed height and animate with `transform:scaleY()` instead of height.
- Target CLS under 0.05.

**6.3 Record end card readable.** `record-srs-4`. **Full.**
- The end card fades in only after the clock has gone (`seg(eE,.45,.9)`).
- A scrim behind it. Kicker in light orange or white, lede #e6e4e4.
- The tiny terrain credit moves into "About these numbers".

**6.4 Record: the "time compressed" warp on phone.** `record-srs-7`. **Full.** No red-green-blue streaks on phone. A short monochrome blur (at most 0.4 screen of scrolling), then a cross-fade to the end photo. A still frame where the phone's graphics are weak.

**6.5 Record title.** `record-srs-6`. **Full.** Close the big gap between SPEED and RECORD to one word space at the end of the opening. A thin light outline on the photo-filled WORLD and ATTEMPT. Use the gutter from 1.9.

**6.6 Record images.** `record-srs-10`, `record-srs-9`, `record-srs-35`. **Full.**
- The Kerio photo at 1600, 2400 and 3200 px with sizes=100vw, and a dominant-colour background while it loads.
- The pilot-in-pod cut-out at 2x, with its path ending before the "36" at every width (it overlaps on tablet).
- [Owner supplies] Kenya or in-flight photos for Audience and Partner, instead of reusing the Partners portrait and handshake.

**6.7 Record small fixes.** `record-srs-11`, `record-srs-13`, `record-srs-15`, `record-srs-16`, `record-srs-20`, `record-m2`. **Quick.**
- Optical alignment of the giant "Kerio Valley" (`margin-left:-.05em`).
- One section rhythm (`--wr-pad:clamp(80px,9vw,128px)`), and less empty space above the footer.
- The phone chapter bar solid (96%), with 44 px number targets.
- The "Flown" number left-aligned under its label, in tabular numbers.
- Padding on the source links.
- The Audience portrait full width under 900 px.

**6.8 Calendar page.** `record-srs-21`, `record-srs-25`, `record-srs-27`, `record-srs-28`. **Quick / Full.**
- The sheets start at January; the cover appears in the hero only (or is labelled "00 / 12" in white).
- The month strip fades at the right edge, snaps, and sits on the gutter.
- A compact five-round summary under the hero buttons, with the full table kept at the end.
- The doubled rule above the table goes.

**6.9 Calendar on phone.** `record-srs-26`. **Full.** Pinch and double-tap zoom in the lightbox. The label wraps instead of "FEBRU…". A one-line round summary under each sheet.

**6.10 Partners small fixes.** `record-srs-31`, `record-srs-33`, `record-srs-36`, `record-srs-37`. **Quick.**
- Swap the square "Touch The Sky With Glory" tile, or use a local 16:9 crop.
- At ≤600 px, hide the rail and its circles and put the number above the title, so text uses the full width.
- The 44 px host avatar as a 96/144 px webp (today a 373 KB PNG).
- Stat labels share one height.

---

### Round 7: podcast, library, episodes, topics (8 items)

**7.1 Episode bottom bar.** `episodes-3`. **Quick.**
- `src/v2.css` 1814-1823: `.v4-epbar{padding:.5rem var(--gutter) calc(.5rem + env(safe-area-inset-bottom));background:rgba(20,21,25,.92);border-top:1px solid var(--edge)}`.
- `.v4-epbar .btn-solid{transform:none;padding:.6rem 1.2rem;border:0}` and `.v4-epbar .v4-next{border:0;padding:0 .4rem;min-height:44px}`.
- About 60 px tall instead of 130.

**7.2 Episode page order and hero.** `episodes-5`, `episodes-6`, `episodes-10`, `podcast-m7`. **Full,** in `generate_chapter_deck.py` and episode.css.
- On phone and tablet the summary comes first, and the chapters sit in a collapsed "Chapters (13)".
- The guest panel full width.
- The hero copy centred in its column (the globe stays), and the dots kept on phone.
- Breadcrumb links with 44 px tap areas without moving the layout.
- "from €1,300" never splits.

**7.3 Episode video: a sharp picture, YouTube loaded on click.** `episodes-2`, `podcast-m6`, `tags-safety-2` (image). **Full.**
- The poster as maxresdefault over mqdefault (two layers).
- A click-to-load player with the `.md-play` rounded rectangle (never round) and Share kept. This saves about 1 MB per visit.
- Topic lead cards use hqdefault or the site's own stills.

**7.4 Topic chips and pull quotes.** `episodes-8`, `episodes-9`. **Quick.**
- One chip style. Tags without a page listed as plain text ("Also: Colombia, Roldanillo, Tourism").
- Pull quote: the big glyph only (no inline “ ”), larger (clamp(1.5rem,2.4vw,2.2rem)), about 28ch wide.

**7.5 The feed never shows an error.** `podcast-4`, `sw-28`. **Full.**
- The latest 6 episodes are baked into podcast.html at build, and the live feed only replaces them when it succeeds.
- The RSS box hides itself instead of printing an error.
- The star specks are kept off its text.
- rss-feed.js is not touched.

**7.6 Podcast page sections.** `podcast-3`, `podcast-5`, `podcast-7`, `podcast-8`, `podcast-m2`, `podcast-m3`, `podcast-m4`, `podcast-m5` (card meta), `podcast-m10`. Mostly **Quick.**
- Phone stats on one row with real gaps, numbers at least 1.6rem (your 20 Oct rule).
- "What You Can Expect": equal-height cards, aligned chevrons, 3+2 on tablet, "Mini-series".
- Centred eyebrows without the stranded rule.
- The host photo sits on the section rule (about 6rem bottom padding), left-aligned on tablet.
- Collaborate / Sponsor cards line up their MORE toggles.
- Map zoom controls inside the gutter, below the globe on phone.
- Tablet listen buttons 2×2 with shared lines, and the newsletter text on the gutter.
- Episode-card separators that never end a line.
- [Owner yes] Hide the footer's "Listen on" row on the podcast page, or drop the button row above it.

**7.7 Library.** `library-3`, `library-6`, `library-7`, `library-8` (closing row), `library-9`, `podcast-m8`. **Full.**
- Guest tiles from clean head crops, and the same monogram style for every guest without a photo.
- Table: "Reel" and the real running time for highlight reels, titles on 2 lines without "…", the shelf on its own line on phone.
- Lead film: a sharp large still with its title below the image.
- The closing "Topics →" gets 3-4 topic chips.
- Laptop meta separators, and captions at 12-13 px in a lighter grey.
- The two column headings on one baseline, and the gap before "By topic" closed.

**7.8 Topic pages.** `tags-1`, `tags-2`, `tags-3`, `tags-safety-3`. **Full.**
- In `tools/v4_topics.py`, a baseline-only sparkline for tags without dates, pinned to the tile bottom.
- Matching closing links.
- Full-width search on phone; a combined chart in the empty hero column is optional.
- Safety cards: a fallback description from chapter titles, the duplicate "30 conversations" dropped, a compact phone row with a 2-line description.
- Greyscale-until-hover stays (approved).

---

### Round 8: knowledge base (8 items)

**8.1 No empty half in the bands.** `knowledge-4` (major). **Full.** `.band{align-items:start}`. Show the first "Read more" paragraph in the right column by default; "Read more" opens the rest. Existing episode text only.

**8.2 Hub chart on tablet and phone.** `knowledge-27` (major). **Quick.** Below 980 px, hide `.clb-sky` (the levels below show the same thing), or show a compact version with topic names and labels at least 24 px from both edges.

**8.3 Ghost numerals.** `knowledge-3`. **Quick.** `.band .num{position:static;display:block;line-height:.8;margin-bottom:.4rem}`. The parallax can stay.

**8.4 Diagram labels and captions.** `knowledge-5`, `knowledge-11`, `knowledge-10`, `knowledge-33`, `knowledge-36`, `knowledge-37`, `knowledge-39`, `knowledge-m5`, `knowledge-m7`. **Full.**
- Labels start fading in within 0.2 s, over 0.3 s; reduced motion shows the finished drawing.
- A halo behind every diagram label: `svg.kbd text{paint-order:stroke;stroke:var(--bg);stroke-width:5px;stroke-linejoin:round}`. Nudge the 3 or 4 labels that sit on lines.
- Tracked-capital notes ("SCHEMATIC", "2D INVISCID…", "THE SLANT…") move into the sentence-case source caption.
- Flight Mechanics lift panels: labels and captions on one 3-column grid, each panel's streamlines kept in its column, one label per panel.
- Sky Gods: one unit style ("8,000 m") inside the content edge, and the volume-chart text at 4.5:1 contrast or better.
- Every band figure contained within the page width, with a soft side fade.

**8.5 Phone versions of three diagrams.** `knowledge-12`. **Full.** Portrait versions (kbd-p) of Lake Keepit, Sky Gods "Knowing when to stop" and the Flight Mechanics lift panels, with labels of 11 px or more.

**8.6 Topic-page furniture.** `knowledge-6`, `knowledge-7`, `knowledge-13`, `knowledge-15`, `knowledge-34`, `knowledge-35`. Mostly **Quick.**
- Breadcrumb items never split (nowrap).
- Phone stats in a 2×2 grid.
- An open FAQ question shows its intended orange left rule (`border-image:none` on `[open]`), the line runs to 92%, and answers are about 1.1rem.
- Caption links with larger tap areas.
- The episode pop-up fits the screen (`max-height:calc(100dvh - 4rem)`), with a sticky action bar and space above "// INSIDE".
- On phone and tablet, the hero drawing sits above the title, with nothing behind the text.

**8.7 Pages with a single item.** `knowledge-25`, `knowledge-30`, `knowledge-31`, `knowledge-32`, `knowledge-38`. **Full.**
- Level 03 (one topic) and Weather Patterns (one episode) as wide features: large thumbnail with `.md-play`, guest, length, chapters, Share.
- Meteorology's series as a full-width two-column feature, its four points linked to the Weather Patterns sections.
- Meteorology gets a "Next in the Knowledge Base" block (with 1.10's fix).
- The large Next card gets the next page's drawing at low opacity, and the small cards get a visible edge.

**8.8 Knowledge base hub.** `knowledge-23`, `knowledge-24`, `knowledge-26`, `knowledge-m3`, `knowledge-19`, `knowledge-28`, `knowledge-20`. **Full.**
- One altimeter, not two.
- "See all 30 episodes →" links, and the site's rail arrows.
- "Scroll to climb" fully above the fold, a normal gap before level 01, and a closing band (Search · Ask the next AMA · Listen).
- Three topics in a row at tablet, never 2+1.
- A designed audio-only thumbnail made from real photos.
- A fallback when a thumbnail is smaller than its box.
- [Owner yes] Greyscale-until-hover on the hub vs colour on the topic pages: pick one.

---

### Round 9: About, Mission, legal pages, sitemap, 404 (10 items)

**9.1 Legal tables on phone.** `legal-1` (major). **Full.** In policies.css, below 40rem each table row becomes a small card with labelled fields; the labels come from `data-label`, added in `generate_policies.py`. Covers privacy and cookies.

**9.2 Legal "On this page".** `legal-3` (major), `legal-m2`, `legal-2`. **Full.**
- Below 60rem the list collapses into "On this page · N sections".
- Even spacing: `.pol-toc a{display:block;min-height:0;padding:.6rem 0}` (v2.css:1142), with tap targets still 44 px or more.
- Split the follow-the-reading part out of `MISSION_*` in `tools/v4_polish.py` and add the six policy pages, so the list highlights where you are, as on Mission.

**9.3 Legal right-hand column.** `legal-4`. **Full.** From 80rem, a sticky third column with facts the page already has: last updated, contact email, Print / Save as PDF, links to the other policies. Nothing newly written.

**9.4 Legal documents.** `legal-7`, `legal-8`, `legal-9`. **Full.**
- Participant Agreement: a form preview (labelled blank lines, ☐ photo-choice boxes, a Name / Date / Signature row) and "Print / Save as PDF" with a print stylesheet.
- Safety: questions without numbers, a link to Terms section 7, [Owner yes] rewording of the generic answers.
- Corrections: "Report a correction" as the orange button. A corrections log only once there is a real first entry.

**9.5 About flight path.** `about-7` (major), `about-6` (alignment). **Full,** in the About script of `tools/v4_polish.py`.
- The path starts earlier (rootMargin `'0px 0px -15% 0px'`) and draws in about 1.4 s.
- Each waypoint appears only when the line reaches it.
- Each milestone sits under its diamond, or a short drop line connects them.

**9.6 About page layout.** `about-9`, `about-10`, `about-11`, `about-14`, `about-15`, `sw-27`. **Full.**
- The founder photo full width on phone.
- [Owner supplies] a pull quote, ratings, licence and podcast link for the founder section.
- Trip cards line up across the row (subgrid), dates never break, and the last odd card runs full width at tablet.
- Corner brackets at the same inset on both photos.
- Card photos sized properly (480/800 px) with a colour placeholder.
- Small stats fade in once instead of counting up through wrong numbers.

**9.7 Closing link arrow.** `legal-5`. **Quick.** At `src/v2.css:1854`, make `.v4-next-a` inline and keep the last word and the arrow together in a nowrap span.

**9.8 Mission hero crop.** `mission-2`. **Quick.** object-position on the hero photo so the dark helmet dome is out of frame.

**9.9 Sitemap.** `sitemap-3`, `sitemap-4`, `sitemap-6`. **Quick.**
- The "EXPEDITIONS" label moves to the top left, off the India photo.
- The "how to use" line moves next to the sky and says "Tap" on touch screens.
- Trips as one list with small sentence-case dates, sub-labels flush with their links, and "Home" no longer filed under Listen.

**9.10 404.** `404-1`, `404-2`, `404-3` (spacing). **Full,** in `tools/generate_404.py`.
- An orange "Back to the home page" button beside Search.
- The doors start above the fold at 900 px.
- A smaller gauge on phone.
- A slow vario flutter, off under reduced motion.
- More space above the doors, and a one-line caption.

---

### Round 10: site-wide system and polish (8 items)

**10.1 Sticky in-page bars.** `knowledge-9`, `knowledge-16`, `trips-m7`. **Quick / Full.**
- The trip and KB sub-nav fades at the right edge (`mask-image:linear-gradient(90deg,#000 calc(100% - 40px),transparent)`), with `scroll-padding-inline:var(--edge-x)`.
- The active item scrolls into view.
- The KB jump bar moves inside `<main>`, so it lets go when the article ends.

**10.2 Menu overlay.** `sw-5`, `sw-6`, `sw-25`, `sw-m4`, `sw-20`. **Full.**
- About 40 KB card thumbnails, warmed when the pointer reaches Search or the menu button.
- On phone, card titles left-aligned with their sub-links, and the KB drawing dimmed behind its title.
- "SRS 2027 Calendar" and "Speed Record" together in one "Now" strip.
- Expeditions sub-links add Kazakhstan, Peru (register interest) and Norway; KB gets sub-links.
- The header is hidden while the menu is open (no orange smudge).
- A 44×44 search icon in the phone and tablet header that focuses the field, and a shorter phone header (about 72 px).

**10.3 Search quality.** `sw-3`, `sw-4`. **Full.**
- Match at word starts, simple word endings, and one-letter typos for longer words.
- "N results" plus "Show all in the library".
- Matched words highlighted, and a cap per kind of result.
- A friendly empty state with topic chips.

**10.4 Footer contents.** `home-24`, `trips-21` (listing), `sw-18`, `sw-19`, `media-25`. **Full,** in `tools/v4_footer.py`. [Owner yes: you chose the footer's contents on 28-29 Oct.]
- "Fly With Us" adds All expeditions, Norway, SRS 2027 Calendar and Speed Record.
- Amazon Music added to "Listen on", with its label inline before the links and styled like the column heads.
- On phone, the columns become collapsible sections (footer about 600 px instead of 1,092).
- Instagram and Enquire stay out, as you decided.

**10.5 Current page in the header.** `sw-26`. **Quick.** About is marked as the current section on media.html and the media event pages.

**10.6 One section-heading style.** `site-4`, `sw-11`. **Full.** [Owner yes: the library's look came from a preview you approved.] One heading component (sentence-case label, orange dash, one title size) across library, record, KB and topics. Orange spaced capitals only for the one hero eyebrow per page.

**10.7 Design tokens.** `sw-10`, `sw-12`, `sw-13`, `media-20`, `sw-14`. **Full.**
- Buttons: two heights and one font style. WhatsApp is always the same component; the rules toggle has one shape.
- Three H1 sizes (the library's tier is your call).
- One section spacing (`--section-y`); remove the home page's private spacing tokens.
- Two corner radii, keeping the approved 14 px play button and deliberate live pills.

**10.8 Page loading in the head.** `sw-24`. **Full.**
- `defer` on v2.js and v4-calm.js.
- One merged stylesheet per page type, with critical CSS inline.
- Font files trimmed to the weights in use.
- [Owner yes: a hosting change] Cloudflare in front of the site for long-lived caching (today every file is re-checked after 10 minutes).
- Open item (24 Dec, after the Round 10 check): the defer, the DM Sans 600 preload and the trimmed weights are in; the
  one merged stylesheet per page type, with critical CSS inline, is not. It changes every page's head, the ?v= hashes
  and the app's file list, so it belongs to a build chat that runs ./build.sh and every check, not to a repair pass.

---

### Not worth doing, or not as first proposed

| Finding | Dropped part | Reason |
|---|---|---|
| home-4 | One container rule for every section site-wide | Too broad and risky; targeted fixes 1.7-1.9 do the job. |
| home-12 | Share on the hero's background images | Art-directed backgrounds; buttons would clutter the opening. |
| home-15 | Destination names shown as dots | The single-baseline fix is enough. |
| home-21 | Progress ring on the pause control | Optional. |
| trips-12 | Preloading all 60 ridge frames | The freeze was not reproduced. |
| trips-17 | Restyling the terrain labels | Taste; only the spelling is wrong. |
| trips-25 | Dropping the gallery pin on phone | Naming frames and cropping fix the real problem. |
| trips-29 | Removing the ghost button's top rule | Taste; the misalignment is the flaw. |
| trips-21 | Treating the "||" as a wind-sound toggle | It is your footage pause button; it gets a label (4.11). |
| podcast-1 | Removing the voices wall or its motion | You approved it on 20 Oct; it is moved instead. |
| podcast-2 | Removing the drift | Motion is only ever added to; pause and control instead. |
| podcast-5 | Showing all descriptions open | Taste. |
| episodes-3 | Hiding the bar on scroll | Optional. |
| tags-safety-3 | Colour thumbnails | Greyscale until hover is approved. |
| tags-3 | Combined chart on /tags | Optional. |
| knowledge-2 | A new page-wide texture | Only on your yes; the air layer is that idea. |
| knowledge-6 | Renaming categories | Your names; nowrap is enough. |
| knowledge-7 | Laptop hairline padding | Too small to matter. |
| knowledge-10 | Horizontal masks on figures | The streamlines already fade. |
| media-2 | CSS scroll-snap as a replacement | Still snapping. |
| media-5 | Sideways-scrolling stand line | Hides stops. |
| media-8 | Calling the round viewer buttons a rule breach | They are not play buttons; the viewer switch solves it. |
| media-17 | Adding "Photo 8 of 185" | Already shown. |
| media-19 / media-22 | Podium recolour, renaming "Read the episode" | Optional. |
| record-srs-1 | Taking the whole hero off scroll | Only the opening is timed. |
| record-srs-10 | Eager loading the Kerio photo | Late load not reproduced. |
| record-srs-11 | The "y" descender collision | The claim was wrong. |
| record-srs-25 | Sticky month bar | Optional. |
| legal-4 | Owner-written policy summaries | Risk of invented content; facts-only column instead. |
| legal-8 | Accordion layout | Taste. |
| legal-9 | An empty corrections log | Would look unfinished. |
| about-12 | Re-sorting the cards by status | Already sorted by status. |
| sw-1 | Removing the loader everywhere | You approved it; offered as an option. |
| sw-5 | Repositioning the KB drawing on laptop | Taste. |
| sw-14 | Squaring the home podcast thumbnail | Not without asking. |
| sw-18 / sw-19 | Re-adding Instagram or Enquire to the footer; a back-to-top link | You removed them on 28 Oct; back-to-top is optional. |
| home-13 | Framing it as a rule breach | Audio may keep its own controls; changed anyway because it reads as video. |

### What we need from you, by round

- **Round 1:** a language switcher on every page or none; the Speed Record short label; the card's fold name; optionally, the loader only on 3D pages.
- **Round 2:**
  - what "conversations" counts;
  - I/we on About;
  - Schrempf, the Aviate order and the display currency;
  - the 2.14 checklist;
  - fixing the Day 1 thumbnail on YouTube;
  - lines for Kazakhstan, Peru and Panchgani, and the missing trip and record facts.
- **Round 3:** the giant hero word for DE/FR.
- **Round 4:** Norway photos (hero original and one per stop); Kenya originals; guide portraits and bios; frame names; the Cloudflare email setup; the emoji animals.
- **Round 5:** gallery selects; the Media call-to-action pattern.
- **Round 6:** Kenya photos for the record page.
- **Round 8:** greyscale on the hub.
- **Round 9:** the founder facts; rewording of the safety answers.
- **Round 10:** footer contents; heading style; Cloudflare caching.

---

## 3. Bigger moves (the world-class gaps worth doing)

Sizes: S = less than one session, M = 1-2 sessions, L = 3-5 sessions, XL = weeks plus your accounts or content. **Recommended first: 1, 2, 4 and 5.**

1. **A real design system with screenshot checks (L).** A tokens file (colours, three title sizes, spacing, two radii, motion timings) and about 10 shared components (button, section heading, card, chip, media frame with Share, stat, footer). Playwright screenshots at 390, 820 and 1440 are compared on every push in `tools/v4_gates.py`, with the edge gate from 1.9. *Why:* most of the 310 findings are the same few parts built differently. This is what stops you having to point out edges.
2. **One source of truth for content (M).** Episode counts, trip dates and prices, and guest names come from one data file and are injected at build. A gate fails if any page disagrees. *Why:* counts, Norway and currencies. 2.1 is the first step.
3. **A booking funnel that works (XL).** The enquiry posts to the worker with an instant confirmation. Live availability per departure ("4 of 6 places left"). A deposit checkout (the drafted book.html plus Stripe). *Why:* €1,300-2,100 trips are sold through a mailto link today. Needs your Cloudflare and Stripe accounts.
4. **Proof and trust next to every call to action (M build, plus your content).** Guide portraits with credentials, pilots' quotes with name and country, a past group photo, organiser quotes and partner logos on Media and Partners, the founder's real numbers on About, and a downloadable sponsor media kit. *Why:* the site asks for bookings and sponsorship without showing a single person or third-party voice.
5. **Speed as a feature (M, after 3.10, 3.11 and 10.8).** A budget enforced in the checks: LCP under 2.0 s on a 4G phone, CLS under 0.05, under 1 MB. AVIF/WebP srcset and blurred placeholders everywhere, Cloudflare caching, then the loader retired except on 3D pages. *Why:* the first second decides whether the site feels premium.
6. **A mini audio player that keeps playing across pages, with a read-along transcript (L).** Chapter clicks seek the audio, and the current line lights up. *Why:* the signature of world-class podcast sites. The page transitions already make it possible.
7. **Command-palette search (M-L).** Ctrl/Cmd+K or "/", results grouped by episode, guest, topic, trip and knowledge base, including transcript lines that jump to the timestamp. *Why:* the transcripts are the site's unique asset and today they are searchable only page by page.
8. **One clean photo set (M, plus your time).** Guest portraits and wide stills cut from the films (no burned-in titles), and captions with names and moments. *Why:* this one set fixes the guest grid, film leads, episode heroes and topic leads, and makes every photo shareable and findable. It also enables an editorial episode page (cinematic still, big quote, chapters as a timeline, guest card).
9. **One motion language (M-L).** One easing curve and duration scale. Every effect fades before an edge. Scroll hand-offs between sections (hero timeline into Every Departure, card photo into the trip hero), and the air layer as one continuous page atmosphere. No smooth-scroll library (you reverted it). *Why:* the effects are each nice but read as several different studios.
10. **Trip depth (L, plus your content).** Day-by-day itineraries, included and excluded lists, accommodation, a season and conditions chart per destination, and on Expeditions a comparison table plus "Which trip suits me?" that preselects the enquiry. *Why:* this is what buyers of €1,300-2,100 trips look for.
11. **Phone-first designs, not shrunk desktop ones (M).** A dedicated phone Every Departure, portrait diagrams with tap-to-zoom, the calendar, the trip timelines. *Why:* most visitors are on phones, where the shrunk layouts read as broken.
12. **Event pages as stories, and a reel on the Media hub (L).** Hero, then a 30-second highlight film, the race in five frames, podium and race chart, talks, season. A muted autoplaying reel in the hub hero. Results cards (views, watch time, countries) and sponsor-placement examples per package. *Why:* the film is the product being sold, and it sits 17 screens down today.
13. **Record attempt with momentum (M).** Open on the real film. Use the terrain as a live "this flight vs record pace" race. Add a status module: countdown to 18 Jan 2028, open partner slots, race-day alerts. *Why:* partners buy momentum, and the page has no sense of time.
14. **Knowledge base as an authority (L).** One signature interactive per topic (a draggable wing showing lift moving, a live tephigram, an altitude scrubber). The guest's own 20-second clip played in place. "Start here" paths for new, XC and gear-buying pilots. "Last checked / reviewed by / report a correction" on every answer.
15. **Proper localisation (M).** A deliberate brand word or a translated hero, local months and price formats, and nav labels written for each language, not squeezed.
16. **Header and footer as landings (M).** Four main nav items with panels showing the next departure with its countdown and the latest episode with play. A footer with the next departure, latest episode, contact and newsletter.
17. **Documents and dead ends done properly (M).** A Participant Agreement you can fill in and sign online, a public corrections log, and a 404 that guesses the page you meant.
18. **An accessibility standard (S-M).** axe-core checks on the 20 main templates, focus handling in menus and dialogs, and a visible skip link on the gutter.
19. **An interactive SRS calendar with print and share (M).** A year overview with the five rounds, per-round cards (venue, weather window, travel), "add this round", a print-ready PDF, and month cards sized for Instagram stories.