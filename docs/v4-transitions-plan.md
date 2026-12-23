# Page changes without flicker: the plan (chat 35, 17 Dec 2026)

Owner, 17 Dec (with a recording): "the flicker has gotten worse ... the transition between clicks should be
immersive and smooth and not flickery and this has to be applied site wide". Plan first, then do it.

## What the recording shows (30 frames a second, stepped through one by one)
1. Both pages visible at once for about 0.7 s: the new page fades in ON TOP of the old one (chat 34's change).
2. The picture that grows into the player goes nearly black, then bright: the player's picture is a YouTube
   image that is not loaded when the browser photographs the new page.
3. The header vanishes and fades back in, and the header's flight read-out text crosses the logo.
4. A text link (no picture) still flies some unrelated picture across the screen.

## Why: four pieces of code drive the same page change
- styles.css: the browser's page change switched on, every moving part .32 s, the header held still.
- src/v2.css IMMERSION: the whole page lifts, sinks or slides by direction, the new page fades in over the old.
- script.js: the clicked thumbnail is named so it grows into the episode player.
- src/v2-immersive.js (6): ALSO names a picture on click, falling back to any picture nearby: the wrong image.
They were added at different times and fight. Each earlier fix tuned one of them; the others undid it.

## The rule from now on: one page change, written once (styles.css "PAGE CHANGES"), nothing else touches it
1. The new page is solid from the first frame, under the old one. The old page fades out on top (0.42 s) while
   the new page settles from 1.02 to 1 (0.7 s, the site's long easing). At no moment are two half-see-through
   pages stacked, and the dark background never shows: no dark flash, no double image.
2. The browser's default "add the two pictures together" blend is turned off (it brightens the mix).
3. The header is held still when it is on screen on both pages; otherwise it simply arrives with the new page.
4. A thumbnail that grows into the player stays fully visible until it lands, so a player picture that has not
   loaded can never show as black. Only a link that holds its own picture on screen grows (script.js); the
   duplicate in v2-immersive.js is removed.
5. Anything named on only one side (the player arriving from a text link) appears with its page, no fade of
   its own.
6. Reduced motion: no page change animation at all (as now). Browsers without it (Firefox): a normal page load.
7. The direction moves (lift, sink, slide) are removed from v2.css.

## How it is proved before it goes live (not by eye alone)
- A test that clicks through the real pages in Chrome and records every frame: episode -> episode (the owner's
  case), episode sidebar text link, home -> episode, home -> destination, menu link, back button; laptop
  1440x900 and phone 390x844.
- Checks on the frames: no frame darker than both pages (no dark flash); the header area does not change when it
  is on both pages; no frame where the old page's text shows through after the new page is half in; it ends on
  the new page exactly.
- Then the full checks (./build.sh, v4_build.py, ./check.sh, v4_gates.py), then live, then the owner checks on
  laptop and phone. Not testable here: Safari on iPhone (it follows the same rules; the owner's phone is the test).
