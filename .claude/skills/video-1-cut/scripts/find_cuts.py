#!/usr/bin/env python3
"""Job 1b - Draft the cut plan from words.json.

Rules (from the workflow):
  * cut every pause longer than --pause seconds (default 0.5)
  * find mistakes / retakes (the same line said again) and keep only the LAST clean take
  * drop lines that are only filler ("um", "uh", "okay so")

The script makes a DRAFT. Claude then reads cut-plan.json + transcript.txt and
fixes any keep/cut decision that needs judgment (choosing the take is Claude's job,
not the script's). Each segment carries a `why` so decisions stay explainable.

Usage:
  python3 find_cuts.py WORK_DIR/words.json SOURCE_VIDEO WORK_DIR/cut-plan.json [--pause 0.5]
"""
import argparse
import json
import re
from difflib import SequenceMatcher

FILLERS = {"um", "uh", "erm", "ah", "hmm", "mm", "okay", "ok", "so", "like", "right", "yeah", "alright"}


def norm(text):
    return re.sub(r"[^a-z0-9' ]", "", text.lower()).split()


def phrases(words, gap):
    out, cur = [], []
    for w in words:
        if cur and w["start"] - cur[-1]["end"] > gap:
            out.append(cur)
            cur = []
        cur.append(w)
    if cur:
        out.append(cur)
    return out


def is_retake_of(earlier, later):
    """True when `later` looks like another attempt at `earlier`."""
    a, b = norm(earlier), norm(later)
    if not a or not b:
        return False
    k = min(len(a), len(b), 6)
    head = SequenceMatcher(None, a[:k], b[:k]).ratio()
    whole = SequenceMatcher(None, a, b[: len(a) + 2]).ratio()
    # Same opening words, or the earlier line is mostly contained in the later one.
    return (k >= 2 and head >= 0.8) or whole >= 0.7


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("words")
    ap.add_argument("source")
    ap.add_argument("out")
    ap.add_argument("--pause", type=float, default=0.5)
    ap.add_argument("--pad", type=float, default=0.08, help="seconds kept before/after each line so words are not clipped")
    ap.add_argument("--lookahead", type=int, default=3, help="how many following lines to compare for retakes")
    a = ap.parse_args()

    words = json.load(open(a.words))
    lines = phrases(words, a.pause)
    segs = []
    for i, ph in enumerate(lines):
        text = " ".join(w["w"] for w in ph)
        segs.append({
            "id": f"L{i:03d}",
            "start": ph[0]["start"],
            "end": ph[-1]["end"],
            "text": text,
            "keep": True,
            "why": "clean take",
        })

    for i, s in enumerate(segs):
        toks = norm(s["text"])
        if toks and all(t in FILLERS for t in toks):
            s["keep"] = False
            s["why"] = "filler only"
            continue
        for j in range(i + 1, min(i + 1 + a.lookahead, len(segs))):
            if is_retake_of(s["text"], segs[j]["text"]):
                s["keep"] = False
                s["why"] = f"retake - later take {segs[j]['id']} kept"
                break

    raw_dur = words[-1]["end"] if words else 0
    kept = sum(s["end"] - s["start"] + 2 * a.pad for s in segs if s["keep"])
    plan = {
        "source": a.source,
        "pause_threshold": a.pause,
        "pad": a.pad,
        "av_offset": 0.0,
        "segments": segs,
    }
    json.dump(plan, open(a.out, "w"), indent=2)
    dropped = [s for s in segs if not s["keep"]]
    print(f"{len(segs)} lines, {len(dropped)} cut. ~{raw_dur:.1f}s speech span -> ~{kept:.1f}s kept")
    for s in dropped:
        print(f"  CUT {s['id']} [{s['start']:.2f}-{s['end']:.2f}] ({s['why']}): {s['text'][:80]}")


if __name__ == "__main__":
    main()
