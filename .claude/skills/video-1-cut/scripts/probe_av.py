#!/usr/bin/env python3
"""Job 1 pre-check - Is the picture behind the sound?

The "fix in the cut I always forgot": the camera picture can run a tiny bit
behind the audio, so the mouth looks late. This reports the container-level
offset between the video and audio streams and suggests an av_offset for
cut-plan.json. Container offsets do not catch every camera delay, so also do
the clap / plosive check below once per camera and save the number.

Usage:
  python3 probe_av.py VIDEO [--sheet OUT.png --at SECONDS]

--sheet writes 12 frames at 25 fps around --at (pick a hard "p"/"b" sound or a
clap from words.json) with the waveform underneath, so Claude can look at when
the lips close vs. when the sound starts.
"""
import argparse
import json
import subprocess


def streams(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,start_time,r_frame_rate", "-of", "json", path],
        capture_output=True, text=True, check=True,
    ).stdout
    return json.loads(out)["streams"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--sheet")
    ap.add_argument("--at", type=float, default=None)
    a = ap.parse_args()

    st = {s["codec_type"]: s for s in streams(a.video)}
    v = float(st.get("video", {}).get("start_time", 0) or 0)
    au = float(st.get("audio", {}).get("start_time", 0) or 0)
    diff = v - au
    print(f"video start {v:.3f}s  audio start {au:.3f}s  -> container offset {diff:+.3f}s")
    if abs(diff) >= 0.02:
        print(f"suggest: set \"av_offset\": {diff:.3f} in cut-plan.json")
    else:
        print("container offset ~0. If lips still look late, measure with --sheet and set av_offset by eye (typ. 0.03-0.12s).")

    if a.sheet and a.at is not None:
        t0 = max(0.0, a.at - 0.24)
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t0:.3f}", "-t", "0.48", "-i", a.video,
            "-filter_complex",
            "[0:v]fps=25,scale=320:-2,drawtext=text='%{pts\\:hms}':x=6:y=6:fontsize=18:fontcolor=yellow:box=1:boxcolor=black,tile=6x2[t];"
            "[0:a]showwavespic=s=1920x160:colors=white[w];[t][w]vstack=inputs=2",
            "-frames:v", "1", a.sheet,
        ], check=True)
        print(f"sheet -> {a.sheet} (frames start {t0:.3f}s, 40ms apart)")


if __name__ == "__main__":
    main()
