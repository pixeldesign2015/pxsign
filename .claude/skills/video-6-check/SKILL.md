---
name: video-6-check
description: Job 6 of the video edit. Make Claude actually watch the rendered video frame by frame in two passes - motion problems first (plays twice, flashes by, text late, pops on), then the speaker (graphic over face, word said twice, lips out of sync) - fix only the broken seconds, and turn every user note into a rule in the right skill. Use for "check my video", "review the edit", or step 6 of /make-my-video.
---

# Job 6 - The check

Ask Claude "does this look good?" and it says yes - it has not watched anything, it only
read the files that made the video. So make Claude **look at the frames**.

## What the user says
"Watch my finished video frame by frame. First, check the motion: a graphic that plays twice, a graphic that flashes by too fast, and text that shows up after I've already said it. Then check me: a graphic that covers my face, a word I said twice, and lips that don't match my voice."
And for every note: **"Fix it and then update the rule in my skill so this mistake never happens again."**

## Steps
1. **Make frame sheets + automatic flags:**
   `python3 <skill>/scripts/frame_sheets.py final/<file>.mp4 check/ --fps 4 --beatmap work/beat-map.json`
   - `check/sheet_###.png`: timestamped frames (4 per second by default, 24 per sheet).
   - `check/events.txt`: hard visual changes, `FLASH?` (two changes < 0.5s apart), and for every graphic entrance `POPS ON` (changed in one frame) vs `eases in`.
   Also in Hyperframes: `npx hyperframes snapshot --review` (scene starts/middles, every cut, phone-width frames).
2. **Pass 1 - motion only.** Read every sheet in order and the flags. Look for: a graphic that plays twice; a graphic on screen too briefly to read (< ~1.5s for a few words); text arriving after the word was said (compare with `work/words.cut.json`); a graphic popping on instead of easing in; anything flickering. Zoom into any doubt: `frame_sheets.py final/<file>.mp4 check/zoom --window <t-0.5> <t+1> --fps 25`.
3. **Pass 2 - the speaker only.** Look again at the same sheets for: a graphic covering the face; a word said twice (also search `words.cut.json` for repeated adjacent words); lips not matching the voice - zoom at hard consonants (`--window`, `--fps 25`, plus `/video-1-cut` `probe_av.py --sheet`).
   Two passes on purpose: hunting for everything at once is how things get missed.
4. **Report** a numbered list: `time | problem | which job caused it | fix`. Knowing which job made each mistake tells you exactly which step to redo.
5. **Fix only what is broken.** Fix at the source (Hyperframes composition / cut plan / mix), re-render just that window, and splice it in so everything else stays identical:
   `python3 <skill>/scripts/splice.py final/<file>.mp4 <fixed render>.mp4 <start> <end> final/<file>_v2.mp4 [--fixed-offset 0]`
   Re-run step 1 on the spliced window to confirm.
6. **Notes become rules.** For every problem found here or noted by the user: fix it, then append the rule to the `## Rules learned` of the job skill that caused it (and change its script if the rule is checkable). Commit the skill change.

## What the check cannot do (tell the user)
- It only looks at pictures, so it **cannot hear** a bad sound: the user listens once with headphones.
- It does not know their brand: colors, fonts and taste stay theirs to pick.

## Show the user
The problem list with what was fixed, the rules added, and the final file.
**Stop for the final OK.**

## Rules learned
<!-- Append: - rule (from <video>, <date>) -->
- A full-screen graphic must fade in, never pop on. (from source workflow demo)
