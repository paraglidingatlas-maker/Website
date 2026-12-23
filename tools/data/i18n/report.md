# Translation report: wave 2 (chat 36, 23 Dec 2026), lean method

**Not live.** Everything below is on branch `claude/i18n-wave2` only; nothing goes to main or the site before the
owner says go. The mechanical check report (`python3 tools/v4_i18n.py check`) follows this summary: it PASSES,
2,823 segments "ok" in every language, all facts present and no broken links on the 104 translated pages.

## What was translated (de, fr, es, zh; the same segments in each)
- Batch 1 finished: India's 2 new segments (meta description e26d5e2e283c; "March to April, October to November"),
  so `destinations/india.html` is written again in all four languages; chat 31's player labels (Now playing,
  Back/Forward 15 seconds, Play, Pause, Close the player, Open listening mode: {1}) in config "js".
- Main pages: expeditions, about, mission, podcast, knowledge-base (hub only), media, partners, library,
  record-attempt, tags (index only), sitemap, corrections, book, fly-options.
- Norway, the SRS 2027 calendar page, and the five comp galleries (Coupe Icare, PWC Pegalajar, SRS Bassano,
  Piedrahita, Tapalpa).
- New English per language: **1,490 segments, 10,548 words** (42,192 words in all four). By page (words, each
  counted once where it first appears): podcast 1,044; media 1,010; knowledge-base 954; library 927; partners
  762; SRS calendar 610; record-attempt 594; mission 541; Coupe Icare 511; book 502; sitemap 472; Tapalpa 453;
  about 392; corrections 369; Norway 306; fly-options 287; expeditions 250; Pegalajar 158; tags 106;
  Piedrahita 97; Bassano 88; script strings 84; India 31.
- Also checked: 96 older pilot segments (526 words, from chat 27's media pages) that had a reviewed
  translation but had never been back-translated; they went through back + compare too.
- Not started (owner has not chosen): knowledge-base articles, tag pages, episode text, transcripts.
  Episode titles do appear on the library, podcast and knowledge-base hub pages and were translated there.

## The method (owner-approved lean method, 23 Dec)
One Sonnet translator per language (batches of ~3,200 words, a terms-only glossary of the 41 sourced terms, and
the live labels that share a word with the batch); a default-model reviewer (pick or correct, soft waives with
reasons, pointed at the live labels for repeated wording, told never to bend meaning to the glossary word match);
a blind Sonnet back-translation (translation only); a Sonnet comparer; the default model re-checking only the
flagged segments; a corrected segment goes back through back + compare. Locked facts and `validate` unchanged.
Agent tokens: about **3.85M** (2.90M in, 0.95M out): translate 1.09M, review 1.19M, back 0.49M, compare 1.03M,
re-check 0.04M; about US$27 at list prices. (Batch 1 used ~7M with the full method for ~10k words.)

## Flagged sentences and how they were resolved
- Reviewer changed 64 de / 40 fr / 41 es / 35 zh of the translator's segments (terms, consistency with live
  labels, softened or strengthened wording); 53 / 27 / 41 / 77 soft checks waived, each with its reason (mostly
  "paragliding" used as a modifier, brand names such as Niviuk Paragliders, "landing" as an act not a field).
- Comparer flagged 13 de / 18 fr / 13 es / 20 zh. Default-model re-check: 2 / 7 / 3 / 2 overruled (comparer
  wrong, reason kept in the record), 11 / 11 / 10 / 18 retranslated and checked again; 4 flagged a second time,
  settled by hand: de "Join me on Patreon" -> "Begleite mich auf {1}"; es the cut-off English card title
  "Scoring in Paragliding Competitions: A New Pilot's" -> "... para pilotos nuevos" (as de/fr); fr "The Claim"
  kept as "La demande d'homologation" (the FAI record claim); zh Norway "7 places" kept as 地点 (the seven stops,
  not seats).
- Layout and runtime fixes found in the browser check: es view counts cut off on phone media cards ->
  "vistas"; de/fr "The latest event" cut off in the gallery timeline -> "Neuestes Event" / "Dernier événement";
  zh "7,414观看次数" -> "{1}次观看"; fr "{1} sur {2} constellations trouvées".

## Tool and runtime changes (on the branch)
- `tools/v4_i18n.py`: SVG charts' aria-label/title/desc and textarea placeholders are now translated (they were
  left in English); the Tapalpa race-chart note (class gr-rc-n) is no longer skipped; config `split_by_kind`
  ("{1} views": YouTube vs a number) and `split_by_value` ("The {1}": Dhauladhar / Atlas / Paragliding World Cup)
  give one English form a translation per case; the runtime dictionary no longer turns a page segment with a
  name into a loose pattern ("The {1}" had turned "The site as a night sky" into "Der site as a night sky") and
  a number slot now matches only a number; the check no longer counts a loader's facts as missing.
- `prototypes/v4/v4-i18n.js`: number-only slots, empty parts allowed ("Task 1, , 48 photos"), English thousands
  grouped the language's way. `v4-i18n.css`: headings hyphenate only words of 10+ letters ("dei-nen",
  "ap-prendre" were broken). `record-hero.js`: the canvas draws WORLD/ATTEMPT from the page's own words (it drew
  English on every translated page); record-attempt.html's ?v= hash for it updated.
- Config "js": record legend (3), gallery task labels (8), weekday labels (7, already translated), the podcast
  feed error (2), the sitemap constellation counter (2).

## Open choices for the owner
1. French "Mission Statement" = "Notre mission" (chat 28's choice, already the live nav label; alternative
   "Mission"). Others: de Leitbild, es Declaración de misión, zh 使命宣言.
2. "Rift Immersive" / "Bir Immersive" kept in English as names (chat 28).
3. The record page's four big hero words are translated one by one: de WELT GESCHWINDIGKEIT REKORD VERSUCH,
   fr TENTATIVE VITESSE DE RECORD DU MONDE, es MUNDIAL VELOCIDAD RÉCORD INTENTO, zh 世界 速度 纪录 挑战 (the
   screen-reader title is a full sentence). Keep, or keep English words in the hero?
4. "Touch The Sky With Glory" stays English everywhere (the motto), e.g. "Prêt à Touch The Sky With Glory ?".
5. Listener comments on the podcast page and episode titles on the library page are translated.
6. English source issue: the knowledge-base card "Scoring in Paragliding Competitions: A New Pilot's" is cut off
   in English too.

## Checks run
`python3 tools/v4_i18n.py build` and `check` (PASS). Playwright at 1440x900 and 390x844 on all 22 pages x 4
languages (176 views, viewport and full-page shots): no horizontal overflow, no clipped text beyond what the
English page has; a runtime scan for English left after scripts run found only the motto. Not run here:
`tools/v4_gates.py` / `./check.sh` / `tools/v4_build.py` (the gates start their own server on 8765); run them
before any push to main. Images from paraglidingatlas-maker.github.io and the live-feed worker did not load in
this sandbox (network), so their alt text shows in some screenshots; that is not a translation fault.

