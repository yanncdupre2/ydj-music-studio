"""Tile frames into a 3-column contact sheet, to read overlays the OCR got wrong.

usage: python3 contact_sheet.py WORK/frames WORK/sheets/ranks-90-99.jpg 95 137 346 ...
The numbers are frame numbers (frame N is about second N-1 of the video).
This Homebrew ffmpeg has no drawtext filter, so tiles are not labelled: list them in order.
"""
import os
import subprocess
import sys

frames, out, nums = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3:]]
args, chains, labels = [], [], []
for i, n in enumerate(nums):
    args += ["-i", os.path.join(frames, f"{n:05d}.jpg")]
    chains.append(f"[{i}]scale=640:360[s{i}]")
    labels.append(f"[s{i}]")
layout = "|".join(f"{(i % 3) * 640}_{(i // 3) * 360}" for i in range(len(nums)))
graph = ";".join(chains) + ";" + "".join(labels) + f"xstack=inputs={len(nums)}:layout={layout}:fill=black"
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", graph, out], check=True)
print(out)
