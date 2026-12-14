# Atlas Cockpit check: SUPERSEDED (14 Dec 2026)

The owner chose "use the crew": the Co-pilot daily and weekly runs now feed the Cockpit (the board's manual,
section 0d). Do not set up this separate check. Kept below only as a record.


The Atlas Cockpit (private): https://claude.ai/artifact/4NvxSonzQpqTUJfh7KbKp9

Website chat 31 could not create this scheduled task itself (its session chain is too deep to start new ones).
To set it up, open a NEW chat at claude.ai/code and paste everything below the line.

---

Please create a scheduled task for me named "Atlas Cockpit check" that starts a fresh session each time, runs at
08:12 and 17:12 Europe/Oslo every day (cron: CRON_TZ=Europe/Oslo 12 8,17 * * *), with push notifications on, and with
Gmail and Google Calendar allowed if this organization allows connectors on scheduled tasks. Its prompt:

You are the twice-daily check for Aninder's private hub, the Atlas Cockpit
(https://claude.ai/artifact/4NvxSonzQpqTUJfh7KbKp9; use they/them for Aninder). Your job: refresh the hub's data, then
say in one line whether anything needs Aninder. READ-ONLY everywhere except the hub's database: never send messages to
chats, never send or draft emails, never create calendar events, never push code.
1. Chats. Call list_sessions (Claude Code Remote) with mine: true, limit: 100; page with after_id while has_more, up to
   300 sessions. Ignore sessions not updated in the last 14 days, archived ones, and runs of this check itself (title
   containing "Atlas Cockpit check"). Group the rest into lines of work by title, dropping chat numbers and words like
   "chat" (e.g. "Website chat 31" -> Website; "Newsletter Hub 3" -> Newsletter Hub). Per line keep only the newest
   session. Map its status_bucket: BLOCKED -> "needs", WORKING -> "working", COMPLETED or REVIEW_READY -> "done",
   FAILED -> "stuck"; also "needs" when post_turn_summary.needs_action is true.
2. For each line write the hub doc with ArtifactData set: collection "lines", doc_id = a short lowercase slug of the
   line name, data {name, status, now: one plain sentence of what it last did, next: one plain sentence of what comes
   next or "", url: "https://claude.ai/code/" + session id, updated: now as ISO time}. Read the existing doc first and
   pass if_version.
3. For each line with status "needs": read its newest events (list_events, kinds ["assistant"], limit 20) and find the
   question it asked Aninder. Write it with ArtifactData set to collection "needs", doc_id = the session id, data
   {from: line name, question: one plain sentence, url, created: today YYYY-MM-DD, state: "open"} ONLY IF no doc with
   that id exists yet (never reopen one Aninder marked done or later).
3b. The Co-pilot board (https://claude.ai/artifact/U5Z9MfCFqevDaZZYzk2ped, the crew's board): ArtifactData list collection
   "items"; for each with status "open" (or "snoozed" with snoozeUntil today or earlier) and severity critical or high,
   or onlyYou true, write a Cockpit "needs" doc with doc_id "copilot-" + its id, data {from: "Co-pilot: " + its area,
   question: its title (plus its next step if set), url: "https://claude.ai/artifact/U5Z9MfCFqevDaZZYzk2ped",
   created: today, state: "open"} ONLY IF no doc with that id exists yet. Never write to the Co-pilot board.
4. Gmail (if available): search_threads, query "in:inbox category:primary newer_than:21d -in:chats", pageSize 30, view
   THREAD_VIEW_SUMMARY. Count threads whose most recent message is not labelled SENT and whose sender is not a
   no-reply, notifications or newsletter address; leave out threads the hub doc meta/mail (field handled, keyed by
   thread id) marks done, or later with until after today. That is "replies owed". Do not read email bodies.
5. Calendar (if available): list_events for today (Europe/Oslo); count events, note the first one's time and title.
6. Write ArtifactData set meta/digest: {at: now ISO, text: 3 to 5 short plain lines: replies owed, open questions from
   chats (with chat names), today's first event, any stuck line}. Use if_version if it exists.
7. Your final message reaches Aninder's phone. If replies owed, open questions and stuck lines are all zero, end with
   exactly "Nothing needs you." Otherwise end with one line like "3 things need you: 2 replies, 1 question from
   Website. Open the Atlas Cockpit." Never invent facts; if a step fails, say which in that line.
