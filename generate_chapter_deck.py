#!/usr/bin/env python3
"""
Build individual episode pages in the agreed "Chapter Deck" format.

Inputs
------
transcripts/<slug>.vtt   WebVTT from Whisper, with [SPEAKER_NN] diarisation tags.
episode-meta.json        One entry per episode: title, guest, dates, chapters, etc.
library-data.js          Reused for the series each episode belongs to.

Output
------
episodes/<slug>.html     Uses episodes/episode.css. That file was lifted verbatim
                         from prototypes/episode-page-chapter-deck-FINAL.html,
                         which was deleted on 2026-09-11 along with the rest of
                         prototypes/ (six unaudited, crawlable orphan pages).
                         episode.css is now the single source for this design;
                         the old prototype is in git history before that commit.

Chapters
--------
Chapter titles come from the episode's own show notes (the bullet list the host
already writes for every episode). Each chapter carries a `cue`: a short phrase
spoken in the episode. The generator finds that phrase in the transcript and
takes its timestamp, so the timings are real rather than estimated. A chapter can
instead carry an explicit `at` timestamp to override the search.

Run: python3 generate_chapter_deck.py [slug ...]
"""

import html
import json
import os
from urllib.parse import unquote
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import site_config as cfg

ROOT = os.path.dirname(os.path.abspath(__file__))

# Subtle pulse on clickable tags. Trialled on one page and rolled out site wide
# by the user on 2026-09-11, after being softened once.
#   set to "all"      -> every episode page
#   set to a set()    -> just those slugs
#   set to an empty set -> off everywhere, and the CSS becomes dead weight
# The styling lives in tags.css under .cd-tags.tag-pulse.
TAG_PULSE_ON = "all"

# Episode page redesign (site visual plan, Phase 3). Rolled out the same way as
# the tag pulse: one page first for review, then "all". The v2 look is purely
# additive CSS under .cd-v2 in episode.css, so switching back is a one-word edit.
V2_ON = "all"
TX = os.path.join(ROOT, "transcripts")
OUT = os.path.join(ROOT, "episodes")

CUE = re.compile(
    r"^(?P<s>\d{1,2}:\d{2}(?::\d{2})?[.,]\d{3})\s*-->\s*"
    r"(?P<e>\d{1,2}:\d{2}(?::\d{2})?[.,]\d{3})\s*(?P<rest>.*)$"
)
SPK = re.compile(r"^\[?SPEAKER[ _]?(?P<n>\d+)\]?\s*:\s*", re.I)
NOISE = re.compile(r"^\[.*(automatic caption|whisper|recognition error).*\]$", re.I)
# Autotekst writes its disclaimer INSIDE the first cue's text on 32 of the 52
# transcripts, so NOISE never matched it (NOISE only catches a cue that is
# nothing but the note) and it was being served mid sentence. It is a machine
# annotation, not speech, so it is stripped here and re-emitted once per page as
# a proper element by note_html(), which also covers the 20 files that never
# carried it and the transcripts sourced from Spotify.
NOTE_INLINE = re.compile(r"\[\s*Automatic captions[^\]]*\]\s*", re.I)


# ---------------------------------------------------------------- parsing

def secs(stamp):
    stamp = stamp.replace(",", ".")
    bits = [float(b) for b in stamp.split(":")]
    while len(bits) < 3:
        bits.insert(0, 0.0)
    return bits[0] * 3600 + bits[1] * 60 + bits[2]


def clock(s):
    s = int(s)
    h, m, sec = s // 3600, (s % 3600) // 60, s % 60
    return "%d:%02d:%02d" % (h, m, sec) if h else "%02d:%02d" % (m, sec)


def parse_vtt(path):
    """Return a list of {start, speaker, text} cues."""
    cues, pending = [], None
    for raw in open(path, encoding="utf-8"):
        line = raw.rstrip("\n")
        m = CUE.match(line.strip())
        if m:
            if pending:
                cues.append(pending)
            rest = m.group("rest").strip()
            spk = None
            sm = SPK.match(rest)
            if sm:
                spk = int(sm.group("n"))
                rest = rest[sm.end():]
            pending = {"start": secs(m.group("s")), "end": secs(m.group("e")),
                       "speaker": spk, "text": rest}
            continue
        if pending is None or not line.strip():
            continue
        if line.strip().upper() == "WEBVTT" or line.strip().isdigit():
            continue
        extra = line.strip()
        sm = SPK.match(extra)
        if sm:
            if pending["speaker"] is None:
                pending["speaker"] = int(sm.group("n"))
            extra = extra[sm.end():]
        pending["text"] = (pending["text"] + " " + extra).strip()
    if pending:
        cues.append(pending)
    for c in cues:
        c["text"] = NOTE_INLINE.sub("", c["text"]).strip()
    return [c for c in cues if c["text"] and not NOISE.match(c["text"])]


def paragraphs(cues, gap=2.5, max_words=110):
    """Merge cues into readable paragraphs, breaking on speaker change or a pause."""
    out, cur = [], None
    for c in cues:
        new = (
            cur is None
            or c["speaker"] != cur["speaker"]
            or c["start"] - cur["end"] > gap
            or len(cur["text"].split()) > max_words
        )
        if new:
            if cur:
                out.append(cur)
            cur = {"start": c["start"], "end": c["end"], "speaker": c["speaker"], "text": c["text"]}
        else:
            cur["text"] += " " + c["text"]
        cur["end"] = c.get("end", c["start"])
    if cur:
        out.append(cur)
    return out


# ---------------------------------------------------------------- chapters

def norm(t):
    return re.sub(r"[^a-z0-9 ]+", " ", t.lower()).strip()


def locate(cue_phrase, cues):
    """Find the timestamp where a phrase from the show notes is spoken."""
    want = norm(cue_phrase)
    if not want:
        return None
    words = want.split()
    joined, index = [], []
    for c in cues:
        for w in norm(c["text"]).split():
            joined.append(w)
            index.append(c["start"])
    best, at = 0.0, None
    for i in range(len(joined) - len(words) + 1):
        window = joined[i:i + len(words)]
        hit = sum(1 for a, b in zip(window, words) if a == b) / len(words)
        if hit > best:
            best, at = hit, index[i]
    return at if best >= 0.7 else None