---

# Translation check report

Generated by `python3 tools/v4_i18n.py check` on 2026-12-23.

Segments on the pilot pages: **2823** (24660 English words).

## Deutsch (de)

| | segments |
|---|---|
| ok | 2823 |

Glossary: 41 of 42 terms sourced for de.
- `de/index.html`: all facts checked
- `de/enquire.html`: all facts checked
- `de/destinations/panchgani.html`: all facts checked
- `de/destinations/kenya.html`: all facts checked
- `de/destinations/india.html`: all facts checked
- `de/expeditions.html`: all facts checked
- `de/about.html`: all facts checked
- `de/mission.html`: all facts checked
- `de/podcast.html`: all facts checked
- `de/knowledge-base.html`: all facts checked
- `de/media.html`: all facts checked
- `de/partners.html`: all facts checked
- `de/library.html`: all facts checked
- `de/record-attempt.html`: all facts checked
- `de/tags.html`: all facts checked
- `de/sitemap.html`: all facts checked
- `de/corrections.html`: all facts checked
- `de/book.html`: all facts checked
- `de/fly-options.html`: all facts checked
- `de/destinations/norway.html`: all facts checked
- `de/srs-2027-calendar.html`: all facts checked
- `de/media-coupe-icare-2026.html`: all facts checked
- `de/media-pwc-pegalajar-2026.html`: all facts checked
- `de/media-srs-bassano-2026.html`: all facts checked
- `de/media-srs-piedrahita-2026.html`: all facts checked
- `de/media-srs-tapalpa-2026.html`: all facts checked

