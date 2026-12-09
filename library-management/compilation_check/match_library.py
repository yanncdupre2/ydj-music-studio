"""Check a compilation's songs against the Music library and write a CSV to filter.

usage:
    python3 match_library.py --library WORK/library.tsv \\
        --songs edm=WORK/edm.json [--songs popular=WORK/popular.json] \\
        [--overrides WORK/overrides.json] [--downloads ~/Movies/YouTube\\ Downloads] \\
        --out ~/Movies/YouTube\\ Downloads/top100-library-check.csv

Songs file: a JSON list of {"rank", "artist", "title", "year", "note"} (note
optional), made from parse_ocr.py's output after fixing it by hand.
library.tsv: from library_dump.swift (swiftc -O library_dump.swift -o
WORK/library_dump && WORK/library_dump > WORK/library.tsv).
Overrides: {"edm:100": {"columns": {"Video?": "Live"}, "note": "..."}} for
matches checked by hand.

CSV columns: Source, Rank, Artist, Title, Year, Video?, Audio?, Matched as, Notes.
Video? is Yes (a music video), Live / Lyrics / Visualizer / Karaoke (only that
kind of video), Downloaded (in the downloads folder, not imported), Cloud (in
the library with no local file) or No. Audio? is Yes, Cloud or No. Mashups,
covers and remakes in the library don't count as having the song. Artists match
loosely: any credited artist in common ("Calvin Harris & Rihanna" matches
"Calvin Harris ft. Rihanna"), a spelling slip, or one name inside the other
("Guru Josh" / "Guru Josh Project").
"""
import argparse
import collections
import csv
import difflib
import json
import os
import re
import unicodedata

SPLIT_RE = re.compile(
    r'\s*(?:,|&|\+|/|×|\band\b|\bx\b|\bvs\.?|\bfeat\.?|\bft\.?|\bfeaturing\b|\bwith\b)\s*', re.I)


def norm(s):
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c)).lower()
    s = s.replace('&', ' and ')
    s = re.sub(r"[’'`.]", '', s)
    s = re.sub(r'[^a-z0-9]+', ' ', s)
    return ' '.join(s.split())


def title_key(t):
    t = re.sub(r'\s*[\(\[][^)\]]*[\)\]]', ' ', t)            # (Video), (Radio Edit), (feat. X)
    t = re.sub(r'\s+[-–—]\s+.*$', '', t)                      # "Title - Radio Edit"
    t = re.sub(r'\s+(?:feat\.?|ft\.?|featuring)\s+.*$', '', t, flags=re.I)
    return norm(t)


def artist_tokens(a):
    toks = {norm(a)}
    for p in SPLIT_RE.split(a):
        n = re.sub(r'^the ', '', norm(p))
        if n:
            toks.add(n)
    toks.discard('')
    return toks


def artists_overlap(a, b):
    """Any artist in common, allowing a spelling slip ("Sweedish House Mafia") or
    one name inside the other ("Guru Josh" / "Guru Josh Project")."""
    if a & b:
        return True
    for x in a:
        for y in b:
            if len(x) >= 4 and len(y) >= 4 and (re.search(rf'\b{re.escape(x)}\b', y)
                                                or re.search(rf'\b{re.escape(y)}\b', x)):
                return True
            if len(x) >= 5 and len(y) >= 5 and difflib.SequenceMatcher(None, x, y).ratio() >= 0.88:
                return True
    return False


