#!/usr/bin/env bash
# Frames at 1 per second, then macOS Vision OCR of every frame.
# usage: ./ocr_video.sh "VIDEO.mp4" WORK
# writes WORK/frames/00001.jpg... and WORK/ocr.jsonl (one JSON line per frame)
set -euo pipefail
video="$1"; work="$2"
here="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$work/frames"
ffmpeg -v error -i "$video" -vf fps=1 -q:v 3 "$work/frames/%05d.jpg"
[ -x "$work/ocr" ] || swiftc -O "$here/ocr.swift" -o "$work/ocr"
"$work/ocr" "$work/frames" > "$work/ocr.jsonl"
echo "$(ls "$work/frames" | wc -l | tr -d ' ') frames -> $work/ocr.jsonl"