Waived checks (each with its reason):
- `03415eb60d01`: {'left in English': "'Bir Immersive' is the section's name, kept in English (coordinator)"}
- `0362adf0c889`: {'country': 'Swahili tagline, kept in Swahili'}
- `0b1694751e73`: {'glossary': 'wildlife reserve, not the reserve parachute'}
- `0c41a78fa973`: {'glossary': "compound 'Gleitschirmwettbewerbe'"}
- `12a77c9b64ed`: {'glossary': "'pilot rating' is the licence level (Lizenzstufe); the word Pilot would only be added to satisfy the match"}
- `13a82e78b830`: {'glossary': "'landing' here is the act (Außenlandung / Landung), not the landing field"}
- `155a4e859074`: {'glossary': "'Survival Guide' for pilots: 'für Gleitschirmflieger' is the natural form"}
- `158488221f07`: {'glossary': "'launches' is the verb (startet)"}
- `16bfd014a905`: {'glossary': "compound 'Gleitschirmwettbewerbe'"}
- `17d8aa968e19`: {'glossary': "'by paragliding' in a list of means of travel: 'mit Gleitschirm' is the natural form"}
- `1875aaea3300`: {'glossary': "'paragliding' used as an adjective: German compounds it with the glossary's own word Gleitschirm (Gleitschirm-Podcast); Gleitschirmfliegen is the noun for the sport"}
- `1b42d1673f56`: {'glossary': "'glide' is the verb (gleiten), not the glide ratio"}
- `1b78c77fd8ae`: {'glossary': 'paragliding is an adjective here (paragliding tour); "Gleitschirmtour" matches the live labels'}
- `1cac851f6415`: {'country': "'Archaeological Survey of India' is an organisation's own name, kept in English"}
- `1efafb0dded6`: {'glossary': 'UP Paragliders is a brand name and stays as written'}
- `224b543ea12b`: {'glossary': "'landing' here is part of 'top landing', rendered with the glossary's Toplanden, not the landing field (Landeplatz)"}
- `24531470e4eb`: {'glossary': "'launch' used as a verb here = starten / Start, not the launch site"}
- `29e7b254539a`: {'glossary': "'Paragliding Tours' rendered as the compound 'Gleitschirmreisen'"}
- `2a9c4fd5ed22`: {'glossary': "'launch' is the verb (starten); the sites are Startplätze"}
- `31ba42d6c570`: {'glossary': "'landing' here is the act (Außenlandung / Landung), not the landing field"}
- `338a858af52f`: {'glossary': "compound 'Gleitschirm-Meisterschaft'"}
- `34a2dd009d1d`: {'glossary': "'landing' here is the act (Außenlandung / Landung), not the landing field"}
- `34adb5fa1de1`: {'glossary': "'paragliding' as an adjective: compound with the glossary word Gleitschirm"}
- `3541dda20bdc`: {'glossary': "adjectival use ('paragliding technology'); 'Gleitschirmtechnik' is the natural compound"}
- `369aa88d4077`: {'glossary': "'Gleitschirmsport' is the natural form for the sport's governance"}
- `381b4d1817aa`: {'glossary': 'Ozone Paragliders is a brand name'}
- `3c8fe692d32a`: {'glossary': "compound 'Gleitschirm-Tutorial'"}
- `3d4c256bbca9`: {'glossary': "plural 'Start- und Landeplätze' (= Landeplatz)"}
- `40ac7a9b2169`: {'glossary': "plural Landeplätze (= Landeplatz); 'paragliding' rendered 'mit dem Gleitschirm' in the compound"}
- `44b5c64da826`: {'glossary': "adjectival use ('paragliding competitions'); 'Gleitschirm-Wettbewerben' is the natural compound"}
- `44f7b74d06cb`: {'glossary': "'Paragliding' and 'India' are inside the organisation's own name, Paragliding Association of India, which stays as written", 'country': "'India' is inside the organisation's own name, Paragliding Association of India"}
- `4550aaf7aa7e`: {'glossary': "'landing options' = Landeplätze (plural of the glossary term)"}
- `48fdd02f31df`: {'language': "brand line 'Touch The Sky With Glory' kept in English"}
- `4a80dd8ea82b`: {'glossary': "'paragliding' is used as an adjective ('paragliding interviews'); 'Gleitschirm-Interviews' is the natural compound"}
- `4aebe8c22a53`: {'glossary': 'UP Paragliders is a brand name'}
- `4c04b97c15fd`: {'glossary': "'paragliding tour' = Gleitschirmtour, the natural compound (the noun is Gleitschirm-)"}
- `4ca9685eab65`: {'glossary': "'landing' is the act of landing here, not the landing field (Landeplatz)"}
- `53516dd2351d`: {'glossary': "'thermal layers' = warm clothing, not thermals"}
- `55164c965abe`: {'glossary': "adjectival use; 'Gleitschirm-Wissensdatenbank' is the natural compound"}
- `5524bb564250`: {'glossary': "'launch' used as a verb here = starten / Start, not the launch site"}
- `55d8ace47701`: {'glossary': 'plural Landeplätze is the glossary term (waived per coordinator)'}
- `58b84bdc646b`: {'glossary': "'paragliding tour' = Gleitschirmtour (compound)"}
- `60fae00e10b6`: {'glossary': "compound 'Gleitschirmwettbewerbe'"}
- `62f76fa49bf9`: {'glossary': "adjectival use; 'Gleitschirm-Wissensdatenbank' is the natural compound"}
- `665eaf727dea`: {'glossary': "'Paragliding' is inside the organisation's own name", 'country': "'Kenya' is inside the organisation's own name (Paragliding Association of Kenya)"}
- `6efb3fcbfd18`: {'glossary': '"launches" here means product launches, not a launch site'}
- `75817679eaf9`: {'glossary': 'Ozone Paragliders is a brand name'}
- `767cb3ba9af1`: {'glossary': "adjectival use ('paragliding competitions'); 'Gleitschirm-Wettbewerbe' is the natural compound"}
- `772a7ddcb0fb`: {'glossary': "'glide' here is a long glide (Gleitflug), not the glide ratio (Gleitzahl) the glossary means"}
- `77599cd0617f`: {'glossary': "'the launch' is the act of taking off (Start), not the launch site"}
- `7d0ba7c4bf4f`: {'glossary': "compound 'Gleitschirm-Querdenker'"}
- `7d5d1f160e27`: {'glossary': "'launch' used as a verb here = starten / Start, not the launch site"}
- `7f23792f159a`: {'glossary': 'paragliding is an adjective here (paragliding tour); "Gleitschirmtour" matches the live labels'}
- `7fdf4742dcd5`: {'glossary': "'paragliding tour' = Gleitschirmtour, the natural compound (the noun is Gleitschirm-)"}
- `80da347bf9f0`: {'glossary': 'here paragliding is an adjective (paragliding reviews); the compound Gleitschirm-Testberichte is the correct German'}
- `8328b9cb9aab`: {'glossary': 'wildlife reserve, not the reserve parachute'}
- `8343df5ca381`: {'glossary': '#paragliding is a hashtag and stays as written'}
- `8eb7fbc28c79`: {'glossary': "'glide' here is a gliding flight, not the glide ratio (Gleitzahl)"}
- `909cf57e8a8c`: {'glossary': "'launch' used as a verb here = starten / Start, not the launch site"}
- `9c4a33022cd7`: {'glossary': "'paragliding' is used as an adjective here ('tandem paragliding flight'); 'Tandemflug mit dem Gleitschirm' is the natural form"}
- `9ded765204d4`: {'glossary': "truncated title, possessive/adjectival use; 'Gleitschirm-' compound is correct"}
- `9fbc706c7dd6`: {'glossary': "verb form 'einklappt' of the accepted term 'Einklapper'; the question is about any collapse, not only an asymmetric one"}
- `9fca955512fa`: {'glossary': "'paragliding pilot' = Gleitschirmpilot"}
- `a0a878357dae`: {'country': "Mount Kenya is the mountain's name"}
- `a232866143be`: {'glossary': "'paragliding tour' = Gleitschirmtour, the natural compound (the noun is Gleitschirm-)"}
- `a308af52f4c1`: {'glossary': 'AirDesign Paragliders is a brand name'}
- `a54b12c19822`: {'glossary': "compound 'Gleitschirm-Testberichte'"}
- `aae454b44918`: {'glossary': "'launch' used as a verb here = starten / Start, not the launch site"}
- `ab25fcd650c9`: {'glossary': "'paragliding' as an adjective: compound with the glossary word Gleitschirm, as on the home page"}
- `afa5447f32f6`: {'glossary': 'helicopter rescue retrieval (Bergung), not the retrieve driving service'}
- `b516f1c72e7c`: {'glossary': "'landing' here is the act (Toplanden, landen), not the landing field; text unchanged, waiver added by chat 28"}
- `bd8b6779fec9`: {'glossary': "'Gleitschirmsport' is the natural form here"}
- `c6fc47a975d2`: {'glossary': 'plural Startplätze (= Startplatz)'}
- `ca0c1d3338ff`: {'glossary': "compound 'Gleitschirmtests'"}
- `ca36406598fa`: {'glossary': 'UP Paragliders is a brand name'}
- `cc1fd331ab1f`: {'glossary': "'paragliding harness' is adjectival use; 'Gleitschirm-Gurtzeug' is correct"}
- `cdd531df5ad2`: {'glossary': "'paragliding tour' = Gleitschirmtour, the natural compound (the noun is Gleitschirm-)"}
- `cdda5c8a47ab`: {'glossary': "compound 'Gleitschirm-Podcast'"}
- `ce00db7e7a69`: {'glossary': "'launching' and 'landing' are verbs here (Starten, Landen)"}
- `d0d0d809a657`: {'glossary': 'wildlife reserve, not the reserve parachute', 'country': "Mount Kenya is the mountain's name"}
- `d197ab3d71cf`: {'glossary': '"Paragliding\'s" refers to the sport; "des Gleitschirmsports" is the right sense'}
- `d21c08038c3e`: {'glossary': "adjectival use; 'Gleitschirm-Wissensdatenbank' is the natural compound"}
- `d4bc3ff80db8`: {'glossary': "compound 'Gleitschirm-Podcast'"}
- `d4fc137f67e6`: {'glossary': "compound 'Gleitschirmwettbewerbe'"}
- `e0a2154e1a12`: {'glossary': "'by paragliding' in a list of means of travel: 'mit Gleitschirm' is the natural form"}
- `e26d5e2e283c`: {'glossary': "'paragliding' is used as an adjective here; 'Gleitschirmtour' is the natural German compound"}
- `e3c9c301dbb1`: {'glossary': 'paragliding governance means the governance of the sport; "Führung des Gleitschirmsports" is the right sense'}
- `e6b4344cd46b`: {'glossary': 'paragliding is an adjective here (paragliding tour); "Gleitschirmtour" matches the live labels'}
- `e6f0ac20d465`: {'glossary': "'paragliding tour' compounds as Gleitschirmtour with the glossary word Gleitschirm"}
- `e75e05e831f0`: {'glossary': 'paragliding is an adjective here (paragliding testing); "Gleitschirmtests" is correct'}
- `e8af51441d15`: {'glossary': 'Niviuk Paragliders is a brand name'}
- `e9cc0a548895`: {'glossary': "'thermal layers' = warm clothing, not Thermik"}
- `ed9599bf56de`: {'glossary': "adjectival use; 'Gleitschirm-Wissensdatenbank' is the natural compound"}
- `eef1e86bf482`: {'glossary': 'UP Paragliders is a brand name and stays as written'}
- `f06a1443bd8f`: {'glossary': "'competition paragliding' is rendered as 'Wettbewerbsfliegen mit dem Gleitschirm', the natural German form"}
- `f1a1b5753fbb`: {'glossary': "adjectival use ('paragliding pilots'); 'Gleitschirmpiloten' is the natural compound"}
- `f26d7c4f1911`: {'glossary': "'paragliding spots' is adjectival use; 'Gleitschirmspots' is the natural compound"}
- `f6d51b3dad5c`: {'country': "the adjective 'australischen' is used, which is correct here"}
- `fed4ef5c9aa3`: {'glossary': "'on the brakes' is 'angebremst' (the verb form of Bremse), 'hands up' 'ungebremst', as German pilots say it"}
- `ff01c56bbd91`: {'glossary': "adjectival use ('paragliding trip'); 'Gleitschirmreise' is the natural compound"}
- `ffe9225e3619`: {'glossary': '"Glide" is the verb (to glide over), not glide ratio; "Gleite" is the right sense'}

