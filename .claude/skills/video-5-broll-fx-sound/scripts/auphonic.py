#!/usr/bin/env python3
"""Job 5 - Clean the voice with Auphonic (removes hiss and hum, evens out loud
and quiet words). Needs a paid Auphonic API account.

Credential: in Claude cloud sessions, add it as a network secret for
auphonic.com (Claude asks with request_credential); the proxy injects it and
AUPHONIC_API_KEY can be any dummy value. Locally: export AUPHONIC_API_KEY=...

Usage:
  python3 auphonic.py INPUT_AUDIO_OR_VIDEO OUT.wav [--preset PRESET_UUID]

Without --preset it asks for: adaptive leveler, noise + hum reduction, filtering,
and NO loudness target (final loudness is set later by mix_audio.py).
Only stdlib is used.
"""
import argparse
import json
import mimetypes
import os
import sys
import time
import urllib.request
import uuid

API = "https://auphonic.com/api"


def req(method, url, data=None, headers=None):
    h = {"Authorization": f"Bearer {os.environ.get('AUPHONIC_API_KEY', 'proxy-injected')}"}
    h.update(headers or {})
    r = urllib.request.Request(url, data=data, method=method, headers=h)
    with urllib.request.urlopen(r, timeout=600) as resp:
        return resp.read()


def multipart(fields, file_field, path):
    b = uuid.uuid4().hex
    parts = []
    for k, v in fields.items():
        parts.append(f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode())
    ctype = mimetypes.guess_type(path)[0] or "application/octet-stream"
    parts.append(f"--{b}\r\nContent-Disposition: form-data; name=\"{file_field}\"; filename=\"{os.path.basename(path)}\"\r\nContent-Type: {ctype}\r\n\r\n".encode())
    parts.append(open(path, "rb").read())
    parts.append(f"\r\n--{b}--\r\n".encode())
    return b"".join(parts), f"multipart/form-data; boundary={b}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("out")
    ap.add_argument("--preset")
    a = ap.parse_args()

    body = {"metadata": {"title": os.path.basename(a.input)}, "output_files": [{"format": "wav", "bitrate": "0"}]}
    if a.preset:
        body["preset"] = a.preset
    else:
        body["algorithms"] = {"leveler": True, "denoise": True, "denoiseamount": 0, "hipfilter": True, "normloudness": False}
    prod = json.loads(req("POST", f"{API}/productions.json", json.dumps(body).encode(), {"Content-Type": "application/json"}))["data"]
    pid = prod["uuid"]
    data, ctype = multipart({}, "input_file", a.input)
    req("POST", f"{API}/production/{pid}/upload.json", data, {"Content-Type": ctype})
    req("POST", f"{API}/production/{pid}/start.json")
    print(f"auphonic production {pid} started")

    while True:
        st = json.loads(req("GET", f"{API}/production/{pid}.json"))["data"]
        status = st.get("status_string", "")
        if st.get("status") == 3:  # Done
            break
        if st.get("status") in (2, 9, 11):  # Error states
            sys.exit(f"auphonic failed: {status} {st.get('error_message', '')}")
        print(f"  {status} ...")
        time.sleep(10)

    url = st["output_files"][0]["download_url"]
    open(a.out, "wb").write(req("GET", url))
    print(f"clean voice -> {a.out}")


if __name__ == "__main__":
    main()
