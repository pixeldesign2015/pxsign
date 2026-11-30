#!/usr/bin/env python3
"""Job 1c - Render the cut with FFmpeg. The original file is never touched.

Reads cut-plan.json and joins every segment with "keep": true, in list order.

  * A/V sync fix: "av_offset" (seconds) in the plan. Positive = the picture runs
    BEHIND the sound (lips look late), so video is taken that much later than audio.
    Run probe_av.py first; this fix is applied on EVERY video before the edit.
  * Pickup / swapped line: give a segment its own "source" file plus start/end in
    that file. Mark the old line "keep": false and put the new segment where the
    old one was. (Re-record only that one line, never the whole video.)

Writes:
  OUT_VIDEO                 the cut video
  OUT_DIR/cut-map.json      new-timeline -> source-timeline mapping per segment
  OUT_DIR/words.cut.json    words re-timed onto the cut timeline (feeds the beat map)

Usage:
  python3 apply_cuts.py WORK_DIR/cut-plan.json OUT_VIDEO [--words WORK_DIR/words.json] [--crf 18]
"""
import argparse
import json
import os
import subprocess


def duration(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    return float(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("out")
    ap.add_argument("--words", help="words.json of the main source, to re-time onto the cut")
    ap.add_argument("--crf", type=int, default=18)
    ap.add_argument("--preset", default="medium")
    a = ap.parse_args()

    plan = json.load(open(a.plan))
    pad = plan.get("pad", 0.08)
    off = plan.get("av_offset", 0.0)
    main_src = plan["source"]
    segs = [s for s in plan["segments"] if s.get("keep", True)]
    if not segs:
        raise SystemExit("nothing to keep")

    sources = []
    for s in segs:
        src = s.get("source", main_src)
        if src not in sources:
            sources.append(src)
    durs = {src: duration(src) for src in sources}

    # Clamp padding so neighbouring segments from the same source never overlap.
    ranges = []
    for i, s in enumerate(segs):
        src = s.get("source", main_src)
        st = max(0.0, s["start"] - pad)
        en = min(durs[src], s["end"] + pad)
        if i > 0 and segs[i - 1].get("source", main_src) == src and ranges[-1][2] > st:
            mid = (ranges[-1][2] + st) / 2
            ranges[-1][2] = max(ranges[-1][1], mid)
            st = mid
        ranges.append([src, st, en, s])

    parts, labels = [], []
    for k, (src, st, en, _) in enumerate(ranges):
        idx = sources.index(src)
        vst = max(0.0, st + off)
        ven = max(vst + 0.04, en + off)
        parts.append(f"[{idx}:v]trim=start={vst:.3f}:end={ven:.3f},setpts=PTS-STARTPTS[v{k}]")
        parts.append(f"[{idx}:a]atrim=start={st:.3f}:end={en:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={max(0, en - st - 0.012):.3f}:d=0.012[a{k}]")
        labels.append(f"[v{k}][a{k}]")
    graph = ";".join(parts) + ";" + "".join(labels) + f"concat=n={len(ranges)}:v=1:a=1[v][a]"

    out_dir = os.path.dirname(os.path.abspath(a.plan))
    graph_file = os.path.join(out_dir, "cut-filter.txt")
    open(graph_file, "w").write(graph)

    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-stats"]
    for src in sources:
        cmd += ["-i", src]
    cmd += [
        "-filter_complex_script", graph_file, "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-preset", a.preset, "-crf", str(a.crf), "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out,
    ]
    subprocess.run(cmd, check=True)

    cut_map, t = [], 0.0
    for src, st, en, s in ranges:
        cut_map.append({"id": s["id"], "new_start": round(t, 3), "new_end": round(t + en - st, 3), "source": src, "src_start": round(st, 3), "src_end": round(en, 3), "text": s.get("text", "")})
        t += en - st
    json.dump(cut_map, open(os.path.join(out_dir, "cut-map.json"), "w"), indent=2)

    if a.words:
        words = json.load(open(a.words))
        retimed = []
        for m in cut_map:
            if m["source"] != main_src:
                # Pickup words: transcribe the pickup file separately if exact timing is needed.
                retimed.append({"w": m["text"], "start": m["new_start"], "end": m["new_end"], "pickup": True})
                continue
            for w in words:
                if w["start"] >= m["src_start"] - 1e-3 and w["end"] <= m["src_end"] + 1e-3:
                    retimed.append({"w": w["w"], "start": round(w["start"] - m["src_start"] + m["new_start"], 3), "end": round(w["end"] - m["src_start"] + m["new_start"], 3)})
        json.dump(retimed, open(os.path.join(out_dir, "words.cut.json"), "w"), indent=0)

    raw = durs[main_src]
    final = duration(a.out)
    print(f"cut: {raw:.1f}s -> {final:.1f}s ({100 * (1 - final / raw):.0f}% removed), {len(ranges)} segments -> {a.out}")


if __name__ == "__main__":
    main()
