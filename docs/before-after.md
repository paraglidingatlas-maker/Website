# Before and after: the owner's change log

Owner, 23 Dec 2026: "for any visual change I want to see a screenshot of before and after so keep that in mind and
on record in a dedicated artifact from now on which I can pull up on demand irrespective of the build chat".

**The artifact:** "Site changes: before and after", https://claude.ai/artifact/SZyM1DHu3df413MzzEFEYe
(slug `cf0efdac-6dc5-4df3-88cd-8404540c8edf`). One entry per change or round: title, date, chat, status
(preview / live / dropped), a plain note, and for each page a laptop (1440) and phone (390) whole-page screenshot,
before and after, side by side. Links like `#c=round-1&p=index.html&k=phone` open one view.

## Every chat, for every visual change (preview or live)

1. Commit the change (and build, so the committed pages under prototypes/v4 show it).
2. Get the current manifest from the artifact so earlier entries are kept:
   `read_file` (claude-artifacts) on slug `cf0efdac-6dc5-4df3-88cd-8404540c8edf`, path `changes.js`; save it to
   `<scratch>/changelog/changes.js`.
3. Take the shots (before = the ref the owner knows, usually `origin/main`; after = your commit):

       python3 tools/v4_change_log.py --before origin/main --after HEAD --id <short-id> \
         --title "<what, in plain words>" --note "<what changed and where, 1-3 sentences>" \
         --status preview --chat "Website chat NN" \
         --manifest <scratch>/changelog/changes.js --out <scratch>/changelog \
         index.html=Home destinations/india.html=India ...

   The tool frames every changed place in red on both images (owner, 24 Dec 2026: "make a red line at the places
   where there is a change so it's easy for me to identify"). Pages are paths under prototypes/v4 (`label` after `=`). It serves each ref from a temporary worktree on a port
   in 8890-8899 (never 8765) and shrinks the images.
4. Republish with `publish_files` (slug above, mode patch, base_version from `get_artifact`): `changes.js` plus the
   new `img/<id>/*.jpg`. Only new files are needed; earlier images stay.
5. When a preview goes live, set that entry's `"status"` to `"live"` in changes.js and republish changes.js.
6. Give the owner the link (with `#c=<id>`) in the same message as the change.

Grey boxes where a photo should be: the sandbox cannot reach paraglidingatlas-maker.github.io, so some photos do
not load in screenshots. Say so if it matters for the change.
