---
name: video-5-broll-fx-sound
description: Job 5 of the video edit. Add B-roll for every picturable line (free stock, a real website screen recording with zoom and a labelled box, or an AI clip via Higgsfield only after showing the cost), add effects described by feel, then sound - Auphonic voice cleanup, soft SFX only when a graphic arrives, music that ducks under the voice, and final loudness for YouTube/Instagram. Use for "add b-roll", "add effects", "fix the audio", "add music", or step 5 of /make-my-video.
---

# Job 5 - B-roll, effects and sound

When the speaker says "a coffee bar at 6am" and the screen shows only their face, the
viewer hears about it and never sees it. B-roll fixes that. Then effects keep a talking
head from looking the same first second to last, and sound sits under it all - felt,
never noticed.

## 5a. B-roll
**User says:** "Find every line in my beat map that names something the viewer can picture and get a B-roll clip for each one."

1. List every beat with `trigger: picture` or a `broll` note in `work/beat-map.json`.
2. For each, pick the source, in this order:
   1. **A real website** when a real site/product is named - the viewer wants the exact page:
      `node <skill>/scripts/record_site.mjs --url <url> --target "<css or text=...>" --label "<2-3 words>" --out broll/<id>.webm`
      (opens, scrolls slowly to the part, zooms in, draws a box with a short label). Convert: `ffmpeg -i broll/<id>.webm -c:v libx264 -pix_fmt yuv420p -r 30 broll/<id>.mp4`. For a whole-site visual pack, `npx hyperframes capture <url>` also exists.
   2. **Free stock** (Pexels / Pixabay / the user's own library). Use `/media-use` from Hyperframes if installed. Download only what the network allows; otherwise list exact search terms for the user.
   3. **AI clip** only for lines no real clip can show (e.g. "your business growing every month"). Use Higgsfield (credits per prompt). **User says:** "For lines no real clip can show, write a Higgsfield prompt for each one. Show me the list and the cost before you make anything. Then make one clip first so I can check it." -> write `broll/ai-prompts.md` (beat, prompt, length, est. credits), **stop for OK on cost**, make ONE, show it, then the rest.
   A real clip beats an AI clip when one fits (free, and it looks real because it is). One or two AI clips per video, not one per line.
3. Place B-roll in the Hyperframes project at the beat times. The voice keeps playing under B-roll (B-roll `<video>` is muted).

## 5b. Effects - ask by feel, not by name
Describe the feel the way you'd brief a human editor, e.g.:
- "Put big text on the wall behind my head with me standing in front of it." (needs a person matte)
- "When I list three things, make three cards fly out from behind me, one on each word."
- "Show captions on only the keywords."
- "When I say a big number, make it roll up digit by digit."
Before building an effect, check the library (`/video-4-motion` `library.py find`) and the Hyperframes registry (`npx hyperframes add <name>`; search via `/hyperframes-registry`). Grades/grain/blur on footage go through `npx hyperframes media-treatment`, not CSS filters. Save every new approved effect to the library - it becomes the user's effects pack.

## 5c. Sound - three prompts
1. **"Clean up my voice with Auphonic."** (removes hiss/hum, evens loud and quiet words; paid API.) Extract the voice from the cut: `ffmpeg -i work/cut.mp4 -vn -ac 1 -ar 48000 audio/voice_raw.wav`, then `python3 <skill>/scripts/auphonic.py audio/voice_raw.wav audio/voice_clean.wav`. In a cloud session, request the credential for `auphonic.com` (request_credential) - never ask for the key in chat. No account: skip and say so.
2. **"Add a soft sound effect only when a graphic arrives and keep everything else silent."** Build `audio/sfx.json` from beat-map graphic `at` times minus the entrance duration: `[{"at": 12.25, "file": "audio/sfx/soft-whoosh.wav"}]`. Soft only (whoosh, tick, pop at low level). No SFX on face beats.
3. **"Add music under my voice that gets quieter when I talk and set the final loudness for YouTube and Instagram."**
   `python3 <skill>/scripts/mix_audio.py --voice audio/voice_clean.wav --duration <final seconds> --music audio/music.mp3 --sfx audio/sfx.json --out audio/mix.wav`
   (music ducks under the voice via sidechain; final -14 LUFS, -1 dBTP). Put `audio/mix.wav` as the film's audio in Hyperframes (mute the cut video's own sound), or mux onto a render: `mix_audio.py --mux final/edit.mp4 --audio audio/mix.wav --out final/edit_mixed.mp4`.
Rule of thumb: **if you can pick out a sound effect while they're talking, it's too loud.** Lower `--sfx-db` (default -16) or per-effect `db`.

## Show the user
B-roll list with sources (and the AI cost list before spending), then a render with B-roll, effects and the mix.
**What to look for:** B-roll that doesn't match the line, an effect that distracts, any sound effect they can consciously hear.
**Stop for OK.** Remind them: listen once with headphones - the check in Job 6 cannot hear.

## Rules learned
<!-- Append: - rule (from <video>, <date>) -->
- Show the AI clip list and cost before generating anything; make one first. (from source workflow)
- Real clip over AI clip whenever one fits; at most one or two AI clips per video. (from source workflow)
- Sound effects only when a graphic arrives; everything else silent. (from source workflow)