def resolve_chapters(meta, cues):
    """Attach a real timestamp to every chapter. Returns (chapters, warnings)."""
    chapters, warn = [], []
    for n, ch in enumerate(meta.get("chapters", [])):
        at = None
        if ch.get("at"):
            at = secs(ch["at"] if ch["at"].count(":") >= 2 else "00:" + ch["at"])
        elif ch.get("cue"):
            at = locate(ch["cue"], cues)
            if at is None:
                warn.append("could not place chapter %r using cue %r" % (ch["title"], ch["cue"]))
        if at is None:
            at = 0.0 if n == 0 else None
        if at is None:
            continue
        chapters.append({"title": ch["title"], "at": at})
    chapters.sort(key=lambda c: c["at"])
    if chapters and chapters[0]["at"] > 1:
        chapters.insert(0, {"title": meta.get("opening", "Introduction"), "at": 0.0})
    return chapters, warn


# ---------------------------------------------------------------- rendering

def esc(t):
    return html.escape(str(t), quote=True)


def render_transcript(paras, chapters, speakers):
    """Group paragraphs under their chapter so the rail can scrollspy them.

    Block structure matches the agreed prototype exactly:
        <div class="cd-block" id="cN">
          <h2>Chapter title</h2>
          <p class="cd-block-time">MM:SS</p>
          <div class="cd-line">
            <span class="cd-ts">MM:SS</span>
            <p><span class="cd-spk">Name:</span> text</p>
          </div>
        </div>
    .cd-line is a two column grid, so both cells are always emitted.
    """
    blocks, out = [], []
    if not paras:
        return ('      <div class="cd-block"><p class="cd-line"><span class="cd-ts"></span>'
                '<p>A transcript for this episode has not been produced yet. '
                'The full conversation is in the player above.</p></p></div>')
    if not chapters:
        chapters = [{"title": "Transcript", "at": 0.0}]
    # The first chapter's boundary is clamped to zero. Authored chapter times
    # are rounded to the nearest second, so a first chapter at 00:04 used to
    # exclude every paragraph starting before 4.0s, and those paragraphs were
    # dropped from the page entirely rather than appearing anywhere. The rail
    # still linked to the block that was never emitted, leaving a dead #c1.
    bounds = [c["at"] for c in chapters] + [float("inf")]
    bounds[0] = 0.0
    for n, ch in enumerate(chapters):
        inside = [p for p in paras if bounds[n] <= p["start"] < bounds[n + 1]]
        if inside:
            blocks.append((n + 1, ch, inside))
    for cid, ch, inside in blocks:
        lines, last = [], object()
        for p in inside:
            who = speakers.get(str(p["speaker"]), speakers.get("default", ""))
            spk = ('<span class="cd-spk">%s:</span> ' % esc(who)
                   if who and p["speaker"] != last else "")
            last = p["speaker"]
            lines.append(
                '        <div class="cd-line">\n'
                '          <span class="cd-ts">%s</span>\n'
                '          <p>%s%s</p>\n'
                '        </div>' % (clock(p["start"]), spk, esc(p["text"])))
        out.append(
            '      <div class="cd-block" id="c%d">\n'
            '        <h2>%s</h2>\n'
            '        <p class="cd-block-time">%s</p>\n%s\n      </div>'
            % (cid, esc(ch["title"]), clock(ch["at"]), "\n".join(lines)))
    return "\n".join(out)


def chapters_with_content(paras, chapters):
    """Chapters that will actually render a block.

    The rail and the transcript must agree, or the rail links to an id that was
    never emitted. Anything empty is dropped from both rather than left dangling.
    """
    if not paras or not chapters:
        return list(chapters)
    bounds = [c["at"] for c in chapters] + [float("inf")]
    bounds[0] = 0.0
    keep = []
    for n, ch in enumerate(chapters):
        if any(bounds[n] <= p["start"] < bounds[n + 1] for p in paras):
            keep.append(ch)
    return keep


def render_rail(chapters):
    if not chapters:
        return '      <p class="cd-rail-none">No transcript for this episode yet.</p>'
    return "\n".join(
        '      <a class="cd-chap%s" href="#c%d">%s<time>%s</time></a>'
        % (" active" if n == 0 else "", n + 1, esc(c["title"]), clock(c["at"]))
        for n, c in enumerate(chapters)
    )


def transcript_expected(meta):
    """Whether this page should carry a Chapters rail and a Transcript section.

    Default TRUE. An episode with no transcript yet still shows both, with a
    "not produced yet" line, because one may arrive: AMA #1 and the Urs Haari
    reserve question are both real conversations still waiting on Autotekst.

    FALSE is set per episode in episode-meta.json on the 13 pages that are not
    conversations at all: 8 competition highlight reels and 5 Oslo and Norway
    cinematics plus the show trailer. There is nothing to transcribe, so an
    empty Chapters rail and a "no transcript" line were furniture advertising an
    absence. User's instruction, 2026-09-11.

    Note "A Note of Thanks" is deliberately NOT in that set. It looks like
    housekeeping but carries a real 1,289 word transcript and 3 chapters.
    """
    return meta.get("transcript_expected", True) is not False


def rail_block_html(meta, chapters, has_transcript=True):
    """The sticky Chapters rail. Rendered EMPTY, never removed.

    `.cd-main` is a three column grid, 250px / 1fr / 290px, and grid children
    are auto placed in document order. Removing this aside therefore does not
    leave a gap: it promotes the player into column one and shifts every element
    on the page. That was shipped on 2026-09-11 and was wrong.

    The user asked for the SECTIONS to go and the space to stay. So on reels and
    cinematics this returns the same empty <aside>, holding its column open, with
    no heading and no list inside it. Every other element keeps its exact
    position. Do not "tidy" this into a return of "".

    The same empty aside on a conversation whose transcript has not arrived yet
    (has_transcript False): a Chapters rail saying "No transcript for this
    episode yet" promised what the page does not have (audit 22 Dec 2026, 2.4).
    """
    if not transcript_expected(meta) or not has_transcript:
        return '    <aside class="cd-rail"></aside>\n'
    return ('    <aside class="cd-rail" aria-label="Episode chapters">\n'
            '      <p class="cd-rail-title">Chapters</p>\n'
            '%s\n'
            '    </aside>\n' % render_rail(chapters))


