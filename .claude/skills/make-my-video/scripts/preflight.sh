#!/usr/bin/env bash
# Preflight for /make-my-video: reports what is installed and what is missing.
# Usage: bash .claude/skills/make-my-video/scripts/preflight.sh [--install]
set -u
INSTALL="${1:-}"
ok() { printf '  ok   %s\n' "$1"; }
miss() { printf '  MISS %s  -> %s\n' "$1" "$2"; }

echo "Video edit preflight"
command -v ffmpeg >/dev/null && ok "ffmpeg $(ffmpeg -version | head -1 | awk '{print $3}')" || miss ffmpeg "apt-get install -y ffmpeg / brew install ffmpeg"
command -v ffprobe >/dev/null && ok ffprobe || miss ffprobe "comes with ffmpeg"
command -v python3 >/dev/null && ok "python3 $(python3 -V 2>&1 | awk '{print $2}')" || miss python3 "install Python 3.10+"

if command -v node >/dev/null; then
  NV=$(node -v | sed 's/v//')
  MAJ=${NV%%.*}; REST=${NV#*.}; MIN=${REST%%.*}
  if [ "$MAJ" -gt 22 ] || { [ "$MAJ" -eq 22 ] && [ "$MIN" -ge 19 ]; }; then ok "node $NV"; else miss "node $NV" "Hyperframes needs Node >= 22.19"; fi
else
  miss node "install Node >= 22.19"
fi

if python3 -c "import faster_whisper" 2>/dev/null; then ok "faster-whisper (model host: huggingface.co)";
elif python3 -c "import whisper" 2>/dev/null; then ok "openai-whisper (model host: openaipublic.azureedge.net)";
else
  miss whisper "pip install faster-whisper"
  [ "$INSTALL" = "--install" ] && pip install -q faster-whisper
fi

if npm ls -g hyperframes >/dev/null 2>&1 || [ -d node_modules/hyperframes ]; then ok "hyperframes"; else
  miss hyperframes "npm install -g hyperframes   (or use npx hyperframes)"
  [ "$INSTALL" = "--install" ] && npm install -g hyperframes
fi
if [ -d "$HOME/.claude/skills/hyperframes" ] || [ -d ".claude/skills/hyperframes" ]; then ok "hyperframes Claude skills"; else
  miss "hyperframes Claude skills" "npx hyperframes skills   (installs /hyperframes, /hyperframes-cli, /media-use)"
fi

node -e "require('playwright')" 2>/dev/null && ok "playwright (website B-roll)" || miss playwright "npm i -D playwright && npx playwright install chromium"
[ -n "${AUPHONIC_API_KEY:-}" ] && ok "AUPHONIC_API_KEY set" || echo "  info Auphonic voice cleanup: needs a paid API key (cloud: network secret for auphonic.com)"
echo "Library: $(ls .claude/video-library/graphics 2>/dev/null | wc -l | tr -d ' ') graphics, design systems: $(ls .claude/video-library/design-systems 2>/dev/null | tr '\n' ' ')"
