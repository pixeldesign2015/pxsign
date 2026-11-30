#!/usr/bin/env python3
"""Job 6 - Make Claude actually WATCH the finished video, frame by frame.

Asking "does this look good?" gets "yes" because Claude only read the files.
This turns the rendered video into contact sheets Claude can look at, plus an
automatic list of suspicious moments.

Usage:
  python3 frame_sheets.py FINAL.mp4 OUT_DIR [--fps 4] [--cols 6 --rows 4] [--beatmap beat-map.json]
  python3 frame_sheets.py FINAL.mp4 OUT_DIR --window 41.0 43.0 --fps 25     # zoom into 2 seconds

Writes:
  OUT_DIR/sheet_###.png   timestamped thumbnails, read them in order
  OUT_DIR/events.txt      hard cuts / pops (scene changes), flashes (<0.5s apart),
                          flagged against beat-map graphic start times when given
"""
import argparse
import glob
import json
import os
import re
import subprocess


def duration(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True, check=True).stdout)


def sheets(a, start, length):
    per = a.cols * a.rows
    vf = (
        f"fps={a.fps},scale=480:-2,"
        "drawtext=text='%{pts\\:hms}':x=8:y=8:fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.7,"
        f"tile={a.cols}x{a.rows}:padding=4:color=black"
    )
    for f in glob.glob(os.path.join(a.out_dir, "sheet_*.png")):
        os.remove(f)
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-ss", f"{start:.3f}", "-t", f"{length:.3f}", "-i", a.video,
        "-vf", vf.replace("%{pts\\:hms}", f"%{{pts\\:hms\\:{start:.3f}}}"), "-vsync", "vfr", os.path.join(a.out_dir, "sheet_%03d.png"),
    ], check=True)
    n = len(glob.glob(os.path.join(a.out_dir, "sheet_*.png")))
    print(f"{n} sheets, {per} frames each, {1 / a.fps:.3f}s apart -> {a.out_dir}/sheet_*.png")


def events(a, start, length):
    r = subprocess.run([
        "ffmpeg", "-hide_banner", "-ss", f"{start:.3f}", "-t", f"{length:.3f}", "-i", a.video,
        "-vf", f"select='gt(scene,{a.scene})',showinfo", "-an", "-f", "null", "-",
    ], capture_output=True, text=True)
    times = [start + float(m.group(1)) for m in re.finditer(r"pts_time:([0-9.]+)", r.stderr)]
    graphic_starts = []
    if a.beatmap:
        for b in json.load(open(a.beatmap))["beats"]:
            if b.get("view") in ("small", "full"):
                graphic_starts.append((b["start"], b.get("id")))
    lines = []
    for i, t in enumerate(times):
        tags = []
        if i and t - times[i - 1] < 0.5:
            tags.append(f"FLASH? {t - times[i - 1]:.2f}s after previous change")
        near = [bid for gs, bid in graphic_starts if abs(gs - t) < 0.4]
        if near:
            tags.append(f"POP? hard change at graphic {near[0]} start - should it fade/slide in?")
        lines.append(f"{t:8.3f}s  scene change  {'; '.join(tags)}")
    open(os.path.join(a.out_dir, "events.txt"), "w").write("\n".join(lines) + "\n")
    flagged = [l for l in lines if "?" in l]
    print(f"{len(times)} hard visual changes, {len(flagged)} flagged -> {a.out_dir}/events.txt")
    for l in flagged:
        print("  " + l)


def pop_test(video, t, before=0.5, after=0.8):
    """Did the picture change in one frame (pop) or over several (fade/slide)?

    Returns (share of the total change that happened in the single biggest frame
    step, total change). share > 0.6 with real change = it popped on."""
    r = subprocess.run([
        "ffmpeg", "-hide_banner", "-ss", f"{max(0, t - before):.3f}", "-t", f"{before + after:.3f}", "-i", video,
        "-vf", "scale=320:-2,format=gray,tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG",
        "-an", "-f", "null", "-",
    ], capture_output=True, text=True)
    diffs = [float(x) for x in re.findall(r"YAVG=([0-9.]+)", r.stderr)]
    total = sum(diffs)
    if total < 0.5:
        return 0.0, total
    return max(diffs) / total, total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("out_dir")
    ap.add_argument("--fps", type=float, default=4)
    ap.add_argument("--cols", type=int, default=6)
    ap.add_argument("--rows", type=int, default=4)
    ap.add_argument("--scene", type=float, default=0.35, help="scene-change threshold 0-1")
    ap.add_argument("--window", nargs=2, type=float, metavar=("START", "END"))
    ap.add_argument("--beatmap")
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    start, end = (a.window if a.window else (0.0, duration(a.video)))
    sheets(a, start, end - start)
    events(a, start, end - start)
    if a.beatmap:
        out = []
        for b in json.load(open(a.beatmap))["beats"]:
            if b.get("view") not in ("small", "full") or not (start <= b["start"] <= end):
                continue
            share, total = pop_test(a.video, b["start"])
            verdict = "POPS ON (one-frame change) - make it fade/slide in" if share > 0.6 else ("no visible change near start - check timing" if total < 0.5 else "eases in")
            out.append(f"{b.get('id')} @ {b['start']:.2f}s: {verdict} (biggest step {share * 100:.0f}% of change)")
        with open(os.path.join(a.out_dir, "events.txt"), "a") as f:
            f.write("\n# graphic entrances\n" + "\n".join(out) + "\n")
        for l in out:
            print("  " + l)


if __name__ == "__main__":
    main()
