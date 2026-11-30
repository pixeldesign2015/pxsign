#!/usr/bin/env python3
"""Job 2 - Check a beat map before any graphic is built.

Checks:
  1. Every beat has a view: face | small | full  (small = graphic over the face,
     full = full-screen graphic) and every graphic beat has a `reason` and a
     `trigger` of number | list | picture.
  2. NUMBER MATCH: every number said in a graphic beat appears on screen, and a
     list graphic has as many items as the number said ("three steps" -> 3 items).
     (Origin: a test video said "three steps" and showed six boxes.)
  3. Beats are in order, do not overlap, and cover the video.
  4. Graphic share of runtime. Target about 25%; warn above 40% (busy = cheap).

Usage:
  python3 check_beatmap.py WORK_DIR/beat-map.json [--duration SECONDS]
Exit code 1 when an error is found, so it can gate the next step.
"""
import argparse
import json
import re
import sys

NUM_WORDS = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
    "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14,
    "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20,
    "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90,
    "hundred": 100, "thousand": 1000, "million": 1000000, "billion": 1000000000,
}
LIST_NOUNS = r"(steps?|things?|jobs?|ways?|tools?|tips?|reasons?|mistakes?|rules?|parts?|stages?|options?|layers?|prompts?|skills?|moves?)"


def numbers_in(text):
    """Return the set of numbers mentioned, as normalized strings."""
    t = text.lower().replace(",", "")
    found = set()
    # "1.4 billion", "$445", "10k": keep the digits as written, drop the magnitude word.
    for m in re.finditer(r"\$?(\d+(?:\.\d+)?)(?:\s*(?:thousand|million|billion|k|m|b)\b)?", t):
        found.add(m.group(1))
    t = re.sub(r"\d+(?:\.\d+)?\s*(?:thousand|million|billion|k|m|b)?\b", " ", t)
    toks = re.findall(r"[a-z]+", t)
    i = 0
    while i < len(toks):
        if toks[i] in NUM_WORDS:
            val, cur = 0, 0
            while i < len(toks) and (toks[i] in NUM_WORDS or toks[i] == "and"):
                if toks[i] == "and":
                    i += 1
                    continue
                n = NUM_WORDS[toks[i]]
                if n >= 100:
                    cur = max(cur, 1) * n
                    if n >= 1000:
                        val += cur
                        cur = 0
                else:
                    cur += n
                i += 1
            found.add(str(val + cur))
        else:
            i += 1
    return found


def list_count(text):
    m = re.search(r"\b(\d+|" + "|".join(k for k, v in NUM_WORDS.items() if v <= 20) + r")\s+(?:\w+\s+)?" + LIST_NOUNS + r"\b", text.lower())
    if not m:
        return None
    w = m.group(1)
    return int(w) if w.isdigit() else NUM_WORDS[w]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("beatmap")
    ap.add_argument("--duration", type=float)
    a = ap.parse_args()

    bm = json.load(open(a.beatmap))
    beats = bm["beats"]
    dur = a.duration or bm.get("duration") or (beats[-1]["end"] if beats else 0)
    errors, warns = [], []
    graphic_time = 0.0
    prev_end = 0.0

    for b in beats:
        bid = b.get("id", "?")
        view = b.get("view")
        if view not in ("face", "small", "full"):
            errors.append(f"{bid}: view must be face|small|full, got {view!r}")
        if b["start"] < prev_end - 0.05:
            errors.append(f"{bid}: overlaps previous beat ({b['start']:.2f} < {prev_end:.2f})")
        if b["start"] > prev_end + 1.0:
            warns.append(f"{bid}: {b['start'] - prev_end:.1f}s gap before this beat")
        prev_end = b["end"]
        if view in ("small", "full"):
            graphic_time += b["end"] - b["start"]
            g = b.get("graphic") or {}
            if not b.get("reason"):
                errors.append(f"{bid}: graphic beat has no reason")
            if b.get("trigger") not in ("number", "list", "picture"):
                errors.append(f"{bid}: graphic needs trigger number|list|picture (got {b.get('trigger')!r}) - otherwise keep it on the face")
            screen = " ".join(g.get("on_screen_text", []))
            said = numbers_in(b.get("text", ""))
            shown = numbers_in(screen)
            missing = said - shown
            if missing:
                errors.append(f"{bid}: said {sorted(missing)} but on-screen text {screen!r} does not show it")
            extra = shown - said
            if extra:
                warns.append(f"{bid}: screen shows {sorted(extra)} which was not said")
            n = list_count(b.get("text", ""))
            items = g.get("items")
            if n is not None and items is not None and len(items) != n:
                errors.append(f"{bid}: said {n} items but graphic lists {len(items)}")
        elif b.get("graphic"):
            warns.append(f"{bid}: view is face but a graphic is defined")

    if dur and abs(prev_end - dur) > 1.0:
        warns.append(f"beats end at {prev_end:.1f}s but video is {dur:.1f}s")
    share = graphic_time / dur if dur else 0
    print(f"{len(beats)} beats, graphics on screen {share * 100:.0f}% of {dur:.1f}s (target ~25%)")
    if share > 0.40:
        warns.append(f"graphics cover {share * 100:.0f}% - too busy, move weak beats back to face")
    for w in warns:
        print("WARN ", w)
    for e in errors:
        print("ERROR", e)
    if errors:
        sys.exit(1)
    print("OK - beat map passes")


if __name__ == "__main__":
    main()
