#!/usr/bin/env python3
"""Job 5 - Sound: voice + sound effects only when a graphic arrives + music that
ducks under the voice, then final loudness for YouTube / Instagram.

Rule: if you can pick out a sound effect while you are talking, it is too loud.
You want sound you feel but never notice.

Usage:
  python3 mix_audio.py --voice voice_clean.wav --duration 312.4 --out mix.wav \
      [--music music.mp3 --music-db -20] [--sfx sfx.json --sfx-db -16] [--lufs -14] [--tp -1.0]
  # then put it on the picture:
  python3 mix_audio.py --mux edit.mp4 --audio mix.wav --out final.mp4

sfx.json = [{"at": 12.40, "file": "sfx/whoosh-soft.wav", "db": -18}, ...]
  "at" = the second the graphic arrives (take it from beat-map.json). "db" optional.

Loudness: -14 LUFS integrated, -1 dBTP is the safe target for YouTube, Instagram,
TikTok and Shorts (they turn louder files down, quieter ones are not turned up).
"""
import argparse
import json
import subprocess


def run(cmd):
    subprocess.run(cmd, check=True)


def mix(a):
    inputs = ["-i", a.voice]
    graph = ["[0:a]aresample=48000,aformat=channel_layouts=stereo,apad[voice_raw]", "[voice_raw]asplit=2[voice][key]"]
    mix_labels = ["[voice]"]
    idx = 1
    if a.music:
        inputs += ["-stream_loop", "-1", "-i", a.music]
        graph.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,volume={a.music_db}dB,afade=t=in:d=2[mus]")
        # Duck music whenever the voice is present (sidechain), gentle and slow so it is not noticed.
        graph.append("[mus][key]sidechaincompress=threshold=0.02:ratio=8:attack=80:release=600:makeup=1[ducked]")
        mix_labels.append("[ducked]")
        idx += 1
    else:
        graph.append("[key]anullsink")
    if a.sfx:
        for k, s in enumerate(json.load(open(a.sfx))):
            inputs += ["-i", s["file"]]
            ms = int(round(s["at"] * 1000))
            db = s.get("db", a.sfx_db)
            graph.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,volume={db}dB,adelay={ms}|{ms}[s{k}]")
            mix_labels.append(f"[s{k}]")
            idx += 1
    graph.append(f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:normalize=0:duration=first,atrim=0:{a.duration},afade=t=out:st={max(0, a.duration - 1.5)}:d=1.5[pre]")
    # Two-pass-quality loudness in one pass is close enough for social; use --lufs to change target.
    graph.append(f"[pre]loudnorm=I={a.lufs}:TP={a.tp}:LRA=11[out]")
    run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(graph), "-map", "[out]", "-ar", "48000", a.out])
    report(a.out)


def report(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    txt = r.stderr[r.stderr.rfind("{"):]
    try:
        d = json.loads(txt)
        print(f"{path}: {d['input_i']} LUFS integrated, {d['input_tp']} dBTP true peak")
    except (ValueError, KeyError):
        print("could not read loudness")


def mux(a):
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", a.mux, "-i", a.audio, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", a.out])
    print(f"muxed -> {a.out}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice")
    ap.add_argument("--duration", type=float)
    ap.add_argument("--music")
    ap.add_argument("--music-db", type=float, default=-20)
    ap.add_argument("--sfx")
    ap.add_argument("--sfx-db", type=float, default=-16)
    ap.add_argument("--lufs", type=float, default=-14)
    ap.add_argument("--tp", type=float, default=-1.0)
    ap.add_argument("--mux")
    ap.add_argument("--audio")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if a.mux:
        mux(a)
    else:
        mix(a)


if __name__ == "__main__":
    main()