class Library:
    def __init__(self, path):
        self.tracks = []
        for f in csv.reader(open(path), delimiter='\t', quoting=csv.QUOTE_NONE):
            title, artist, album_artist, year, mk, kind, has_file, is_video, _ = (f + [''] * 9)[:9]
            mk = int(mk)
            if is_video == '1' and mk not in (3, 8):          # not movies or TV
                typ = 'V'
            elif mk == 2 and is_video == '0':
                typ = 'A'
            else:
                continue
            if ' + ' in title or re.search(r'\bcover\b|\bremake\b', title, re.I):
                continue                                       # mashups, covers, remakes
            flavour = ''
            if typ == 'V':
                for name, pat in (('Karaoke', r'karaok'), ('Lyrics', r'lyric'), ('Visualizer', r'visuali'),
                                  ('Live', r'\blive\b|motown 25')):
                    if re.search(pat, title, re.I):
                        flavour = name
                        break
            self.tracks.append({"title": title, "artist": artist, "typ": typ, "local": has_file == '1',
                                "flavour": flavour, "tk": title_key(title),
                                "at": artist_tokens(artist) | artist_tokens(album_artist or artist)})
        self.by_title = collections.defaultdict(list)
        self.by_artist = collections.defaultdict(list)
        for i, t in enumerate(self.tracks):
            self.by_title[t["tk"]].append(i)
            for a in t["at"]:
                self.by_artist[a].append(i)

    def match(self, artist, title):
        """Library track indexes for this song: exact title, then near or prefix title."""
        tk, at = title_key(title), artist_tokens(artist)
        found = {i for i in self.by_title.get(tk, []) if artists_overlap(self.tracks[i]["at"], at)}

        def title_close(lk):
            return lk and (difflib.SequenceMatcher(None, tk, lk).ratio() >= 0.85
                           or (len(tk) >= 4 and (lk.startswith(tk + ' ') or tk.startswith(lk + ' '))))

        for a in at:
            for i in self.by_artist.get(a, []):
                if i not in found and title_close(self.tracks[i]["tk"]):
                    found.add(i)
        if not found:                                          # artist spelled differently
            for i, t in enumerate(self.tracks):
                if title_close(t["tk"]) and artists_overlap(t["at"], at):
                    found.add(i)
        return found

    def status(self, items, typ):
        its = [self.tracks[i] for i in items if self.tracks[i]["typ"] == typ]
        local = [t for t in its if t["local"]]
        if not its:
            return "No"
        if not local:
            return "Cloud"
        if typ == 'A' or any(not t["flavour"] for t in local):
            return "Yes"
        for name in ('Lyrics', 'Visualizer', 'Live', 'Karaoke'):
            if any(t["flavour"] == name for t in local):
                return name

    def describe(self, items, limit=4):
        seen = []
        for i in sorted(items, key=lambda i: (self.tracks[i]["typ"] != 'V', not self.tracks[i]["local"])):
            t = self.tracks[i]
            d = f"{t['artist']} - {t['title']} [{'Video' if t['typ'] == 'V' else 'Audio'}{'' if t['local'] else ', cloud'}]"
            if d not in seen:
                seen.append(d)
        return " | ".join(seen[:limit]) + (f" (+{len(seen) - limit})" if len(seen) > limit else "")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--library", required=True)
    ap.add_argument("--songs", action="append", required=True, help="SOURCE=path.json, repeatable")
    ap.add_argument("--overrides")
    ap.add_argument("--downloads", default=os.path.expanduser("~/Movies/YouTube Downloads"))
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    lib = Library(args.library)
    overrides = json.load(open(args.overrides)) if args.overrides else {}
    downloads = []
    if os.path.isdir(args.downloads):
        for f in os.listdir(args.downloads):
            if f.lower().endswith((".mp4", ".m4a")) and " - " in f:
                a, t = f.rsplit(".", 1)[0].split(" - ", 1)
                downloads.append((f, artist_tokens(a), title_key(t), "Video)" in t))

    rows = []
    for spec in args.songs:
        src, path = spec.split("=", 1)
        for r in json.load(open(path)):
            found = lib.match(r["artist"], r["title"])
            row = {"Source": src, "Rank": r["rank"], "Artist": r["artist"], "Title": r["title"],
                   "Year": r.get("year", ""), "Video?": lib.status(found, 'V'), "Audio?": lib.status(found, 'A'),
                   "Matched as": lib.describe(found)}
            notes = [r["note"]] if r.get("note") else []
            for f, fa, ft, is_vid in downloads:
                if ft == title_key(r["title"]) and artists_overlap(fa, artist_tokens(r["artist"])):
                    notes.append(f"in downloads, not imported: {f}")
                    if is_vid and row["Video?"] != "Yes":
                        row["Video?"] = "Downloaded"
            o = overrides.get(f"{src}:{r['rank']}")
            if o:
                row.update(o.get("columns", {}))
                if o.get("note"):
                    notes.append(o["note"])
            row["Notes"] = "; ".join(notes)
            rows.append(row)

    with open(os.path.expanduser(args.out), "w", newline="", encoding="utf-8-sig") as fh:   # BOM: Excel reads UTF-8
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    counts = collections.Counter((r["Source"], r["Video?"], r["Audio?"]) for r in rows)
    for k in sorted(counts):
        print(k, counts[k])
    print("wrote", args.out)


if __name__ == "__main__":
    main()