def transcript_block_html(meta, transcript_html, has_transcript=True):
    """The Full Transcript heading and body, or nothing.

    Guarded: if an episode is flagged as having no transcript expected but a
    VTT actually exists for it, that is a data mistake and dropping the section
    would hide real content, so the build stops instead. This guard exists
    because "A Note of Thanks" was nearly flagged by mistake and it holds 1,289
    words.
    """
    if not transcript_expected(meta):
        vtt = os.path.join(ROOT, "transcripts", "%s.vtt" % meta.get("slug", ""))
        if os.path.exists(vtt) or (meta.get("chapters") or []):
            raise SystemExit(
                "transcript_block_html: %s is flagged transcript_expected=false "
                "but has a transcript file or chapters. Dropping the section "
                "would hide real content. Remove the flag." % meta.get("slug", "?"))
        return ""
    if not has_transcript:
        # a conversation whose transcript is still to come: one quiet line, no "Full Transcript" heading over an
        # absence (audit 22 Dec 2026, 2.4)
        return '      <p class="cd-tnone">Transcript coming soon. Listen in the player above.</p>\n'
    return ('      <p class="cd-sec-head">Full Transcript</p>\n'
            '%s\n' % transcript_html)


def guest_box_html(meta):
    """The sidebar "The Guest" card, or nothing at all.

    60 of 93 episode pages used to render this card with an EMPTY name and an
    empty role: a bordered box with a heading and nothing inside it. Competition
    highlight reels, the Oslo cinematics and the solo host episodes have no
    guest, so there was never anything to put there.

    The user's decision (2026-09-11): name the guest wherever one exists, credit
    Aninder Singh as himself on the five solo episodes, and DROP THE WHOLE BOX
    on the remaining 12 rather than show an empty one.

    Checked before this was written: none of those 12 carry guest_links or a
    guest_role, so hiding the box loses nothing. If an episode ever has links
    but no name, the links would vanish silently, so that case raises instead.
    """
    name = (meta.get("guest") or "").strip()
    role = (meta.get("guest_role") or "").strip()
    links = meta.get("guest_links") or []

    if not name:
        if links or role:
            raise SystemExit(
                "guest_box_html: %s has guest_links or a guest_role but no "
                "guest name. Hiding the box would silently drop them. Give it "
                "a name, or clear the links." % meta.get("slug", "?"))
        return ""

    # The user credited himself on the five solo episodes, where "The Guest" is
    # simply wrong. Compared against site_config.FOUNDER rather than a literal
    # string here, so the two can never drift apart. User's call, 2026-09-11.
    heading = "The Host" if name == cfg.FOUNDER else "The Guest"

    return (
        '      <div class="cd-box">\n'
        '        <h2>%s</h2>\n'
        '        <div class="cd-guest-row">\n'
        '          <div>\n'
        '            <p class="cd-guest-name">%s</p>\n'
        '            <p class="cd-guest-role">%s</p>\n'
        '          </div>\n'
        '        </div>\n'
        '%s\n'
        '      </div>\n' % (heading, esc(name), esc(role), render_list(links))
    )


def render_list(items, cls="cd-link", new_tab=True):
    target = ' target="_blank" rel="noopener"' if new_tab else ""
    return "\n".join(
        '        <a class="%s" href="%s"%s>%s</a>'
        % (cls, esc(i["url"]), target, esc(i["label"])) for i in items
    )


_TITLES = None


def _titles():
    global _TITLES
    if _TITLES is None:
        _TITLES = {e["slug"]: e.get("title", "") for e in json.load(
            open(os.path.join(ROOT, "episode-meta.json"), encoding="utf-8"))}
    return _TITLES


def related_label(label, url):
    """A related episode's label, never visibly cut short.

    The labels in episode-meta.json are shortened titles. Most stop where the
    title has a break (a colon, a bar, a dash) and read as complete. About a
    dozen were cut at a fixed length instead, some in the middle of a word
    ("...Why True Safety Lies in Cla") and some after a dangling word ("...Fly
    Better with"). Those are taken back to the last whole word and marked with
    an ellipsis. The data is left as it was entered."""
    label = label.replace("\u200b", "").strip()
    title = _titles().get(url.rsplit("/", 1)[-1][:-5], "").replace("\u200b", "").strip()
    if not title:
        return label
    # Walk the title's letters and digits alongside the label's, to find where
    # in the real title the label stops, whatever the punctuation in between.
    want = [c.lower() for c in label if c.isalnum()]
    k = 0
    for pos, c in enumerate(title):
        if k == len(want):
            break
        if c.isalnum():
            if c.lower() != want[k]:
                return label
            k += 1
    else:
        pos = len(title)
    if k < len(want):
        return label
    rest = title[pos:]
    # Nothing left but punctuation: the label is the whole title. A sentence
    # end or a break (after any closing bracket or quote): shortened on purpose.
    if not any(c.isalnum() for c in rest):
        return label
    if rest.lstrip()[:1] in "?!." or \
            rest.lstrip(" )]}\"'\u201d\u2019")[:1] in ":|-\u2013\u2014(":
        return label
    if rest[:1].isalnum():
        label = label.rsplit(" ", 1)[0]
    return label.rstrip(" |:;,&-\u2013\u2014") + "\u2026"


def note_html(meta):
    """One provenance line per transcript, outside the clip so it is never
    hidden by the Continue reading toggle.

    Every transcript on this site is machine produced, so every page says so.
    Without this the pages with the WEAKEST sourcing read as the most
    authoritative, because only some of the Autotekst files happened to carry
    the disclaimer in their own text. Wording follows the note Autotekst already
    writes, so this is not new phrasing.
    """
    src = (meta.get("_transcript_source") or "")
    if "Spotify" in src:
        if meta.get("_speakers_inferred"):
            # Say it plainly. These labels look identical to the diarised ones on
            # every other page, so without this line a reader cannot tell which
            # pages carry real speaker data and which carry a reading of the text.
            text = ("Automatic captions from Spotify. May contain recognition "
                    "errors. Spotify provides no speaker labels, so who is "
                    "speaking has been inferred from the conversation rather "
                    "than taken from the audio, and may be wrong in places.")
        else:
            text = ("Automatic captions from Spotify, which provides no speaker "
                    "labels, so this transcript is not attributed to a speaker. "
                    "May contain recognition errors.")
    else:
        text = ("Automatic captions by Autotekst using OpenAI Whisper V3. May "
                "contain recognition errors.")
    return '      <p class="cd-tnote">%s</p>\n' % esc(text)


