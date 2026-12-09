"""Print OCR JSONL (from ocr.swift) readably, to see where a video puts each overlay.

usage: python3 show_ocr.py < WORK/ocr.jsonl | less
"""
import json
import sys

for line in sys.stdin:
    d = json.loads(line)
    print(d["f"])
    for r in d["r"]:
        print("   %-45r c=%.2f x=%.2f y=%.2f h=%.3f" % (r["t"], r["c"], r["x"], r["y"], r["h"]))
