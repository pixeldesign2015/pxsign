---
name: make-my-video
description: Edit a raw talking-to-camera recording into a finished video (YouTube long-form, Shorts, Reels) in six jobs, one at a time - cut, beat map, look, motion graphics, B-roll/effects/sound, and a frame-by-frame self-check - stopping for the user's OK after every job. Use whenever the user says "edit my video", "make my video", "cut my video", "video edit", or hands over raw footage to be edited.
---

# Make My Video - the six-job edit

Never edit a whole video from one prompt. "Cut my mistakes, add motion graphics, add
sound effects and make it look good" is six jobs at once, and when it comes back wrong
nobody can tell which job failed. Do **one job at a time**, in order, and **stop for the
user's OK after every job**, so nothing is built on top of a mistake they have not seen.

| # | Job | Skill | Runs on | Output the user approves |
|---|-----|-------|---------|--------------------------|
| 1 | The cut - remove mistakes, retakes, long pauses | `/video-1-cut` | rules (scripts) + Claude picks takes | `work/cut.mp4` |
| 2 | The beat map - plan which graphic goes where | `/video-2-beat-map` | rules | `work/beat-map.md` |
| 3 | The look - colors, fonts, spacing, motion style | `/video-3-look` | taste (screenshots) | 3 test stills |
| 4 | The motion - storyboard stills, then animate | `/video-4-motion` | Hyperframes | storyboard, then graphic #1, then all |
| 5 | B-roll, effects and sound | `/video-5-broll-fx-sound` | mixed | B-roll list + cost, then mix |
| 6 | The check - Claude watches the finished video | `/video-6-check` | frame sheets | problem list + fixes |

Every job also works on its own. If the user only wants clean cuts, stop after Job 1.

## Who decides what

- **Scripts** do the things that are identical every time (transcribe, cut, mix, loudness, frame sheets). They cost almost no tokens. Run them; do not re-implement them inline.
- **Claude** decides what needs judgment: which take to keep, which beat earns a graphic, how a graphic is built, what the check found.
- **The user** decides taste: whether a look feels premium, their brand colors and fonts, and the final OK. They also listen once with headphones (the check cannot hear).

## Step 0 - Set up (every new video)

1. Get the raw file. In a cloud session it must be uploaded into the session, pulled from a connected drive (e.g. Google Drive connector), or read from the user's computer via Remote Control. Never assume a path.
2. Create the project folder (never commit it, it is in `.gitignore`):
   ```
   video-projects/<slug>/
     raw/        original recording(s) - NEVER modified
     work/       words.json, transcript.txt, cut-plan.json, cut.mp4, beat-map.json/md
     edit/       the Hyperframes project (graphics, captions, B-roll, audio tracks)
     broll/      stock, screen recordings, AI clips
     audio/      clean voice, music, sfx
     check/      frame sheets and events from Job 6
     final/      rendered outputs (16x9 and/or 9x16)
     PROGRESS.md job checklist: status, what the user approved, open notes
   ```
3. Ask (once, only what is not already known): target formats (YouTube 16:9, Shorts/Reels 9:16, or both), which jobs to run (default: all six), and which design system to use if `.claude/video-library/design-systems/` has more than one.
4. Preflight (`bash .claude/skills/make-my-video/scripts/preflight.sh`): ffmpeg, Python, Node >= 22.19, a Whisper engine, Hyperframes. Install what is missing. Whisper downloads a model the first time: faster-whisper needs `huggingface.co`, openai-whisper needs `openaipublic.azureedge.net`. In a cloud session with limited network, request that host through the environment tools rather than giving up.

## Running the jobs

For each job N:
1. Mark it `in progress` in `PROGRESS.md`.
2. Invoke the job's skill and follow it exactly.
3. Show the user the job's output (send the file / stills) and tell them **what to look for** (each skill lists this).
4. **Stop and wait for their OK.** Do not start job N+1 in the same turn.
5. On a note: fix it, then **update the rule** in that job's skill (`## Rules learned`) so the mistake never happens again (see "Notes become rules" below). Show the fix, wait again.
6. On OK: mark it `approved` in `PROGRESS.md` with the date and any decisions, then go to the next job.

If the user says "just run it all", still pause at the two expensive gates: the storyboard
(before anything is animated) and the AI-clip cost list (before any credits are spent).

## Notes become rules

When the user gives a note, say: "Fixed. I'm also adding this rule to `<skill>` so it does
not come back." Then append one line to that skill's `## Rules learned` section:
`- <rule in one sentence> (from <video slug>, <date>)`. Keep rules short and testable.
If a rule can be enforced by a script (a number, a threshold, a check), change the script
too. Commit and push the skill change on the working branch so the next session has it.

## Reuse before you build

Before building any graphic, run `python3 .claude/skills/video-4-motion/scripts/library.py find "<what it is>"`.
Reuse and adapt what fits; build new only when nothing fits, then save it to the library.
Every video gets faster and cheaper this way.

## Finish

1. Render finals to `final/` (one per format). Loudness is set in Job 5 (-14 LUFS, -1 dBTP).
2. Run Job 6 on every final.
3. Tell the user: final length vs raw length, what each job did in one line each, rules added to skills this time, and that they should listen once with headphones.
4. Save new graphics to the library, commit library + skill changes (never the videos).

## Rules learned
<!-- Job-level rules that are not specific to one job. Append: - rule (from <video>, <date>) -->
- Never start a job before the previous one is approved. (from source workflow)