def wrap_transcript(html_body, words, has_transcript, meta=None):
    """Clip the transcript visually. Every word stays in the HTML.

    This matters: search engines render JavaScript, but most AI crawlers do not.
    If the text were fetched on click they would never see it. So the full
    transcript is always in the page and the button only changes a max-height.
    display:none is avoided for the same reason.
    """
    if not has_transcript:
        return html_body
    mins = max(1, round(words / 150))
    return (
        (note_html(meta) if meta is not None else '')
        + '      <div class="cd-clip" id="transcript-body">\n'
        + html_body + '\n'
        '      </div>\n'
        '      <button class="cd-more" type="button" aria-expanded="false"\n'
        '              aria-controls="transcript-body">\n'
        '        <span class="cd-more-open">Continue reading, about %d more minutes</span>\n'
        '        <span class="cd-more-shut">Collapse the transcript</span>\n'
        '      </button>' % mins
    )


BRAND_SUFFIX = " | Paragliding Atlas"
TITLE_BUDGET = 70 - len(BRAND_SUFFIX)
_DANGLING = {"with", "and", "the", "a", "an", "of", "for", "to", "in", "on", "from",
             "how", "why", "what", "his", "her", "their", "its", "by", "at", "as", "or"}


def meta_desc(summary, limit=155):
    """The summary as a meta description: whole words only, at most `limit`.

    It used to be summary[:155], which cut most episodes mid-word ("...the
    first lan"). Now the cut falls on the last space that fits, trailing
    commas and the like are dropped, and an ellipsis (inside the limit) shows
    the sentence goes on. A summary that already fits is used as it is.
    """
    s = " ".join((summary or "").split())
    if len(s) <= limit:
        return s
    cut = s[:limit].rsplit(" ", 1)[0] if " " in s[:limit] else s[:limit - 1]
    # Leave room for the ellipsis and never end on a dangling separator.
    while len(cut) > limit - 1 and " " in cut:
        cut = cut.rsplit(" ", 1)[0]
    cut = cut.rstrip(" ,;:-\u2013")
    return cut + "\u2026"


def seo_title(title):
    """A short <title> for the search result. The h1 and og:title keep the full one.

    Podcast titles are written for a feed, where length costs nothing. A search
    result cuts at roughly 70 characters, so a 143 character title shows a
    fragment and wastes the words that would have earned the click. Nothing is
    invented here: whole colon-separated segments are kept while they fit, then
    the remaining budget is filled with real words from the next segment.
    """
    t = re.sub(r"\s+", " ", title).strip().rstrip(" |")
    if len(t) <= TITLE_BUDGET:
        return t + BRAND_SUFFIX
    segs = [x.strip() for x in re.split(r"\s*[::]\s*", t) if x.strip()]
    out, used = "", 0
    for i, seg in enumerate(segs):
        cand = (out + ": " + seg) if out else seg
        if len(cand) <= TITLE_BUDGET:
            out, used = cand, i + 1
        else:
            break
    if not out:
        out = t[:TITLE_BUDGET].rsplit(" ", 1)[0]
    else:
        rest = " ".join(segs[used:])
        if rest and TITLE_BUDGET - len(out) > 14:
            room = TITLE_BUDGET - len(out) - 2
            words = []
            for w in rest.split():
                if len(" ".join(words + [w])) > room:
                    break
                words.append(w)
            while words and words[-1].lower().strip(",.&-") in _DANGLING:
                words.pop()
            if len(words) >= 2:
                out = out + ": " + " ".join(words)
    out = out.rstrip(" ,&-:|").strip()
    while out.split() and out.split()[-1].lower() in _DANGLING:
        out = " ".join(out.split()[:-1]).rstrip(" ,&-:|")
    return out + BRAND_SUFFIX


_MP3_MAP = None


def mp3_for(slug):
    """The episode's MP3 in the podcast feed, or None.

    Read from `mp3-map.json`, which `tools/build_mp3_map.py` writes. The build
    never touches the network: if the feed were fetched here, an outage would
    silently strip the download link from every page and nothing would notice.

    NOTHING IS HOSTED HERE. The audio sits on the podcast host's CDN, where it
    already is and already serves every podcast app. This is an address, not a
    copy. 4.67 GB of audio, 0 bytes added to the repo, no bandwidth through the
    site when somebody downloads.
    """
    global _MP3_MAP
    if _MP3_MAP is None:
        path = os.path.join(ROOT, "mp3-map.json")
        try:
            with open(path, encoding="utf-8") as fh:
                _MP3_MAP = json.load(fh)
        except (OSError, ValueError):
            _MP3_MAP = {}
    return _MP3_MAP.get(slug)


def download_box_html(meta):
    """Offer the MP3, or render nothing at all.

    This replaced a "Mentioned in this episode" box that was a heading with
    NOTHING underneath it on all 93 pages, because `resources` is empty on every
    episode. A box promising content and delivering none is worse than no box.

    13 episodes have no MP3: twelve competition reels and cinematics that were
    never audio, and one snippet. They get no box, and Related episodes moves up
    to fill the space. That is safe here in a way it was not for the chapters
    rail in section 33: these are boxes stacked in normal flow inside one
    column, not columns of a grid, so removing one closes the gap rather than
    collapsing the layout.

    The heading and the link deliberately do NOT both say "Download audio". The
    heading names the thing, the link states what you get.
    """
    m = mp3_for(meta.get("slug", ""))
    if not m:
        return ""
    mb = int(round(m["bytes"] / 1048576))
    # The label states the ACTUAL format. The feed is 52 .m4a and 28 .mp3, so
    # calling everything MP3 would be wrong on two thirds of the archive, and
    # wrong in a way somebody would only discover after downloading.
    ext = re.search(r"\.([a-z0-9]{2,4})(?:\?|$)", unquote(m["url"]))
    label = {"m4a": "M4A", "mp3": "MP3"}.get(ext.group(1).lower() if ext else "", "Audio")
    return (
        '      <div class="cd-box">\n'
        '        <h2>Download audio</h2>\n'
        '        <a class="cd-dl" href="%s" download>\n'
        '          <span class="cd-dl-v">%s, %d MB</span>\n'
        '          <span class="cd-dl-s">Listen offline</span>\n'
        '        </a>\n'
        '      </div>\n' % (esc(m["url"]), label, mb)
    )


