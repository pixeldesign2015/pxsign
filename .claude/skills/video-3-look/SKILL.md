---
name: video-3-look
description: Job 3 of the video edit. Turn 2-4 reference screenshots (and 2-4 reference motion clips) into a saved design system - one accent color, two fonts, spacing, and how graphics move - then prove it with three test stills on real frames. Use for "set my look", "design system for my videos", "make my graphics match my style", or step 3 of /make-my-video.
---

# Job 3 - Your look

AI graphics look like everyone else's - and different from each other inside one video -
because Claude has never seen what the user thinks looks good, so it picks safe colors and
a default font (= a free template). Taste cannot be written as rules, so **show** it:
screenshots of designs they love. Then save the look **once** as a design system that
every graphic in every video reads.

## Reuse first
If `.claude/video-library/design-systems/` already has a system and the user did not ask
for a new look, use it and skip to "Show the user" with its existing test stills. A user
can have several looks (e.g. `main`, `shorts-bold`).

## What the user says
1. "Here are screenshots of designs I love. Describe the colors, the fonts, and the mood you see before you build anything."
2. "Save that look as my design system. One accent color, two fonts, and the spacing every graphic should use."
3. "Make three test stills on frames from my video: a title, a big number, and a list of three things."
4. Motion: "Here are videos of motion I like. Add how they move to my design system."

## Steps
1. **Get references.** 2-4 still screenshots (Pinterest, Dribbble, any site). If the user has none, ask for them; do not invent a look. If they have a brand guide, its colors/fonts win.
2. **Describe before building.** Write back: palette (with hex), type (display + text font, weights, case), surfaces (flat / glass / paper / outline), corner radius, shadow, density, mood in 3 words. Wait for corrections - fixing one sentence is cheaper than rebuilding graphics.
3. **Save the design system** to `.claude/video-library/design-systems/<name>/` from `templates/`:
   - `DESIGN.md` - the description above + do/don't list + where graphics may sit (never over the face).
   - `tokens.css` - CSS custom properties: exactly **one accent**, neutrals, **two fonts**, a spacing scale, radius, shadow/glass, and motion tokens.
   - `assets/fonts/` - font files for any non-bundled family (Hyperframes resolves only bundled fonts by name; others need `@font-face` to a file).
4. **Motion references.** For 2-4 short clips of motion they like: extract frames with `ffmpeg -i clip.mp4 -vf fps=10,scale=480:-2,tile=6x3 ref_%02d.png` and look at them. Write the motion section: entrance type, distance, duration, easing, stagger, exit. **Default when nothing is given:** a graphic fades in or slides a short distance **once**, finishing just before the word it matches (0.4s in `power2.out`, 0.35s out `power2.in`). No bounce, no spin, no looping.
5. **Three test stills** on real frames of `work/cut.mp4`: a title, a big number, a list of three. Build them as the first Hyperframes graphics (see `/video-4-motion` for the project setup) and snapshot them with `npx hyperframes snapshot --at <t1>,<t2>,<t3>`. Look at each yourself before showing.
6. **One note at a time.** Apply each user note separately and re-snapshot, so it is clear which change helped. Every change goes into `tokens.css`/`DESIGN.md`, never into a single graphic.

## Show the user
The three stills + the 5-line description. **What to look for:** does it feel like *them*, is it premium or "template", is text readable on a phone.
**Stop for OK.**

## Rules learned
<!-- Append: - rule (from <video>, <date>) -->
- Never fix a graphic by hand: change the design system and rebuild from it. (from source workflow)
- "Plain white and gray cards with one blue" was rejected as too basic - always start from the user's screenshots, not a default. (from source workflow)
