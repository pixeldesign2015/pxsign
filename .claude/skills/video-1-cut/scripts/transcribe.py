#!/usr/bin/env python3
"""Job 1a - Word-level transcript with Whisper.

Claude cannot hear a video, it can only read text. This turns the recording
into a list of words, each with the exact second it starts and ends.

Usage:
  python3 transcribe.py INPUT_VIDEO OUT_DIR [--model small.en] [--language en]

Writes:
  OUT_DIR/audio16k.wav     mono 16 kHz audio used for transcription
  OUT_DIR/words.json       [{"w": "hello", "start": 0.52, "end": 0.81, "p": 0.98}, ...]
  OUT_DIR/transcript.txt   readable transcript, one line per phrase, with timestamps

Engine order: faster-whisper (fast on CPU) then openai-whisper.
Install once:  pip install faster-whisper     (or: pip install openai-whisper)
"""
import argparse
import json
import os
import subprocess
import sys


def extract_audio(video, wav):
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-vn", "-ac", "1", "-ar", "16000", wav],
        check=True,
    )


def run_faster_whisper(wav, model_name, language):
    from faster_whisper import WhisperModel  # type: ignore

    model = WhisperModel(model_name, device="auto", compute_type="auto")
    segments, _ = model.transcribe(wav, language=language, word_timestamps=True, vad_filter=False)
    words = []
    for seg in segments:
        for w in seg.words or []:
            words.append({"w": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3), "p": round(w.probability, 3)})
    return words


def run_openai_whisper(wav, model_name, language):
    import whisper  # type: ignore

    model = whisper.load_model(model_name)
    result = model.transcribe(wav, language=language, word_timestamps=True)
    words = []
    for seg in result["segments"]:
        for w in seg.get("words", []):
            words.append({"w": w["word"].strip(), "start": round(w["start"], 3), "end": round(w["end"], 3), "p": round(w.get("probability", 1.0), 3)})
    return words


def phrases(words, gap=0.5):
    """Group words into phrases split at pauses longer than `gap` seconds."""
    out, cur = [], []
    for w in words:
        if cur and w["start"] - cur[-1]["end"] > gap:
            out.append(cur)
            cur = []
        cur.append(w)
    if cur:
        out.append(cur)
    return out


def fmt(t):
    return f"{int(t // 60)}:{t % 60:06.3f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("out_dir")
    ap.add_argument("--model", default="small.en")
    ap.add_argument("--language", default="en")
    a = ap.parse_args()

    os.makedirs(a.out_dir, exist_ok=True)
    wav = os.path.join(a.out_dir, "audio16k.wav")
    extract_audio(a.video, wav)

    words = None
    errors = []
    for engine in (run_faster_whisper, run_openai_whisper):
        try:
            words = engine(wav, a.model, a.language)
            print(f"engine: {engine.__name__}")
            break
        except Exception as e:  # not installed, or model download blocked
            errors.append(f"{engine.__name__}: {type(e).__name__}: {e}")
    if words is None:
        sys.exit("No Whisper engine worked. Install one (pip install faster-whisper or openai-whisper) and make sure its model host is reachable (faster-whisper: huggingface.co, openai-whisper: openaipublic.azureedge.net).\n" + "\n".join(errors))

    with open(os.path.join(a.out_dir, "words.json"), "w") as f:
        json.dump(words, f, indent=0)
    with open(os.path.join(a.out_dir, "transcript.txt"), "w") as f:
        for i, ph in enumerate(phrases(words)):
            f.write(f"L{i:03d} [{fmt(ph[0]['start'])} - {fmt(ph[-1]['end'])}] {' '.join(w['w'] for w in ph)}\n")
    print(f"{len(words)} words -> {a.out_dir}/words.json, transcript.txt")


if __name__ == "__main__":
    main()