def _moved(url):
    """Where a related link really goes, when it points at a page that moved.

    A moved episode leaves a noindex stub that meta-refreshes to the new page.
    A link into the stub still arrives, but through an extra hop and a page
    search engines are told to drop. The data keeps what was entered; the link
    is written to the page the stub points at.
    """
    if "/" in url or ":" in url or not url.endswith(".html"):
        return url
    try:
        h = open(os.path.join(OUT, url), encoding="utf-8").read(4000)
    except OSError:
        return url
    m = re.search(r'http-equiv="refresh" content="0; url=([a-z0-9-]+\.html)"', h)
    return m.group(1) if m and os.path.exists(os.path.join(OUT, m.group(1))) else url


def related_box_html(meta):
    """The Related episodes box, or nothing when there are none.

    Empty on 14 episodes. Same reasoning as the download box: a heading over
    nothing is a bug, not a layout.
    """
    # Same tab: these are pages on this site, and a phone piled up a tab for
    # every related episode followed.
    inner = render_list([dict(r, url=_moved(r.get("url", "")),
                              label=related_label(r.get("label", ""), _moved(r.get("url", ""))))
                         for r in meta.get("related", [])], new_tab=False)
    if not inner.strip():
        return ""
    return ('      <div class="cd-box">\n'
            '        <h2>Related episodes</h2>\n'
            '%s\n'
            '      </div>\n' % inner)


def kb_series_box_html(meta):
    """A link from the episode to its knowledge base series page.

    The series pages are written from these transcripts and link down into
    them; this is the link back up. The link text is the series page's own H1,
    read from kb_editorial.EDITORIAL so it follows the page when that changes.
    Nothing is rendered if the series has no knowledge base page.
    """
    from kb_editorial import EDITORIAL
    series = (meta.get("series") or "").lower().replace(",", "").replace(" and ", " ")
    slug = re.sub(r"[^a-z0-9]+", "-", series).strip("-")
    ed = EDITORIAL.get(slug)
    if not ed:
        return ""
    return ('      <div class="cd-box">\n'
            '        <h2>Knowledge base</h2>\n'
            '        <a class="cd-link" href="../knowledge-base/%s.html">%s</a>\n'
            '      </div>\n' % (slug, esc(ed["h1"])))


def player_html(meta):
    """The media block.

    Most episodes are on YouTube and get the nocookie iframe. Six are podcast
    only: they exist in the feed but were never filmed, so there is no video id
    and an iframe would render an empty player. Those get the episode artwork
    and the listen buttons instead, which is what a listener actually wants.
    """
    vid = (meta.get("video_id") or "").strip()
    # THESE USED TO BE THE SHOW, ON EVERY EPISODE PAGE.
    # Whichever conversation you were reading, "Listen on Spotify" and "Listen on
    # Apple" sent you to the front of the podcast, not to that episode. The
    # Spotify address was in the RSS feed all along and simply never read; the
    # Apple one needs Apple's own episode id, which is not in the feed at all and
    # comes from apple-episodes.json. See tools/build_mp3_map.py.
    #
    # The show is kept as the fallback: 13 episodes are reels and cinematics that
    # were never published as audio, so the front of the podcast is the only
    # honest destination for them.
    links = mp3_for(meta.get("slug", "")) or {}
    spotify = (links.get("spotify") or meta.get("spotify")
               or "https://open.spotify.com/show/16jBM3RfjVERukNHJrIRec")
    apple = (links.get("apple")
             or "https://podcasts.apple.com/us/podcast/"
                "paragliding-atlas-by-aninder-singh/id1735782803")
    if vid:
        # THE PLAYER IS THE OTHER END OF THE PAGE TRANSITION. It carries this
        # episode's view-transition-name, and script.js gives the same name to
        # the thumbnail a visitor clicked on the page before, so the browser
        # morphs the one into the other. The still under the iframe is the same
        # mqdefault the topic cards load, usually already in cache, so the morph
        # lands on the picture rather than on an empty box while YouTube loads.
        # Only a validated id gets a still (house rule 2).
        pstyle = "view-transition-name:ep-%s" % meta["slug"]
        if vid in youtube_ids():
            pstyle += ";--cd-poster:url(https://i.ytimg.com/vi/%s/mqdefault.jpg)" % vid
        media = (
            '      <div class="cd-player" style="%s">\n' % esc(pstyle) +
            '        <span class="cd-player-corner cd-pc-tl"></span>\n'
            '        <span class="cd-player-corner cd-pc-br"></span>\n'
            # enablejsapi lets episode-sync.js hear the player's time, so the
            # transcript can follow the conversation. It loads nothing extra.
            '        <iframe src="https://www.youtube-nocookie.com/embed/%s?enablejsapi=1&amp;rel=0" title="%s"\n'
            '          loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; picture-in-picture"\n'
            '          referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>\n'
            '      </div>\n' % (esc(vid), esc(meta["title"])))
        listen = '        <a class="cd-lbtn" href="https://www.youtube.com/watch?v=%s" target="_blank" rel="noopener"><span>Watch on YouTube</span></a>\n' % esc(vid)
    else:
        art = meta.get("artwork") or "../assets/images/hero.jpg"
        # AUDIO EPISODES NOW PLAY HERE.
        # The page used to be a still and two links out. The audio streams from
        # the same anchor.fm URL the feed uses, so the browser range-requests it
        # and a 95MB episode starts in about a second, and plays still count in
        # the podcast stats rather than being invisible.
        au = _audio_for(meta)
        if au:
            chaps = ""
            for c in (meta.get("chapters") or []):
                secs = _hms(c.get("at") or "")
                if secs is None or not au["seconds"]:
                    continue
                pct = 100.0 * secs / au["seconds"]
                if pct <= 0 or pct >= 100:
                    continue
                chaps += ('          <button type="button" class="ep-au-chap" '
                          'style="left:%.3f%%" data-at="%d" title="%s">'
                          '<span class="ep-au-sr">%s</span></button>\n'
                          % (pct, secs, esc(c.get("title") or ""), esc(c.get("title") or "")))
            media = (
                '      <div class="cd-player cd-player-audio">\n'
                '        <span class="cd-player-corner cd-pc-tl"></span>\n'
                '        <span class="cd-player-corner cd-pc-br"></span>\n'
                '        %s\n'
                '        <div class="ep-au" data-slug="%s" data-duration="%d">\n'
                '          <audio preload="none" src="%s"></audio>\n'
                '          <button type="button" class="ep-au-play" aria-label="Play">\n'
                '            <span class="ep-au-tri" aria-hidden="true"></span>\n'
                '            <span class="ep-au-pause" aria-hidden="true"></span>\n'
                '          </button>\n'
                '          <span class="ep-au-cur">0:00</span>\n'
                '          <div class="ep-au-bar" role="slider" tabindex="0"\n'
                '            aria-label="Seek" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0">\n'
                '            <span class="ep-au-track"></span>\n'
                '            <span class="ep-au-fill"></span>\n'
                '%s'
                '            <span class="ep-au-head"></span>\n'
                '          </div>\n'
                '          <span class="ep-au-dur">%s</span>\n'
                '        </div>\n'
                '      </div>\n'
                % (_art_tag(art, meta["title"]), esc(meta["slug"]), au["seconds"],
                   esc(au["url"]), chaps, esc(au["label"])))
        else:
            media = (
                '      <div class="cd-player cd-player-audio">\n'
                '        <span class="cd-player-corner cd-pc-tl"></span>\n'
                '        <span class="cd-player-corner cd-pc-br"></span>\n'
                '        <img src="%s" alt="%s" loading="lazy">\n'
                '        <p class="cd-audio-note">Audio episode. This one was never filmed, so there is no video to watch.</p>\n'
                '      </div>\n' % (esc(art), esc(meta["title"])))
        listen = ""
    return (media
            + '\n      <div class="cd-listen">\n' + listen
            # The label is wrapped so .cd-lbtn span can counter skew it. The
            # button is skewed 10 degrees and a bare text node inside it comes
            # out italic: these three have been reading that way all along, and
            # it only became obvious once every button on the site was skewed.
            + '        <a class="cd-lbtn" href="%s" target="_blank" rel="noopener"><span>Listen on Spotify</span></a>\n' % esc(spotify)
            + '        <a class="cd-lbtn" href="%s" target="_blank" rel="noopener"><span>Listen on Apple</span></a>\n' % esc(apple)
            + '      </div>\n')