## Français (fr)

| | segments |
|---|---|
| ok | 2823 |

Glossary: 39 of 42 terms sourced for fr.
- `fr/index.html`: all facts checked
- `fr/enquire.html`: all facts checked
- `fr/destinations/panchgani.html`: all facts checked
- `fr/destinations/kenya.html`: all facts checked
- `fr/destinations/india.html`: all facts checked
- `fr/expeditions.html`: all facts checked
- `fr/about.html`: all facts checked
- `fr/mission.html`: all facts checked
- `fr/podcast.html`: all facts checked
- `fr/knowledge-base.html`: all facts checked
- `fr/media.html`: all facts checked
- `fr/partners.html`: all facts checked
- `fr/library.html`: all facts checked
- `fr/record-attempt.html`: all facts checked
- `fr/tags.html`: all facts checked
- `fr/sitemap.html`: all facts checked
- `fr/corrections.html`: all facts checked
- `fr/book.html`: all facts checked
- `fr/fly-options.html`: all facts checked
- `fr/destinations/norway.html`: all facts checked
- `fr/srs-2027-calendar.html`: all facts checked
- `fr/media-coupe-icare-2026.html`: all facts checked
- `fr/media-pwc-pegalajar-2026.html`: all facts checked
- `fr/media-srs-bassano-2026.html`: all facts checked
- `fr/media-srs-piedrahita-2026.html`: all facts checked
- `fr/media-srs-tapalpa-2026.html`: all facts checked

Waived checks (each with its reason):
- `0629d788085f`: {'glossary': '"collapses" in general (all kinds), so "fermetures", not only asymmetric ones'}
- `0b1694751e73`: {'glossary': '"reserve" = nature reserve (réserve), not the reserve parachute'}
- `0e3ddfb7d306`: {'glossary': "pilot's seat = la sellette, the natural French"}
- `0ef2bb333f77`: {'glossary': "« From the pilot's seat » is live as « Vu de la sellette »; the pilot is implied by the seat, so nothing is lost"}
- `19fca24bd818`: {'left in English': "Torsten Siegel is a person's name and CCC is a glider class"}
- `1b02d68f0236`: {'glossary': "'cerclage' is Swiss FSVL exam wording; a French pilot says 'aisance en thermique' (or 'enrouler') for thermalling comfort"}
- `1b42d1673f56`: {'glossary': '"Glide" is a verb (to glide over), rendered "Planez", not the glide ratio "finesse"'}
- `1cac851f6415`: {'country': "Archaeological Survey of India is an organisation's own name"}
- `1efafb0dded6`: {'glossary': 'UP Paragliders is a brand name and stays as written'}
- `2106eab844f2`: {'glossary': '"thermal" is a verb here (to thermal). French pilots say "enrouler", not the noun "thermique".'}
- `24531470e4eb`: {'glossary': 'launch is a verb here (décollez)'}
- `2884ef0e4830`: {'country': "India is in the organisation's name (Aero Club of India); Inde is used too"}
- `2a21f3066ab7`: {'left in English': 'Daily Highlights is the name of the video series'}
- `3214f25f5d92`: {'left in English': "BGD Edition is part of the competition's name"}
- `36b5c5b62ce6`: {'glossary': 'a paraglider here is the pilot (parapentiste), not the wing'}
- `381b4d1817aa`: {'glossary': 'Ozone Paragliders is a brand name and stays as written'}
- `3c8fe692d32a`: {'glossary': "verb form: pilots say 'enrouler (un thermique)'; 'cerclage' is a noun"}
- `3fb9cfa09fc4`: {'left in English': "BGD Edition is part of the competition's name"}
- `44f7b74d06cb`: {'glossary': "'Paragliding' here is inside the organisation's own name, Paragliding Association of India, which stays as written", 'country': "'India' is inside the organisation's own name (Paragliding Association of India); names stay"}
- `4a2cce3715d0`: {'left in English': "Death Blade is a glider's nickname and parakites is the term pilots use"}
- `4aebe8c22a53`: {'glossary': 'UP Paragliders is a brand name and stays as written'}
- `4c12fe5e78a1`: {'glossary': "pilot's seat = la sellette, the natural French"}
- `51392133208b`: {'left in English': "Torsten Siegel is a person's name and CCC is a glider class"}
- `53516dd2351d`: {'glossary': '"thermal layers" = warm clothing (vêtements chauds), not thermals'}
- `5524bb564250`: {'glossary': 'launch is a verb here (décoller)'}
- `646bfbae0989`: {'glossary': '"goals" here means personal objectives, not a competition goal ("but").'}
- `665eaf727dea`: {'glossary': '"Paragliding Association of Kenya" is an organisation\'s own name, kept as written'}
- `69f2bb995b97`: {'glossary': "thermalling: French pilots say 'enrouler', not 'cerclage'"}
- `6a6973244378`: {'glossary': "'landing' is not in this sentence's sense; 'field' = terrain"}
- `6efb3fcbfd18`: {'glossary': '« launches » here means product launches, not a take-off site'}
- `75817679eaf9`: {'glossary': 'Ozone Paragliders is a brand name and stays as written'}
- `772a7ddcb0fb`: {'glossary': "'finesse' is the glide ratio; here 'a long glide' is the flight itself, which French pilots call 'un long plané'"}
- `7d5d1f160e27`: {'glossary': 'launch is a verb here (décoller)'}
- `7f2b3b82be0f`: {'left in English': "Skywalk and Edition are part of the competition's name"}
- `8328b9cb9aab`: {'glossary': '"reserve" = nature reserve (réserve), not the reserve parachute'}
- `8343df5ca381`: {'glossary': '#paragliding is a hashtag in the original post and stays as written'}
- `87adc7be1e31`: {'glossary': "thermalling: French pilots say 'enrouler', not 'cerclage'"}
- `8eb7fbc28c79`: {'glossary': '"glide" here is the gliding flight (a long transition), not the glide ratio "finesse"'}
- `9d623a450c42`: {'glossary': 'plural: huit journées de vol'}
- `9fbc706c7dd6`: {'glossary': 'The question is about any collapse, not only asymmetric ones. "Fermer" is the standard pilot verb.'}
- `a308af52f4c1`: {'glossary': 'AirDesign Paragliders is a brand name and stays as written'}
- `aae454b44918`: {'glossary': 'launch is a verb here (décoller)'}
- `b752f8a67f2d`: {'left in English': "Skywalk and Edition are part of the competition's name"}
- `bc76b28a944b`: {'left in English': "PWC Super Final is the event's name"}
- `ca36406598fa`: {'glossary': 'UP Paragliders is a brand name and stays as written'}
- `ce00db7e7a69`: {'glossary': 'landing is a verb here (atterrir), thermalling = enrouler as French pilots say'}
- `d0d0d809a657`: {'glossary': '"reserve" = nature reserve (réserve), not the reserve parachute'}
- `d5a948e7f2dd`: {'glossary': 'The topic covers every kind of collapse (asymmetric and frontal), so the general "Fermetures" is correct.'}
- `e82e9efb6854`: {'glossary': '"how a race is scored" means how the points and ranking work ("classement"), not a task being validated.'}
- `e8af51441d15`: {'glossary': 'Niviuk Paragliders is a brand name and stays as written'}
- `e9cc0a548895`: {'glossary': 'thermal layers = warm clothing, not a thermal'}
- `ee76ac54f270`: {'left in English': "a person's name (Dr Matt Wilkes); 'Dr' is also the French abbreviation"}
- `eef1e86bf482`: {'glossary': 'UP Paragliders is a brand name and stays as written'}
- `f97cac34c16c`: {'glossary': '"thermal" is a verb here (to thermal). French pilots say "enrouler", not the noun "thermique".'}
- `ffe9225e3619`: {'glossary': '« glide » is the verb « to glide over », not the glide ratio (finesse)'}

