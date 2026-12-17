"""Turn per-frame OCR (ocr.swift output) into one row per rank, by majority vote.

usage: python3 parse_ocr.py WORK/ocr.jsonl LAYOUT WORK/parsed.json

Every compilation places its overlays differently, so each needs a LAYOUT
function: given one frame's OCR boxes, return (rank, title, artist, year) or
None. Look at a few frames first (show_ocr.py) and write a new one; the three
below are the videos checked so far. Vision boxes are normalized with the
origin at the bottom left (y grows upward).

The vote picks the most common reading of each field across a rank's frames.
Check the result: long or faded titles can still come out cut or garbled, and
a video can show a rank twice (the popular one shows "65" for two songs).
Read those off a contact sheet (contact_sheet.py) and fix them by hand in the
songs file that match_library.py reads.
"""
import collections
import json
import re
import sys

YEAR_RE = re.compile(r'^(19[5-9]\d|20[0-2]\d)$')
RANK_RE = re.compile(r'^#?(\d{1,3})\b')


def frames(path):
    for line in open(path):
        d = json.loads(line)
        yield int(d["f"].split(".")[0]), [r for r in d["r"] if r["c"] >= 0.3]


def layout_boogiehead(items):
    """"top 100 edm songs" (BOOGIEHEAD): rank and year top left; title (large)
    above a boxed artist line, bottom right."""
    rank = year = None
    bottom = []
    for r in items:
        t = r["t"].strip()
        if r["x"] < 0.12 and r["y"] > 0.84 and RANK_RE.match(t):
            rank = int(RANK_RE.match(t).group(1))
        elif r["x"] < 0.2 and 0.75 < r["y"] < 0.86 and YEAR_RE.match(t):
            year = t
        elif r["y"] < 0.3 and r["x"] > 0.25 and "boogie" not in t.lower():
            bottom.append(r)
    if rank is None or not bottom:
        return None
    bottom.sort(key=lambda r: -r["y"])            # top line first
    artist = bottom[-1]["t"].strip()              # the boxed artist line is the lowest
    title = " ".join(r["t"].strip() for r in bottom[:-1])
    return rank, title, artist, year


def layout_center(items):
    """"TOP 100 MOST POPULAR SONGS OF ALL TIME": rank top left; title centred;
    "Artist - Year" on the line below it."""
    rank = None
    rest = []
    for r in items:
        t = r["t"].strip()
        if r["x"] < 0.12 and r["y"] > 0.7 and RANK_RE.fullmatch(t.replace(" ", "")):
            rank = int(RANK_RE.match(t).group(1))
        elif 0.1 < r["y"] < 0.7:
            rest.append(r)
    if rank is None:
        return None
    rest.sort(key=lambda r: -r["y"])
    artist = year = None
    title_lines = []
    for r in rest:
        m = re.match(r'^(.*\S)\s*[-–—]\s*((?:19|20)\d\d)$', r["t"].strip())
        if m:
            artist, year = m.group(1), m.group(2)
        elif artist is None:
            title_lines.append(r["t"].strip())
    if not title_lines or not artist:
        return None
    return rank, " ".join(title_lines), artist, year


def layout_streams(items):
    """"100 most streamed edm songs": rank top left; bottom left, the artist
    line above "TITLE (YEAR)"; a stream count top right (ignored)."""
    rank = artist = title = year = None
    for r in items:
        t = r["t"].strip()
        if r["x"] < 0.12 and r["y"] > 0.75 and RANK_RE.fullmatch(t.replace(" ", "")):
            rank = int(RANK_RE.match(t).group(1))
        elif 0.14 < r["x"] < 0.26 and 0.04 < r["y"] < 0.10:
            m = re.match(r'^(.*\S)\s*\(((?:19|20)\d\d)\)$', t)
            if m:
                title, year = m.group(1), m.group(2)
        elif 0.14 < r["x"] < 0.26 and 0.10 <= r["y"] < 0.17:
            artist = t
    if rank is None or not artist or not title:
        return None
    return rank, title, artist, year


LAYOUTS = {"boogiehead": layout_boogiehead, "center": layout_center,
           "streams": layout_streams}


def vote(path, parser):
    by_rank = collections.defaultdict(lambda: {"title": collections.Counter(),
                                               "artist": collections.Counter(),
                                               "year": collections.Counter(),
                                               "frames": []})
    for frame, items in frames(path):
        p = parser(items)
        if not p:
            continue
        rank, title, artist, year = p
        b = by_rank[rank]
        b["frames"].append(frame)
        if title:
            b["title"][title] += 1
        b["artist"][artist] += 1
        if year:
            b["year"][year] += 1

    def top(c):
        return c.most_common(1)[0][0] if c else ""

    rows = []
    for rank in sorted(by_rank, reverse=True):
        b = by_rank[rank]
        rows.append({
            "rank": rank, "title": top(b["title"]), "artist": top(b["artist"]),
            "year": top(b["year"]), "frames": len(b["frames"]), "first_frame": min(b["frames"]),
            "title_alts": "; ".join(f"{k} x{v}" for k, v in b["title"].most_common(4)[1:]),
            "artist_alts": "; ".join(f"{k} x{v}" for k, v in b["artist"].most_common(3)[1:]),
        })
    return rows


if __name__ == "__main__":
    src, layout, out = sys.argv[1], sys.argv[2], sys.argv[3]
    rows = vote(src, LAYOUTS[layout])
    json.dump(rows, open(out, "w"), ensure_ascii=False, indent=1)
    missing = sorted(set(range(1, 101)) - {r["rank"] for r in rows})
    print(f"{len(rows)} ranks parsed; missing: {missing}")
    for r in rows:
        print(f"{r['rank']:3d} @frame {r['first_frame']:4d} n={r['frames']:2d} | {r['artist']} | {r['title']} | {r['year']}"
              + (f"   [alts: {r['title_alts']}]" if r['title_alts'] else ""))