_MP3 = None


def _art_tag(art, title):
    """A picture element when a webp exists beside the jpg, else a plain img.

    The webp is about half the size of the jpg for this artwork, 54KB against
    101KB, and shipping only the jpg left eight webp files in the repo that
    nothing referenced."""
    webp = art.rsplit(".", 1)[0] + ".webp" if "." in art else None
    disk = os.path.join(ROOT, "episodes", webp) if webp else None
    dims = _img_dims(os.path.join(ROOT, "episodes", art))
    if webp and disk and os.path.isfile(os.path.normpath(disk)):
        return ('<picture><source srcset="%s" type="image/webp">'
                '<img src="%s" alt="%s"%s loading="lazy"></picture>'
                % (esc(webp), esc(art), esc(title), dims))
    return '<img src="%s" alt="%s"%s loading="lazy">' % (esc(art), esc(title), dims)


def _img_dims(path):
    """' width="W" height="H"' read from the image file, or '' if it cannot be.

    The CSS sizes the artwork (width 100%, 16:9), so these only let the browser
    reserve the box before the file arrives; they do not change how it looks.
    """
    try:
        from PIL import Image
        with Image.open(os.path.normpath(path)) as im:
            return ' width="%d" height="%d"' % im.size
    except Exception:
        return ""




def _audio_for(meta):
    """Audio URL and length for an episode, from mp3-map.json.

    Duration comes from the episode's own duration_label rather than the byte
    count, because the byte count only gives a bitrate estimate and the chapter
    marks have to land in the right place.
    """
    global _MP3
    if _MP3 is None:
        try:
            _MP3 = json.load(open(os.path.join(ROOT, "mp3-map.json"), encoding="utf-8"))
        except Exception:
            _MP3 = {}
    e = _MP3.get(meta.get("slug"))
    if not e or not e.get("url"):
        return None
    secs = _label_seconds(meta.get("duration_label") or "")
    if not secs:
        return None
    return {"url": e["url"], "seconds": secs, "label": _clock(secs)}


def _label_seconds(label):
    m = re.search(r"(\d+)\s*min", label or "")
    return int(m.group(1)) * 60 if m else 0