## Español (es)

| | segments |
|---|---|
| ok | 2823 |

Glossary: 39 of 42 terms sourced for es.
- `es/index.html`: all facts checked
- `es/enquire.html`: all facts checked
- `es/destinations/panchgani.html`: all facts checked
- `es/destinations/kenya.html`: all facts checked
- `es/destinations/india.html`: all facts checked
- `es/expeditions.html`: all facts checked
- `es/about.html`: all facts checked
- `es/mission.html`: all facts checked
- `es/podcast.html`: all facts checked
- `es/knowledge-base.html`: all facts checked
- `es/media.html`: all facts checked
- `es/partners.html`: all facts checked
- `es/library.html`: all facts checked
- `es/record-attempt.html`: all facts checked
- `es/tags.html`: all facts checked
- `es/sitemap.html`: all facts checked
- `es/corrections.html`: all facts checked
- `es/book.html`: all facts checked
- `es/fly-options.html`: all facts checked
- `es/destinations/norway.html`: all facts checked
- `es/srs-2027-calendar.html`: all facts checked
- `es/media-coupe-icare-2026.html`: all facts checked
- `es/media-pwc-pegalajar-2026.html`: all facts checked
- `es/media-srs-bassano-2026.html`: all facts checked
- `es/media-srs-piedrahita-2026.html`: all facts checked
- `es/media-srs-tapalpa-2026.html`: all facts checked

Waived checks (each with its reason):
- `0362adf0c889`: {'left in English': 'Swahili tagline, kept as written (owner)', 'country': "Swahili tagline: 'Kenya' is Swahili here"}
- `0629d788085f`: {'glossary': "plain 'collapses' = plegadas (not only asymmetric)"}
- `0b1694751e73`: {'glossary': 'wildlife reserve, not the reserve parachute'}
- `0c41a78fa973`: {'glossary': "'competiciones' is the plural of competición"}
- `16bfd014a905`: {'glossary': "'competiciones' is the plural of competición"}
- `1b42d1673f56`: {'glossary': "'glide' as a verb = planea, not the noun planeo"}
- `1b831a442c4f`: {'glossary': "'Competiciones' is the plural of the glossary term 'competición'"}
- `1efafb0dded6`: {'glossary': 'UP Paragliders is a brand name'}
- `24531470e4eb`: {'glossary': "'launch' is a verb here (itinerary in tú verbs): 'despegas', not the noun 'despegue'"}
- `2a21f3066ab7`: {'left in English': "'Daily Highlights' is the name of the PWC's video series"}
- `3214f25f5d92`: {'left in English': "'BGD Edition' is part of the competition name"}
- `3233854f9158`: {'glossary': "'Competiciones' is the plural of the glossary term 'competición'"}
- `32bf8d10f217`: {'glossary': "'arneses' is the plural of the glossary term 'arnés'"}
- `35c2a02cd4d0`: {'left in English': 'country, a place name and Himalaya read the same in Spanish; coordinates are locked'}
- `381b4d1817aa`: {'glossary': 'Ozone Paragliders is a company name and stays as written'}
- `3fb9cfa09fc4`: {'left in English': "'BGD Edition' is part of the competition name"}
- `44b5c64da826`: {'glossary': "'competiciones' is the plural of the glossary term competición (the check does not match the accentless plural)"}
- `44f7b74d06cb`: {'glossary': "'Paragliding' is inside an organisation's own name (Paragliding Association of India), which stays as written"}
- `4a2cce3715d0`: {'left in English': "'Death Blade' is a glider's nickname, and 'parakites' is the term pilots use"}
- `4aebe8c22a53`: {'glossary': 'UP Paragliders is a company name and stays as written'}
- `5c0b30066a1a`: {'glossary': 'plural of arnés'}
- `60c867bf0c80`: {'glossary': "'Competiciones' is the plural of competición (category name)"}
- `646bfbae0989`: {'glossary': "'goals' here means personal objectives, not a competition goal line; 'objetivos' is correct"}
- `665eaf727dea`: {'country': "Paragliding Association of Kenya is an organisation's own name, kept in English", 'glossary': "'Paragliding' only inside that organisation's English name"}
- `6efb3fcbfd18`: {'glossary': "'launches' here means product launches, not take-off; 'arneses' is the plural of arnés"}
- `6ffa0f054227`: {'glossary': "subject of 'cancelled' is a day (masculine), so 'se canceló'; 'scored tasks' = 'mangas puntuadas', the RFAE root in adjective form"}
- `75817679eaf9`: {'glossary': 'Ozone Paragliders is a company name and stays as written'}
- `767cb3ba9af1`: {'glossary': "'competiciones' is the plural of the glossary term 'competición'"}
- `7f2b3b82be0f`: {'left in English': "'Skywalk {2} Edition' is part of the competition name (SRS - Skywalk Bassano Edition)"}
- `8328b9cb9aab`: {'glossary': 'wildlife reserve, not the reserve parachute'}
- `8343df5ca381`: {'glossary': 'hashtag, kept as written'}
- `87adc7be1e31`: {'glossary': "'thermalling' rendered as the verb 'centrando ... una térmica'; the glossary noun form 'centrar' would be forced"}
- `8d5959f220c4`: {'glossary': "'scored' as a participle: 'tracklogs ... puntuados', 'ruta puntuada'; the noun 'puntuación' would be forced"}
- `9fbc706c7dd6`: {'glossary': "the English means any collapse, not only an asymmetric one; 'plegada' keeps the general sense"}
- `a2fe7ccd56ee`: {'glossary': "'arneses' is the plural of the glossary term arnés"}
- `a308af52f4c1`: {'glossary': 'AirDesign Paragliders is a company name and stays as written'}
- `a3384368bd70`: {'glossary': "the subject is a day (masculine), so 'se canceló' is correct; 'cancelada' would be the wrong gender"}
- `a3f6f4e6540b`: {'glossary': "'competiciones' is the plural of competición"}
- `a725b4ff1d1b`: {'glossary': "'Competiciones' is the plural of the glossary term 'competición'"}
- `b752f8a67f2d`: {'left in English': "'Skywalk {2} Edition' is part of the competition name"}
- `bc7aa9e7bff8`: {'glossary': 'plural of arnés'}
- `c036a4d4a0a9`: {'glossary': 'plural of competición'}
- `c6fc47a975d2`: {'glossary': "'scored' = puntuados/puntuada, the adjective, not the noun puntuación"}
- `ca36406598fa`: {'glossary': 'UP Paragliders is a company name and stays as written'}
- `ce00db7e7a69`: {'glossary': "'landing' is a verb here ('landing on your own'): 'aterrizar', not the noun 'campo de aterrizaje'"}
- `d0d0d809a657`: {'glossary': 'wildlife reserve, not the reserve parachute'}
- `d1ba8251e8a5`: {'glossary': "'competiciones' is the plural of the glossary term 'competición'"}
- `d21c08038c3e`: {'glossary': "'competiciones' is the plural of the glossary term 'competición'"}
- `d4fc137f67e6`: {'glossary': "'competiciones' is the plural of competición"}
- `d5a948e7f2dd`: {'glossary': "the English means collapses in general (frontal and asymmetric); 'plegada asimétrica' would narrow the meaning"}
- `db98a68af503`: {'glossary': 'plural of competición'}
- `e3ef67ba7be0`: {'glossary': "'scored' here is a participle agreeing with mangas: 'puntuadas' is the correct inflected form of the term"}
- `e45e18b8b5da`: {'glossary': "'scored' is a participle here; 'mangas puntuadas' is the RFAE root (puntuación) in adjective form"}
- `e82e9efb6854`: {'glossary': "'scored' is a verb here (how a race is scored); 'se puntúa' is the correct verb form of 'puntuación'"}
- `e8af51441d15`: {'glossary': 'Niviuk Paragliders is a company name and stays as written'}
- `eef1e86bf482`: {'glossary': 'UP Paragliders is a brand name'}
- `fed4ef5c9aa3`: {'glossary': "'on the brakes' rendered with the verb frenando, the same sense as frenos"}
- `ffe9225e3619`: {'glossary': "verb 'planear', the same sense as planeo"}
- `fff0880b7762`: {'glossary': 'plural of arnés'}

