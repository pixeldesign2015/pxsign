# Video editing with Claude: step-by-step guide

Source: *"Give Me 19 Minutes and I'll Make You Disgustingly Good at Video Editing with Claude"*
(Duncan Rogoff, youtu.be/52beXO-k4lA, 18:53). I built this from the full transcript and the
video's storyboard frames. It is the playbook for you and me: what you say, what I do, and
what you check at each step.

**The core idea:** one prompt ("cut my mistakes, add graphics, add sound, make it look good")
is really **six jobs**. Claude does not know which parts are mistakes or what design you
like, so it guesses on all six, and you can't tell which job went wrong. Give Claude **one
job at a time**, approve each one, and save the process as skills.

**Three free tools do the core work** (I run them, you never open them):
Whisper (speech to text, with the exact second of every word), FFmpeg (cuts and joins
video), and Hyperframes from HeyGen (HTML to motion graphics).

**Rules vs taste:** some jobs run on rules (the cut). Others run on taste (graphics), which
can't be written as rules, so you **show** Claude screenshots and clips you like.

---

## How to start

Say **"edit my video"** (or `/make-my-video`) and give me the raw file (upload it, point me to
it in Google Drive, or connect your computer). I'll set up `video-projects/<name>/`, check the
tools, and ask only: which formats (YouTube 16:9, Shorts/Reels 9:16, or both) and which
jobs (default: all six). **After every job I stop and wait for your OK.**

Each job works on its own. Want only clean cuts? Say "just cut my video" (`/video-1-cut`).

---

## Step 1 - The cut (`/video-1-cut`)

**You say:** "Make a word-level transcript of this video with Whisper. Find my mistakes, my retakes, and any pauses longer than half a second. Keep the last clean take of each line. Cut everything else out with FFmpeg and save it as a new file so my original stays safe."

**I do:**
1. Check whether the picture runs behind the sound (lips look late) and fix it before cutting. *This is the fix the video's author kept forgetting until it went into the skill.*
2. Make the word-level transcript (`transcribe.py`).
3. Draft the cut: pauses over 0.5s, retakes, filler (`find_cuts.py`), then read it myself and fix the judgment calls (which take is clean).
4. Cut into `work/cut.mp4` (`apply_cuts.py`). Your original is never touched.

**You check:** a missing word at a join, a clipped breath, lips that look late.
**Fixing one line?** Record only that line and say "swap this new take in for the old line."

## Step 2 - The beat map (`/video-2-beat-map`)

**You say:** "Make a beat map of my cut video. For each beat, say if it's just my face, a small graphic, or a full screen graphic. Only give a beat a graphic if I say a number, a list, or something you can picture and write down the reason for each one. Then check that every number I say matches the number on screen."

**I do:** split the video into beats, pick face / small / full for each with a reason, then run
`check_beatmap.py`. It fails if you say "three steps" and the screen would show six boxes,
and it warns if graphics cover more than 40% of the video (target is about 25%).

**You check:** the table in `beat-map.md`. Look for a graphic you don't want, a moment that needs one, and any number that doesn't match.
*Fewer graphics feel premium. Calm edits attract the buyer who pays more. That's the author's view, so test it on your channel.*

## Step 3 - Your look (`/video-3-look`), done once and reused

**You say:**
1. "Here are screenshots of designs I love. Describe the colors, the fonts, and the mood you see before you build anything." (2-4 screenshots from Pinterest, Dribbble, any site)
2. "Save that look as my design system. One accent color, two fonts, and the spacing every graphic should use."
3. "Make three test stills on frames from my video: a title, a big number, and a list of three things."
4. "Here are videos of motion I like. Add how they move to my design system." (2-4 short clips)

**I do:** describe the look back to you first (fixing one sentence is cheaper than rebuilding
graphics), then save `DESIGN.md` + `tokens.css` in `.claude/video-library/design-systems/`.
Every graphic in every video reads that file. I apply **one note at a time** so you can see
which change helped.

