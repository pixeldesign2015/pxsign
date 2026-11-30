#!/usr/bin/env python3
"""Job 6 - Fix only the broken second(s); the rest of the video stays the same.

Replace FINAL[start, end) with the same span taken from FIXED (a full re-render,
or a render of only that window - then pass --fixed-offset 0). Frame-accurate,
one pass: everything outside the window is the same picture and sound, re-encoded
at high quality (CRF 16).

Usage:
  python3 splice.py FINAL.mp4 FIXED.mp4 START END OUT.mp4 [--fixed-offset SECONDS]
  --fixed-offset: where START sits inside FIXED (default = START, i.e. FIXED is a full render)
"""
import argparse
import subprocess


def duration(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True, check=True).stdout)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("final")
    ap.add_argument("fixed")
    ap.add_argument("start", type=float)
    ap.add_argument("end", type=float)
    ap.add_argument("out")
    ap.add_argument("--fixed-offset", type=float)
    a = ap.parse_args()

    total = duration(a.final)
    s, e = max(0.0, a.start), min(total, a.end)
    off = a.fixed_offset if a.fixed_offset is not None else s
    ln = e - s

    parts, labels, n = [], [], 0
    if s > 0:
        parts.append(f"[0:v]trim=0:{s:.3f},setpts=PTS-STARTPTS[v{n}];[0:a]atrim=0:{s:.3f},asetpts=PTS-STARTPTS[a{n}]")
        labels.append(f"[v{n}][a{n}]")
        n += 1
    parts.append(f"[1:v]trim={off:.3f}:{off + ln:.3f},setpts=PTS-STARTPTS[v{n}];[1:a]atrim={off:.3f}:{off + ln:.3f},asetpts=PTS-STARTPTS[a{n}]")
    labels.append(f"[v{n}][a{n}]")
    n += 1
    if e < total - 0.01:
        parts.append(f"[0:v]trim=start={e:.3f},setpts=PTS-STARTPTS[v{n}];[0:a]atrim=start={e:.3f},asetpts=PTS-STARTPTS[a{n}]")
        labels.append(f"[v{n}][a{n}]")
        n += 1
    graph = ";".join(parts) + ";" + "".join(labels) + f"concat=n={n}:v=1:a=1[v][a]"
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", a.final, "-i", a.fixed, "-filter_complex", graph,
        "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", a.out,
    ], check=True)
    print(f"replaced {s:.3f}-{e:.3f}s -> {a.out} ({duration(a.out):.2f}s, original {total:.2f}s)")


if __name__ == "__main__":
    main()