## 简体中文 (zh)

| | segments |
|---|---|
| ok | 2823 |

Glossary: 29 of 42 terms sourced for zh.
- `zh/index.html`: all facts checked
- `zh/enquire.html`: all facts checked
- `zh/destinations/panchgani.html`: all facts checked
- `zh/destinations/kenya.html`: all facts checked
- `zh/destinations/india.html`: all facts checked
- `zh/expeditions.html`: all facts checked
- `zh/about.html`: all facts checked
- `zh/mission.html`: all facts checked
- `zh/podcast.html`: all facts checked
- `zh/knowledge-base.html`: all facts checked
- `zh/media.html`: all facts checked
- `zh/partners.html`: all facts checked
- `zh/library.html`: all facts checked
- `zh/record-attempt.html`: all facts checked
- `zh/tags.html`: all facts checked
- `zh/sitemap.html`: all facts checked
- `zh/corrections.html`: all facts checked
- `zh/book.html`: all facts checked
- `zh/fly-options.html`: all facts checked
- `zh/destinations/norway.html`: all facts checked
- `zh/srs-2027-calendar.html`: all facts checked
- `zh/media-coupe-icare-2026.html`: all facts checked
- `zh/media-pwc-pegalajar-2026.html`: all facts checked
- `zh/media-srs-bassano-2026.html`: all facts checked
- `zh/media-srs-piedrahita-2026.html`: all facts checked
- `zh/media-srs-tapalpa-2026.html`: all facts checked

