---
name: video-2-beat-map
description: Job 2 of the video edit. Split the cut video into beats and decide, with a written reason, whether each beat is just the face, a small graphic over the face, or a full-screen graphic - a graphic only when a number, a list or something picturable is said - then verify every spoken number matches the screen. Use for "plan my graphics", "beat map", or step 2 of /make-my-video.
---

# Job 2 - The beat map

Ask Claude to "add graphics to a talking video" and it puts something on almost every
line. When every line gets a graphic nothing stands out and the video looks cheap and
busy. So **plan before building**: a beat map says, for every small part of the video,
what the viewer sees.

## The rule
A beat gets a graphic **only** if the speaker says
- a **number** ("15 years", "$445", "1.4 billion"),
- a **list** ("three steps", "six jobs"), or
- **something the viewer can picture** (a place, an object, a website, a before/after).

Everything else stays on the face. Target: graphics on screen about **25% of the time**
(the checker warns above 40%). Fewer graphics feel more premium and are easier to follow.
(The source's view: fast/flashy gets attention, slow/calm attracts the buyer who pays
more - it is a view, so the user should test it on their own channel.)

## What the user says
"Make a beat map of my cut video. For each beat, say if it's just my face, a small graphic, or a full screen graphic. Only give a beat a graphic if I say a number, a list, or something you can picture and write down the reason for each one. Then check that every number I say matches the number on screen."

## Steps
1. Read `work/words.cut.json` (timed to the cut) and `work/transcript.txt`.
2. Split into beats: one idea each, usually one sentence, 2-8 seconds. Beats must be in order, not overlap, and cover the whole video.
3. For every beat choose `view`: `face` | `small` | `full`. For `small`/`full` set `trigger` (`number` | `list` | `picture`), a `reason`, and the planned `graphic`:
   - `on_screen_text`: the exact words/numbers that will appear (numbers as said).
   - `items`: for lists, exactly one item per thing said.
   - `kind`: title | number | list | quote | compare | lower-third | other.
   - `at`: the second the key word is said (the graphic arrives just before it).
   - `broll`: for `picture` beats, a short description of what footage would show it (used in Job 5).
4. Write `work/beat-map.json` (schema: `templates/beat-map.example.json`) and run
   `python3 <skill>/scripts/check_beatmap.py work/beat-map.json --duration <cut seconds>`.
   Fix every ERROR. Act on WARNs (too busy -> move the weakest graphic beats back to `face`).
5. Write `work/beat-map.md` for the user: a table `time | what I say | view | graphic | reason`, then the summary line from the checker.

## Show the user
Send `work/beat-map.md`. **What to look for:** a graphic they don't want, a moment that deserves one, and any number or list that does not match.
**Stop for OK.**

## Rules learned
<!-- Append: - rule (from <video>, <date>) -->
- A list graphic shows exactly as many items as the number said ("three steps" = 3 boxes, never 6). (from source workflow)
- No graphic without a number, a list, or something picturable. (from source workflow)
