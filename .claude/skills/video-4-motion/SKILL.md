---
name: video-4-motion
description: Job 4 of the video edit. Build the beat map's graphics with HeyGen's Hyperframes - first a storyboard of stills on the real frames for approval, then ONE animated graphic to check, then the rest in parallel with subagents - reusing the graphics library first. Use for "build my motion graphics", "animate the graphics", or step 4 of /make-my-video.
---

# Job 4 - Motion graphics

Fixing a graphic that is already animated means building and rendering it again. So:
**stills first, one animation second, everything else last.**

Tool: **Hyperframes** (free, open source, from HeyGen). It turns a web page into a moving
graphic, and Claude is already good at web pages. It installs its own Claude skills -
**follow `/hyperframes` for the composition contract** (clips, `data-start`/`data-duration`,
paused GSAP timelines, fonts, asset paths). This skill only sets the order of work.

## What the user says
- One-time: "Install hyperframes and build the first graphic so I can check it."
- "Make a still of every graphic in my beat map on the real frame of my video with my words written underneath."
- "Now build the rest of the graphics at the same time."

## Setup (once per machine/session)
```
npm install -g hyperframes        # Node >= 22.19 and FFmpeg required
npx hyperframes skills            # installs /hyperframes, /hyperframes-cli, /media-use
npx hyperframes doctor
```
Per video: `npx hyperframes init edit --skip-skills --skill=hyperframes` inside the project
folder; copy `work/cut.mp4` to `edit/assets/` and the design system's `tokens.css` + fonts
in. The root composition holds the cut video as the base layer (with its sound) and one
sub-composition per graphic beat, timed from `beat-map.json`. Overlay placement and timing
defaults: `/hyperframes` -> `references/overlays.md` (cards over talking-head footage).

## Steps
1. **Library first.** For each graphic beat: `python3 <skill>/scripts/library.py find "<kind> <on_screen_text>"`. Reuse + adapt what fits (change text, keep the design system). Note which beats are reused vs new.
2. **Storyboard (stills, no animation).** Pose every graphic at its key moment on the real frame, then follow `/hyperframes` `references/storyboard.md`: `npx hyperframes snapshot --at <every graphic's 'at' second> --no-end -o boards/stills`, and write `boards/storyboard.html` with the spoken words under each still. Look at every still yourself first:
   - a graphic covering the face (people lean - check the actual frame, not the center),
   - text running off an edge or under platform UI (bottom 20% on Shorts/Reels),
   - anything that breaks the design system.
   **Stop for OK on the storyboard.** Notes change only those stills.
3. **Motion style.** Use the design system's motion section. If it has none, ask for 2-4 reference clips (see `/video-3-look` step 4) - otherwise Claude's default is fast and bouncy, which is wrong here.
4. **Build ONE graphic** fully animated (pick the most complex one). `npx hyperframes check`, then `npx hyperframes snapshot --range <start>,<end> --frames 8` around its entrance and look. Render a short preview of just that window and send it. If the same mistake were in six graphics you'd fix six; in one, you fix one. **Stop for OK.**
5. **Build the rest in parallel.** Split the remaining graphics across subagents (Agent tool, 3-6 graphics each). Give each: the design system path, the approved graphic as the reference, its beats from `beat-map.json`, and the Hyperframes contract. Then `npx hyperframes check` on the whole project and `npx hyperframes snapshot --review`; fix every problem before showing.
6. **Save to the library:** every new graphic the user approved: `python3 <skill>/scripts/library.py save edit/compositions/<file-or-dir> <name> --kind <kind> --tags "..." --desc "..." --from-video <slug>`.

## Show the user
Storyboard (step 2), then graphic #1 (step 4), then a preview render of the whole video with graphics.
**What to look for:** a graphic covering the face, text off an edge, a graphic arriving after the word, anything that plays twice.

## Rules learned
<!-- Append: - rule (from <video>, <date>) -->
- Approve stills before anything moves. (from source workflow)
- Check stills against the actual frame - the speaker leaning right put cards on their glasses. (from source workflow)
- A graphic arrives once, just before its word: fade or short slide, never bouncy. (from source workflow)