Waived checks (each with its reason):
- `02d73a1b7b7b`: {'glossary': 'modifier use: 滑翔伞飞行 is the natural compound'}
- `0362adf0c889`: {'country': 'Swahili tagline, kept in Swahili on purpose (translated in the next line)'}
- `0b1694751e73`: {'glossary': 'a nature reserve, not the reserve parachute'}
- `0be75ee8bfbc`: {'glossary': "'pilot' appears only in 'test pilots', whose standard term is 试飞员"}
- `0c41a78fa973`: {'glossary': 'modifier use: 滑翔伞比赛 is the natural compound'}
- `0c4a8dacf594`: {'glossary': "'pilot' appears only in 'test pilots', whose standard term is 试飞员"}
- `0ce89af0d5cb`: {'glossary': 'weather briefing for a tour group, not a competition task briefing'}
- `13a82e78b830`: {'glossary': "glossary 'landing' (降落场) is the landing field; here it is the act of landing (降落), not a field"}
- `155a4e859074`: {'glossary': 'modifier use: 滑翔伞生存指南 is the natural compound'}
- `158488221f07`: {'glossary': "verb 'launches' = takes off (起飞), not the launch site"}
- `16bfd014a905`: {'glossary': 'modifier use: 滑翔伞比赛 is the natural compound'}
- `17d8aa968e19`: {'glossary': "here 'paragliding' is a means of travel (靠滑翔伞), so 滑翔伞运动 would be unnatural"}
- `1875aaea3300`: {'glossary': "glossary 'paragliding' (滑翔伞运动) is the sport as a noun; here it is an attributive or a verb, where Chinese pilots say 滑翔伞 / 飞滑翔伞, and 滑翔伞运动 would read stiffly"}
- `1b78c77fd8ae`: {'glossary': "'滑翔伞之旅' matches the live label '{1} Paragliding Tour' (滑翔伞之旅)"}
- `1efafb0dded6`: {'glossary': 'UP Paragliders is a brand name and stays as written'}
- `214967fa15a2`: {'glossary': "'when paragliding' is a verb phrase, rendered 飞滑翔伞时"}
- `224b543ea12b`: {'glossary': "glossary 'landing' (降落场) is the landing field; here English means the act or a spot of landing (降落), not a designated field; 'top landing' has no sourced term, 山顶降落 is the usual phrase"}
- `24531470e4eb`: {'glossary': "glossary 'launch' (起飞场) is the take-off place; here 'launch' is the verb, 起飞"}
- `2884ef0e4830`: {'glossary': "glossary 'paragliding' (滑翔伞运动) is the sport as a noun; here it is attributive, where Chinese pilots say 滑翔伞 and 滑翔伞运动 reads stiffly (same waiver as the live pages)"}
- `29e7b254539a`: {'glossary': 'modifier use; 滑翔伞之旅 matches live labels ({1}滑翔伞之旅)'}
- `31ba42d6c570`: {'glossary': "glossary 'landing' (降落场) is the landing field; here it is the act of landing (降落), not a field"}
- `338a858af52f`: {'glossary': 'modifier use: 滑翔伞精通之道 is the natural compound'}
- `34a2dd009d1d`: {'glossary': "glossary 'landing' (降落场) is the landing field; here it is the act of landing (降落), not a field"}
- `34adb5fa1de1`: {'glossary': "glossary 'paragliding' (滑翔伞运动) is the sport as a noun; here it is an attributive or a verb, where Chinese pilots say 滑翔伞 / 飞滑翔伞, and 滑翔伞运动 would read stiffly"}
- `3541dda20bdc`: {'glossary': "'paragliding' modifies 'technology' (滑翔伞新技术)"}
- `3762c26f6987`: {'glossary': "'all things paragliding' is rendered 滑翔伞的方方面面; the sport is already named as 这项运动 in the same sentence"}
- `381b4d1817aa`: {'glossary': 'Ozone Paragliders is a brand name and stays as written'}
- `3c8fe692d32a`: {'glossary': 'modifier use: 滑翔伞教程 is the natural compound'}
- `3dab97121c8d`: {'glossary': 'modifier use: 滑翔伞个人拍摄项目 is the natural compound'}
- `41d21aad9a45`: {'glossary': 'modifier use: 滑翔伞生理学 is the natural compound'}
- `44b5c64da826`: {'glossary': "'paragliding' modifies 'competitions' (滑翔伞比赛)"}
- `44ce8c5b2fc2`: {'glossary': "glossary 'paragliding' (滑翔伞运动) is the sport as a noun; here it is an attributive or a verb, where Chinese pilots say 滑翔伞 / 飞滑翔伞, and 滑翔伞运动 would read stiffly"}
- `44f7b74d06cb`: {'glossary': "'paragliding' only inside the organisation's own name (Paragliding Association of India), rendered 印度滑翔伞协会 with the English name kept"}
- `474dae0931b8`: {'glossary': "'滑翔伞安全' is the natural collocation for flying safety; 滑翔伞运动安全 adds nothing"}
- `48fdd02f31df`: {'left in English': 'brand line Touch The Sky With Glory, kept English by the owner'}
- `4a80dd8ea82b`: {'glossary': "'paragliding' modifies 'interviews' (滑翔伞深度长访谈), and 'pilot' appears only in 'test pilots' (试飞员)"}
- `4aebe8c22a53`: {'glossary': 'UP Paragliders is a brand name and stays as written'}
- `4c04b97c15fd`: {'glossary': "glossary 'paragliding' (滑翔伞运动) is the sport as a noun; here it is attributive, where Chinese pilots say 滑翔伞 and 滑翔伞运动 reads stiffly (same waiver as the live pages)"}
- `4ca9685eab65`: {'glossary': "glossary 'landing' (降落场) is the landing field; here English means the act or a spot of landing (降落), not a designated field"}
- `4e13c92b65e9`: {'glossary': 'modifier use: 滑翔伞安全 is the natural compound'}
- `4f92399173a2`: {'glossary': "'a career in paragliding' is rendered 以滑翔伞为职业, natural phrasing"}
- `52ef4185cdf4`: {'glossary': "glossary 'paragliding' (滑翔伞运动) is the sport as a noun; here it is attributive, where Chinese pilots say 滑翔伞 and 滑翔伞运动 reads stiffly (same waiver as the live pages)"}
- `53516dd2351d`: {'glossary': 'thermal layers = warm clothing, not a thermal'}
- `55164c965abe`: {'glossary': "'paragliding' modifies 'knowledge base' (滑翔伞知识库)"}
- `5524bb564250`: {'glossary': "glossary 'launch' (起飞场) is the take-off place; here 'launch' is the verb, 起飞"}
- `55e7dba923ab`: {'glossary': "'test pilot' is 试飞员, the standard term; 测试飞行员 would be unnatural"}
- `60fae00e10b6`: {'glossary': 'modifier use: 滑翔伞比赛 is the natural compound'}
- `62f76fa49bf9`: {'glossary': "'paragliding' modifies 'knowledge base' (滑翔伞知识库)"}
- `638aaa2ae7ed`: {'glossary': "'pilot' only inside 'test pilots', which is 试飞员"}
- `646bfbae0989`: {'glossary': "'goals' here means personal aims (目标), not a competition goal (终点)"}
- `665eaf727dea`: {'country': "Kenya is inside the organisation's own name, kept as written", 'glossary': "paragliding is inside the organisation's own name, kept as written"}
- `6efb3fcbfd18`: {'glossary': "'launches' here means product launches (发布), not a take-off site"}
- `75817679eaf9`: {'glossary': 'Ozone Paragliders is a brand name and stays as written'}
- `767cb3ba9af1`: {'glossary': "'paragliding' modifies 'competitions' (滑翔伞比赛)"}
- `7c5bdfd328b4`: {'left in English': 'competition name'}
- `7d0ba7c4bf4f`: {'glossary': 'modifier use: 滑翔伞特立独行者 is the natural compound'}
- `7d5d1f160e27`: {'glossary': "glossary 'launch' (起飞场) is the take-off place; here 'launch' is the verb, 起飞"}
- `7f1331e59297`: {'glossary': '围绕滑翔伞构建生活 is natural; 滑翔伞 here stands for the sport colloquially'}
- `7f23792f159a`: {'glossary': "'滑翔伞之旅' matches the live label '{1} Paragliding Tour' (滑翔伞之旅)"}
- `7fdf4742dcd5`: {'glossary': "glossary 'paragliding' (滑翔伞运动) is the sport as a noun; here it is attributive, where Chinese pilots say 滑翔伞 and 滑翔伞运动 reads stiffly (same waiver as the live pages)"}
- `80da347bf9f0`: {'glossary': "'Paragliding Reviews' means reviews of gear; 滑翔伞评测 is the natural term, and 滑翔伞运动评测 would be wrong"}
- `815892fac69e`: {'glossary': "'for paragliding' qualifies the forecast (滑翔伞飞行的天气预报)"}
- `8328b9cb9aab`: {'glossary': 'a nature reserve, not the reserve parachute'}
- `8343df5ca381`: {'glossary': '#paragliding is a hashtag and stays as written'}
- `836c2c3d45a1`: {'left in English': 'competition name'}
- `83c0f15562ca`: {'glossary': 'modifier use: 滑翔伞速度世界纪录 is the natural compound'}
- `89de806b9ceb`: {'glossary': "'paragliding' modifies 'question' (滑翔伞的问题)"}
- `90e414476b26`: {'glossary': "'paragliding' modifies 'mastery' in an episode title; 滑翔伞精进之道 is natural"}
- `97fe30b98737`: {'glossary': "glossary 'paragliding' (滑翔伞运动) is the sport as a noun; here it is an attributive or a verb, where Chinese pilots say 滑翔伞 / 飞滑翔伞, and 滑翔伞运动 would read stiffly"}
- `9c4a33022cd7`: {'glossary': "'paragliding' modifies 'tandem flight'; 双人滑翔伞飞行 is the natural term, 滑翔伞运动 would be wrong here"}
- `9ded765204d4`: {'glossary': "'Paragliding's' is used in a truncated title; 滑翔伞界 (the paragliding world) is the right sense"}
- `9f836a86e5dc`: {'left in English': 'competition name'}
- `9fca955512fa`: {'glossary': "spoken quote, 'paragliding pilot' as a plain phrase, not the sport's name"}
- `a232866143be`: {'glossary': "glossary 'paragliding' (滑翔伞运动) is the sport as a noun; here it is attributive, where Chinese pilots say 滑翔伞 and 滑翔伞运动 reads stiffly (same waiver as the live pages)"}
- `a308af52f4c1`: {'glossary': 'AirDesign Paragliders is a brand name and stays as written'}
- `a54b12c19822`: {'glossary': 'modifier use: 滑翔伞评测 is the natural compound'}
- `a6e70d28f40c`: {'glossary': "'in paragliding' is rendered 滑翔伞中, natural phrasing in a short question"}
- `aae454b44918`: {'glossary': "glossary 'launch' (起飞场) is the take-off place; here 'launch' is the verb, 起飞"}
- `ab25fcd650c9`: {'glossary': "glossary 'paragliding' (滑翔伞运动) is the sport as a noun; here it is an attributive or a verb, where Chinese pilots say 滑翔伞 / 飞滑翔伞, and 滑翔伞运动 would read stiffly"}
- `ab9e2621795e`: {'glossary': 'verb use: 飞滑翔伞 is what pilots say, matching live labels (在{2}台地飞滑翔伞)'}
- `ae4ecfae4614`: {'left in English': 'local place name'}
- `b516f1c72e7c`: {'glossary': "glossary 'landing' (降落场) is the landing field; here English means the act or a spot of landing (降落), not a designated field; 'top landing' has no sourced term, 山顶降落 is the usual phrase"}
- `b6372ea590b5`: {'glossary': 'the act of landing (a protocol), not a landing field'}
- `b69de15da92b`: {'glossary': "'滑翔伞生存指南' is the natural title wording; 滑翔伞运动生存指南 would be clumsy"}
- `bd8b6779fec9`: {'glossary': 'modifier use: 滑翔伞界 (the paragliding world) is the natural term'}
- `c699c3ac3ee8`: {'glossary': "glossary 'landing' (降落场) is the landing field; here English means the act or a spot of landing (降落), not a designated field"}
- `ca0c1d3338ff`: {'glossary': 'modifier use: 滑翔伞测试 is the natural compound'}
- `ca36406598fa`: {'glossary': 'UP Paragliders is a brand name and stays as written'}
- `cc1fd331ab1f`: {'glossary': "'paragliding' modifies 'harness' (滑翔伞座袋), an equipment term, not the sport"}
- `cdd531df5ad2`: {'glossary': "glossary 'paragliding' (滑翔伞运动) is the sport as a noun; here it is attributive, where Chinese pilots say 滑翔伞 and 滑翔伞运动 reads stiffly (same waiver as the live pages)"}
- `cdda5c8a47ab`: {'glossary': 'modifier use: 滑翔伞播客 is the natural compound'}
- `cdeb72add0c4`: {'glossary': "'ins and outs of paragliding' is rendered 滑翔伞的门道, natural usage; the sport is named separately as 这项运动"}
- `ce00db7e7a69`: {'glossary': "'launching' and 'landing' are verbs here (起飞, 降落), not the take-off place or landing field"}
- `d0d0d809a657`: {'glossary': 'a nature reserve, not the reserve parachute'}
- `d197ab3d71cf`: {'glossary': "'滑翔伞特立独行者' (mavericks of the sport) is natural here; 滑翔伞运动 would be clumsy"}
- `d21c08038c3e`: {'glossary': "'paragliding' modifies 'knowledge base' (滑翔伞知识库)"}
- `d4bc3ff80db8`: {'glossary': 'modifier use: 滑翔伞播客 is the natural compound'}
- `d4fc137f67e6`: {'glossary': 'modifier use: 滑翔伞比赛 is the natural compound'}
- `d6281e1cc281`: {'left in English': 'competition name'}
- `d7f92ec81691`: {'glossary': 'modifier use: 滑翔伞安全 is the natural compound'}
- `e0a2154e1a12`: {'glossary': "here 'paragliding' is a means of travel (靠滑翔伞), so 滑翔伞运动 would be unnatural"}
- `e26d5e2e283c`: {'glossary': "'paragliding' is a modifier of 'tour' here; 滑翔伞之旅 matches the live label '{1} Paragliding Tour' (滑翔伞之旅)"}
- `e6b4344cd46b`: {'glossary': "'滑翔伞向导之旅' follows the site's 滑翔伞之旅 wording for tours"}
- `e6f0ac20d465`: {'glossary': "glossary 'paragliding' (滑翔伞运动) is the sport as a noun; here it is an attributive or a verb, where Chinese pilots say 滑翔伞 / 飞滑翔伞, and 滑翔伞运动 would read stiffly"}
- `e70a63b7a5bc`: {'left in English': 'competition name'}
- `e75e05e831f0`: {'glossary': "'Paragliding Testing' means testing of gliders, so 滑翔伞测试 is the right sense"}
- `e8af51441d15`: {'glossary': 'Niviuk Paragliders is a brand name and stays as written'}
- `e9cc0a548895`: {'glossary': "'thermal layers' is warm clothing, not a thermal of rising air"}
- `ed9599bf56de`: {'glossary': "'paragliding' modifies 'knowledge base' (滑翔伞知识库), a title, not the sport as a noun"}
- `eef1e86bf482`: {'glossary': 'UP Paragliders is a brand name and stays as written'}
- `f06a1443bd8f`: {'glossary': "'paragliding' modifies 'competition' here (滑翔伞比赛)"}
- `f19afb9039bc`: {'left in English': 'local place name'}
- `f1a1b5753fbb`: {'glossary': "'paragliding' modifies 'pilots' (滑翔伞飞行员)"}
- `f1c7151aa419`: {'glossary': "glossary 'landing' (降落场) is the landing field; here English means the act or a spot of landing (降落), not a designated field"}
- `f267b994a707`: {'glossary': "glossary 'paragliding' (滑翔伞运动) is the sport as a noun; here it is attributive, where Chinese pilots say 滑翔伞 and 滑翔伞运动 reads stiffly (same waiver as the live pages)"}
- `f26d7c4f1911`: {'glossary': "'paragliding' modifies 'spots' (滑翔伞飞行地); 滑翔伞运动 does not fit as a modifier"}
- `f6a7d9a32ab7`: {'glossary': 'the act of landing (a protocol), not a landing field'}
- `ff01c56bbd91`: {'glossary': "'paragliding trip' is rendered with the verb phrase 飞滑翔伞, as pilots say it"}