def _clock(secs):
    h, m = divmod(int(secs) // 60, 60)
    return ("%d:%02d:00" % (h, m)) if h else ("%d:00" % m)


def _hms(at):
    """'00:04:40' or '4:40' to seconds. Returns None if it is not a timestamp."""
    if not at:
        return None
    parts = at.strip().split(":")
    if not all(p.isdigit() for p in parts) or not 2 <= len(parts) <= 3:
        return None
    parts = [int(p) for p in parts]
    while len(parts) < 3:
        parts.insert(0, 0)
    return parts[0] * 3600 + parts[1] * 60 + parts[2]


def tag_slug(name):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", name.lower())).strip("-")


def _paged_tags():
    """Tags with their own hub page. Built from the same threshold the tag
    generator uses, by simply looking at which pages exist, so the two can never
    disagree about what is linkable."""
    d = os.path.join(ROOT, "tags")
    if not os.path.isdir(d):
        return set()
    return {f[:-5] for f in os.listdir(d) if f.endswith(".html")}


PAGED_TAGS = _paged_tags()


def render_tags(tags):
    """A tag with a page becomes a link; one without stays plain text.

    The leading # is drawn by CSS, never written into the markup, so the anchor
    text a crawler reads is "Safety" rather than "#Safety". Hashes are a social
    convention and make poor anchor text.
    """
    out = []
    for t in tags or []:
        s = tag_slug(t)
        if s in PAGED_TAGS:
            out.append('        <a class="cd-tag" href="../tags/%s.html">%s</a>' % (s, esc(t)))
        else:
            out.append('        <span class="cd-tag">%s</span>' % esc(t))
    return "\n".join(out)


def render_quote(meta):
    """The pull quote, beside the title.

    Marked up as a blockquote with a cite so it reads as a quotation to a
    crawler and to an answer engine, which is the shape those systems lift.
    """
    q = (meta.get("quote") or "").strip()
    if not q:
        return ""
    who = (meta.get("guest") or "").strip()
    cite = '<cite>%s</cite>' % esc(who) if who else ""
    return ('      <figure class="cd-quote">\n'
            '        <blockquote><p>%s</p></blockquote>\n'
            '        %s\n'
            '      </figure>' % (esc(q), cite))


_YT = None


def youtube_ids():
    """Video ids listed in youtube_video_ids.json, the channel's own export."""
    global _YT
    if _YT is None:
        try:
            _YT = {v["video_id"] for v in json.load(
                open(os.path.join(ROOT, "youtube_video_ids.json"), encoding="utf-8"))
                if v.get("video_id")}
        except Exception:
            _YT = set()
    return _YT


def head_style(meta, vid):
    """Backdrop for the v2 header: the episode's own artwork, else its YouTube
    thumbnail. Only a validated video id is used (house rule 2), and nothing is
    emitted for a page outside the rollout, so those pages stay byte-identical."""
    if not (V2_ON == "all" or meta["slug"] in V2_ON):
        return ""
    art = meta.get("artwork") or ""
    if not art and vid and vid in youtube_ids():
        art = "https://i.ytimg.com/vi/%s/hqdefault.jpg" % vid
    return (' style="--cd-art:url(\'%s\')"' % esc(art)) if art else ""


def _with_timeline(player, chapters, cues):
    """The timeline sits between the player and the listen buttons."""
    if not transcript_expected_chapters(chapters):
        return player
    total = max((c.get("end") or c["start"]) for c in cues) if cues else 0
    tl = timeline_html(chapters, total)
    if not tl:
        return player
    i = player.find('\n      <div class="cd-listen">')
    return player[:i] + "\n" + tl + player[i:] if i >= 0 else player + tl


def transcript_expected_chapters(chapters):
    return bool(chapters)


def build(meta, cues, chapters):
    paras = paragraphs(cues)
    words = sum(len(p["text"].split()) for p in paras)
    vid = meta.get("video_id", "")
    tmpl = open(os.path.join(ROOT, "templates", "episode-template.html"), encoding="utf-8").read()

    jsonld = {
        "@context": "https://schema.org",
        "@type": "PodcastEpisode",
        "name": meta["title"],
        "datePublished": meta.get("published", ""),
        "description": meta.get("summary", ""),
        "partOfSeries": {"@type": "PodcastSeries", "name": "Paragliding Atlas"},
        "url": cfg.url("episodes/%s.html" % meta["slug"]),
    }
    # An empty string is not a date or a description; say nothing instead.
    # 13 YouTube-only reels have no feed date and two episodes no summary.
    for k in ("datePublished", "description"):
        if not (jsonld[k] or "").strip():
            del jsonld[k]
    # The feed's own running time for the audio, as ISO 8601.
    secs = _label_seconds(meta.get("duration_label") or "")
    if secs:
        jsonld["duration"] = "PT%dM" % (secs // 60)
    if vid and vid in youtube_ids():
        # The video on this page. No uploadDate or duration: the dates and
        # running times in episode-meta.json are the podcast feed's, and the
        # YouTube upload may differ, so neither is claimed for the video.
        video = {"@type": "VideoObject", "name": meta["title"]}
        if (meta.get("summary") or "").strip():
            video["description"] = meta["summary"]
        video["thumbnailUrl"] = "https://i.ytimg.com/vi/%s/maxresdefault.jpg" % vid
        video["embedUrl"] = "https://www.youtube-nocookie.com/embed/%s" % vid
        video["url"] = "https://www.youtube.com/watch?v=%s" % vid
        jsonld["video"] = video
    if meta.get("guest"):
        jsonld["actor"] = {"@type": "Person", "name": meta["guest"]}
    if (meta.get("quote") or "").strip():
        jsonld["abstract"] = meta["quote"].strip()
    if meta.get("tags"):
        jsonld["keywords"] = ", ".join(meta["tags"])

    submeta = []
    if meta.get("guest"):
        submeta.append("<span><strong>%s</strong></span>" % esc(meta["guest"]))
    if meta.get("published_label"):
        submeta.append("<span>%s</span>" % esc(meta["published_label"]))
    if meta.get("duration_label"):
        submeta.append("<span>%s</span>" % esc(meta["duration_label"]))
    # "Full transcript" is a claim about the page. On the 13 reels and
    # cinematics there is no transcript and no rail, so the label was left over
    # describing something that is not there. User asked for it gone, 2026-09-11.
    # Nor on a conversation whose transcript has not arrived yet (audit 22 Dec 2026, 2.4: six episodes).
    if transcript_expected(meta) and paras:
        submeta.append("<span>Full transcript</span>")
    submeta_html = '<span class="cd-dot"></span>'.join(submeta)

    return tmpl.format(
        BASE=cfg.BASE,
        title=esc(meta["title"]),
        # seo_title / seo_desc in episode-meta.json are per-episode overrides
        # for the search result only, used where the rule above cannot work
        # (duplicate titles, an empty or too short summary). Each carries a
        # _source note saying why. The h1, og:title and summary are untouched.
        seo_title=esc((meta["seo_title"] + BRAND_SUFFIX) if meta.get("seo_title")
                      else seo_title(meta["title"])),
        seo_desc=esc(meta.get("seo_desc") or meta_desc(meta.get("summary", ""))),
        slug=meta["slug"],
        series=esc(meta.get("series", "")),
        series_slug=meta.get("series_slug", ""),
        epno=esc(meta.get("epno", "")),
        submeta=submeta_html,
        video_id=esc(vid),
        player=_with_timeline(player_html(meta), chapters_with_content(paras, chapters), cues),
        series_head=series_head_html(meta),
        map_box=map_box_html(meta),
        og_image=esc(meta.get("artwork") or
                     ("https://i.ytimg.com/vi/%s/maxresdefault.jpg" % vid if vid
                      else cfg.url("assets/images/hero.jpg"))),
        rail_block=rail_block_html(meta, chapters_with_content(paras, chapters), bool(paras)),
        summary=esc(meta.get("summary", "")),
        transcript_block=transcript_block_html(
            meta,
            wrap_transcript(render_transcript(paras, chapters_with_content(paras, chapters),
                                              meta.get("speakers", {})),
                            words, bool(paras), meta), bool(paras)),
        tag_pulse=(" tag-pulse"
                   if TAG_PULSE_ON == "all" or meta["slug"] in TAG_PULSE_ON
                   else ""),
        guest_box=guest_box_html(meta),
        download_box=download_box_html(meta),
        related_box=related_box_html(meta),
        kb_box=kb_series_box_html(meta),
        tags=render_tags(meta.get("tags")),
        wrap_class=(" cd-v2" if V2_ON == "all" or meta["slug"] in V2_ON else ""),
        head_style=head_style(meta, vid),
        quote=render_quote(meta),
        spotify=esc(meta.get("spotify", "https://open.spotify.com/show/16jBM3RfjVERukNHJrIRec")),
        jsonld=json.dumps(jsonld, ensure_ascii=False, indent=2),
        words="{:,}".format(words),
    )



# ---------------------------------------------------------------- additions
# Three additions to the Chapter Deck pages, approved in the episode page
# prototype (October 2026): the series emblem in the header, the chapter
# timeline under the player, and "On The Map" with a small glass globe.
# The drawings come from tools/data/episode-extras.json, which
# tools/episode_globes.js writes (node, d3-geo); see that file for why.

_EXTRAS = None


def extras():
    global _EXTRAS
    if _EXTRAS is None:
        try:
            _EXTRAS = json.load(open(os.path.join(ROOT, "tools", "data", "episode-extras.json"),
                                     encoding="utf-8"))
        except (OSError, ValueError):
            _EXTRAS = {"glyphs": {}, "globes": {}}
    return _EXTRAS


def series_head_html(meta):
    """The library's drawing for the series, its name and the episode number,
    in place of the bare episode number. Falls back to the number alone for an
    episode with no series drawing."""
    series = meta.get("series") or ""
    glyph = extras()["glyphs"].get(series)
    if not glyph:
        return '    <p class="cd-epno">%s</p>' % esc(meta.get("epno", ""))
    ep = ('<span class="cd-series-ep">%s</span>' % esc(meta["epno"])) if meta.get("epno") else ""
    return ('    <a class="cd-series" href="../library.html#s=%s">\n'
            '      <span class="cd-series-mark"><svg viewBox="0 0 120 120" aria-hidden="true">'
            '<g fill="none" stroke="currentColor" stroke-width="3.2" stroke-linecap="round" '
            'stroke-linejoin="round">%s</g></svg></span>\n'
            '      <span class="cd-series-txt"><span class="cd-series-name">%s</span>%s</span>\n'
            '    </a>' % (meta.get("series_slug", ""), glyph, esc(series), ep))


def timeline_html(chapters, total):
    """The whole conversation as one bar, each chapter as long as it runs.

    Each stretch is a link to its chapter, so without script it still goes
    there. With the video, a click seeks it (episode-sync.js); with the audio
    player, the audio. The meta line under the bar names the chapter."""
    if len(chapters) < 2 or not total:
        return ""
    segs = []
    for n, c in enumerate(chapters):
        start = 0 if n == 0 else c["at"]
        end = chapters[n + 1]["at"] if n + 1 < len(chapters) else total
        if end <= start:
            continue
        segs.append(
            '<a class="cd-tl-seg%s" href="#c%d" style="flex-grow:%d" data-n="%s" data-i="%02d" '
            'data-at="%d" data-r="%s to %s"><span class="cd-tl-sr">%s, %s</span></a>'
            % (" active" if n == 0 else "", n + 1, max(1, int(round(end - start))), esc(c["title"]),
               n + 1, int(start), clock(start), clock(end), esc(c["title"]), clock(start)))
    if len(segs) < 2:
        return ""
    return ('      <nav class="cd-tl" aria-label="Chapter timeline">\n'
            '        <div class="cd-tl-bar">%s</div>\n'
            '        <p class="cd-tl-meta"><span class="cd-tl-now"><b></b><span></span></span>'
            '<span class="cd-tl-len"></span></p>\n'
            '      </nav>\n' % "".join(segs))


def map_box_html(meta):
    """On The Map: the small globe, the coordinate, range and bearing from Oslo
    as the homepage card gives them, and a link to the pin on the homepage.
    Nothing at all for an episode with no place on the globe."""
    g = extras()["globes"].get(meta["slug"])
    if not g:
        return ""
    if g["home"]:
        rd = "<span>Oslo studio</span>"
    else:
        rd = "<span>{:,} km from Oslo</span><span>{:03d}° {}</span>".format(
            int(g["km"]), int(g["brg"]), esc(g["card"]))
    return ('      <div class="cd-box cd-map">\n'
            '        <h2>On The Map</h2>\n'
            '        %s\n'
            '        <p class="cd-map-co">%s</p>\n'
            '        <p class="cd-map-rd">%s</p>\n'
            '        <a class="cd-link" href="../index.html#pin=%s">Find it on the globe</a>\n'
            '      </div>\n' % (g["svg"], esc(g["co"]), rd, meta["slug"]))


# ---------------------------------------------------------------- main

def main(only=None):
    metas = json.load(open(os.path.join(ROOT, "episode-meta.json"), encoding="utf-8"))
    os.makedirs(OUT, exist_ok=True)
    built, skipped, noted = 0, [], []
    for meta in metas:
        slug = meta["slug"]
        if only and slug not in only:
            continue
        vtt = os.path.join(TX, slug + ".vtt")
        if os.path.exists(vtt):
            cues = parse_vtt(vtt)
            chapters, warn = resolve_chapters(meta, cues)
        else:
            # No transcript yet. The page is still worth having: player, series,
            # related episodes and links all stand on their own.
            cues, chapters, warn = [], [], []
            noted.append(slug)
        for w in warn:
            print("  warning [%s] %s" % (slug, w))
        page = build(meta, cues, chapters)
        open(os.path.join(OUT, slug + ".html"), "w", encoding="utf-8").write(page)
        print("  built %-52s %2d chapters, %d cues" % (slug + ".html", len(chapters), len(cues)))
        built += 1
    print("\n%d page(s) built." % built)
    for s, why in skipped:
        print("  skipped %-46s %s" % (s, why))
    if noted:
        print("  %d built without a transcript (player and links only)" % len(noted))


if __name__ == "__main__":
    main(set(sys.argv[1:]) or None)