**You check:** does it feel like you? Premium, or like a template? Can you read it on a phone?
*From then on, no graphic is fixed by hand. Change the design system and I rebuild from it.*

## Step 4 - Motion graphics (`/video-4-motion`)

**You say:**
- "Make a still of every graphic in my beat map on the real frame of my video with my words written underneath." (the storyboard)
- "Install hyperframes and build the first graphic so I can check it."
- "Now build the rest of the graphics at the same time."

**I do:**
1. Look in your **graphics library** first and reuse what fits.
2. Make the **storyboard**: a still of each graphic on the real frame. You approve it before anything moves.
3. Animate **one** graphic. You check it. (A mistake copied into six graphics means six fixes; caught in one, it's one fix.)
4. Build the rest **in parallel** with helper agents, run Hyperframes' checks, and save new graphics to the library.

**You check:** stills first: a graphic covering your face (people lean!), text off the edge.
Then the motion: one calm fade or short slide that lands just before the word. Never bouncy.

## Step 5 - B-roll, effects and sound (`/video-5-broll-fx-sound`)

**You say:** "Find every line in my beat map that names something the viewer can picture and get a B-roll clip for each one."

**B-roll sources, in order:**
1. **A real website** when you name one. I record it scrolling to the part, zoom in, and box it with a label (`record_site.mjs`).
2. **Free stock** clips.
3. **AI clips (Higgsfield)**, only for things no real clip can show. "Show me the list and the cost before you make anything. Then make one clip first so I can check it." Use at most one or two per video.

**Effects:** describe the feel, not the effect name: "big text on the wall behind my head",
"three cards fly out from behind me, one on each word", "captions on only the keywords",
"make the number roll up digit by digit". Each one gets saved to your effects pack.

**Sound, in three prompts:**
1. "Clean up my voice with Auphonic." (paid API, cheap)
2. "Add a soft sound effect only when a graphic arrives and keep everything else silent."
3. "Add music under my voice that gets quieter when I talk and set the final loudness for YouTube and Instagram." (`mix_audio.py`: music ducks under your voice, final level -14 LUFS)

**You check:** if you can pick out a sound effect while you're talking, it's too loud.

## Step 6 - The check (`/video-6-check`)

**You say:** "Watch my finished video frame by frame. First, check the motion: a graphic that plays twice, a graphic that flashes by too fast, and text that shows up after I've already said it. Then check me: a graphic that covers my face, a word I said twice, and lips that don't match my voice."

**I do:** turn the video into timestamped frame sheets and auto-flag flashes and graphics that
pop on instead of fading in (`frame_sheets.py`). I go through the sheets twice, once for motion
and once for you, then fix **only the broken seconds** and splice them in (`splice.py`).

**For every note, you say:** "Fix it and then update the rule in my skill so this mistake never
happens again." I add it to that job's `## Rules learned`, so you give each note once, ever.

**You check:** listen once **with headphones**. The check only sees pictures; it can't hear.

---

## Making it repeatable (already done in this repo)

- Each job is a **skill** (`/video-1-cut` ... `/video-6-check`), and `/make-my-video` runs them in order, stopping for your OK after each.
- Every step that is the same every time is a **script** (transcribe, cut, number check, website recording, mix, frame sheets, splice). Scripts cost almost no tokens.
- Choosing takes stays with Claude. Deciding whether it feels premium stays with you.
- **Graphics library** (`.claude/video-library/graphics/`): every approved graphic is saved and reused, so each video gets faster and cheaper.

## Cost and expectations

The author's first full edit (12+ min raw down to under 10 min) used about 1.4 billion tokens
(about $445 at API prices; he ran it on a Max plan). Doing it by hand takes him 3 days to a week.
Later videos were much cheaper, because of the library and the rules. Your first video will
have a few mistakes. The point is knowing **which job** made each one, so you know which step to redo.
