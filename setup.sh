#!/bin/sh
set -eu
cd "$(dirname "$0")"
for tool in python3 ffmpeg ffprobe npm; do
  command -v "$tool" >/dev/null || { echo "Install $tool first (see README.md)" >&2; exit 1; }
done
if command -v uv >/dev/null; then
  test -x .venv/bin/python || uv venv --python python3 .venv
  uv pip install --python .venv/bin/python -r requirements.txt
else
  python3 -m venv .venv
  .venv/bin/python -m pip install -r requirements.txt
fi
npm ci --ignore-scripts --no-audit --no-fund
mkdir -p input output
.venv/bin/python -c "from graphics import font; font(32); font(32, True)"
echo 'Ready. Run .venv/bin/python editit.py input/take.mp4'
