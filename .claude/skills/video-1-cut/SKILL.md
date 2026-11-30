---
name: video-1-cut
description: Job 1 of the video edit. Make a word-level Whisper transcript, find mistakes, retakes and pauses over 0.5s, keep the last clean take of every line, fix picture/sound sync, and cut with FFmpeg into a new file. Also swaps in a re-recorded single line. Use for "cut my video", "remove my mistakes", "clean up the pauses", or as step 1 of /make-my-video.
---

# Job 1 - The cut

Claude cannot hear the video; it can only read text. So the cut starts with a
**word-level transcript** (every word with the second it starts), and from that the cut
is simple: find mistakes, retakes and long pauses, keep the **last clean take** of every
line, cut everything else. The original file is never touched.

## What the user says (from the source workflow)
- One-time: "Install Whisper and FFmpeg so you can transcribe and cut my videos."
- Every video: "Make a word-level transcript of this video with Whisper. Find my mistakes, my retakes, and any pauses longer than half a second. Keep the last clean take of each line. Cut everything else out with FFmpeg and save it as a new file so my original stays safe."
- Pickup: "Swap this new take in for the old line."

## Steps (scripts in `scripts/`, run from the project folder)

1. **Sync check first (every video, before any edit).** The camera picture can run slightly behind the sound, making the mouth look late.
   `python3 <skill>/scripts/probe_av.py raw/<file>`
   - If it suggests an offset, use it. If it says ~0 but this camera is known to lag, use the saved per-camera value from `## Rules learned`. To measure by eye: pick a hard "p"/"b" word or a clap from `work/words.json` and run `probe_av.py raw/<file> --sheet work/sync.png --at <second>`, look at when the lips close vs. the waveform spike (frames are 40ms apart). Save the camera's number as a rule.
2. **Transcribe:** `python3 <skill>/scripts/transcribe.py raw/<file> work/` (default model `small.en`; use `medium.en` for accents/noisy audio, `--language xx` for non-English).
3. **Draft the cut plan:** `python3 <skill>/scripts/find_cuts.py work/words.json raw/<file> work/cut-plan.json --pause 0.5`
4. **Review the plan yourself (judgment step).** Read `work/transcript.txt` and `work/cut-plan.json` together. Fix anything the script got wrong:
   - A retake the script missed (a line restarted mid-way, reworded, or more than 3 lines later). Keep the LAST clean take.
   - A "retake" that is really intentional repetition (e.g. a deliberate callback) - set `keep: true`.
   - Stumbles inside a line (a word repeated, "the the") - split the segment at word times and drop the stumble.
   - Off-script chatter at start/end ("is this recording?") - cut.
   - Set `"av_offset"` from step 1.
   Write a one-line `why` for every change.
5. **Cut:** `python3 <skill>/scripts/apply_cuts.py work/cut-plan.json work/cut.mp4 --words work/words.json`
   Produces `work/cut.mp4`, `work/cut-map.json`, `work/words.cut.json` (words re-timed to the cut, used by Job 2).
6. **Spot-check before showing:** run `/video-6-check`'s `frame_sheets.py work/cut.mp4 check/cut --fps 1` only if something looks off; otherwise report.

## Pickup line (re-record one line, not the whole video)
1. Transcribe the pickup: `transcribe.py raw/pickup.mp4 work/pickup/`.
2. In `cut-plan.json` set the old line `"keep": false` and insert right after it:
   `{"id": "P001", "source": "raw/pickup.mp4", "start": <first word>, "end": <last word>, "text": "...", "keep": true, "why": "pickup replaces L014"}`
3. Re-run step 5. Match levels in Job 5 (the pickup may be quieter).

## Show the user
"Cut done: raw X:XX -> cut Y:YY (Z% removed). I cut N retakes, M pauses, K filler lines."
List the retakes with the take you kept. Send `work/cut.mp4`.
**What to look for:** a missing word at a join, a cut in the middle of a breath that sounds clipped, lips that look late.
**Stop for OK.**

## Rules learned
<!-- Append: - rule (from <video>, <date>). Per-camera sync offsets go here. -->
- Always run the picture/sound sync check before cutting; it is the fix that is easy to forget. (from source workflow)
- Keep the last clean take, never the first. (from source workflow)
