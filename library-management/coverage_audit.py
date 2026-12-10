#!/usr/bin/env python3
"""DJ library coverage audit: how many DJ tracks miss what the mixer and the
Library Standing Condition need.

Measures the unique tracks of MASTER LIST DJ AUDIO and MASTER LIST DJ VIDEO for:
  - missing year, missing genre, genre outside common/genres.json
  - missing BPM, and no key the mixer can read: the first word of Comments,
    leading zeros stripped, must be a Camelot key (the mixer's own rule,
    mixer/mixer.py, via mixer/camelot.py)

Tracks in "Mixed in Keys Exlusions" (DJ mixes, medleys, full concerts) are left
without BPM and key on purpose: they are counted apart from the BPM/key gaps, but
still checked for year and genre.

Read-only. Reads the library database through the iTunesLibrary framework
(coverage_audit.swift), in about 6 seconds. Whether it sees an edit made in Music
seconds earlier, before AMPLibraryAgent saves, has not been measured.

Usage:
    python3 library-management/coverage_audit.py            # counts + every gap
    python3 library-management/coverage_audit.py --summary  # counts only
"""

import argparse
import datetime
import json
import os
import subprocess
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PROJECT_ROOT, 'mixer'))

from camelot import camelot_to_pitch, extract_key_from_comments  # noqa: E402

DJ_PLAYLISTS = ["MASTER LIST DJ AUDIO", "MASTER LIST DJ VIDEO"]
EXCLUSIONS_PLAYLIST = "Mixed in Keys Exlusions"  # sic: the playlist's real name
GENRES_FILE = os.path.join(PROJECT_ROOT, 'common', 'genres.json')
DUMP_HELPER = os.path.join(HERE, 'coverage_audit.swift')

# Library Standing Condition (PLANNING.md): under 5% of DJ tracks missing year/genre
YEAR_GENRE_LIMIT = 0.05

FIELDS = ['pid', 'playlists', 'excluded', 'title', 'artist', 'year', 'genre',
          'bpm', 'comments', 'local', 'drm', 'added']


def load_tracks():
    """The DJ playlists' unique tracks, one dict per track."""
    try:
        out = subprocess.run(['swift', DUMP_HELPER, EXCLUSIONS_PLAYLIST, *DJ_PLAYLISTS],
                             capture_output=True, text=True, check=True).stdout
    except subprocess.CalledProcessError as e:
        sys.exit(f"Could not read the library: {e.stderr.strip()}")
    tracks = []
    for line in out.splitlines():
        values = line.split('\t')
        if len(values) != len(FIELDS):
            sys.exit(f"Unexpected line from {os.path.basename(DUMP_HELPER)}: {line!r}")
        t = dict(zip(FIELDS, values))
        t['excluded'] = t['excluded'] == '1'
        t['local'] = t['local'] == '1'
        t['drm'] = t['drm'] == '1'
        t['year'] = int(t['year'] or 0)
        t['bpm'] = int(t['bpm'] or 0)
        tracks.append(t)
    return tracks


def mixer_key(comments):
    """The Camelot key the mixer reads from Comments, or None."""
    key = extract_key_from_comments(comments)
    return key if key in camelot_to_pitch else None


def describe(t):
    """One line naming a track, with what explains a gap."""
    notes = []
    if not t['local']:
        notes.append('no local file')
    if t['drm']:
        notes.append('DRM')
    if not t['comments']:
        notes.append('no Comments')
    elif not mixer_key(t['comments']):
        notes.append(f"comment: {t['comments'][:40]!r}")
    if t['added']:
        notes.append(f"added {t['added']}")
    kind = 'video' if 'MASTER LIST DJ VIDEO' in t['playlists'] else 'audio'
    line = f"  {t['artist'] or '(no artist)'} - {t['title']}  [{kind}]"
    return line + (f"  ({'; '.join(notes)})" if notes else '')


def pct(n, total):
    return f"{n / total:.2%}" if total else "n/a"


def main():
    parser = argparse.ArgumentParser(description='DJ library coverage audit (read-only).')
    parser.add_argument('--summary', action='store_true', help='Counts only, no track lists')
    args = parser.parse_args()

    with open(GENRES_FILE, encoding='utf-8') as fh:
        canonical = set(json.load(fh))

    tracks = load_tracks()
    total = len(tracks)
    per_playlist = Counter(p for t in tracks for p in t['playlists'].split(';'))
    in_both = sum(1 for t in tracks if ';' in t['playlists'])

    no_year = [t for t in tracks if t['year'] == 0]
    no_genre = [t for t in tracks if not t['genre'].strip()]
    off_taxonomy = Counter(t['genre'] for t in tracks
                           if t['genre'].strip() and t['genre'] not in canonical)
    excluded = [t for t in tracks if t['excluded']]
    eligible = [t for t in tracks if not t['excluded']]
    no_bpm = [t for t in eligible if t['bpm'] == 0]
    no_key = [t for t in eligible if not mixer_key(t['comments'])]
    to_fix = [t for t in eligible if t['bpm'] == 0 or not mixer_key(t['comments'])]
    year_or_genre = {t['pid'] for t in no_year + no_genre}

    print(f"DJ library coverage - {datetime.datetime.now():%Y-%m-%d %H:%M}")
    print(f"DJ tracks: {total:,} unique ("
          + ", ".join(f"{p} {per_playlist[p]:,}" for p in DJ_PLAYLISTS)
          + f"; in both: {in_both})\n")

    print(f"Missing year:          {len(no_year):>5}  ({pct(len(no_year), total)})")
    print(f"Missing genre:         {len(no_genre):>5}  ({pct(len(no_genre), total)})")
    off_total = sum(off_taxonomy.values())
    detail = ", ".join(f"{g!r} ({n})" for g, n in off_taxonomy.most_common())
    print(f"Off-taxonomy genre:    {off_total:>5}  " + (f"in {len(off_taxonomy)} strings: {detail}" if detail else ""))
    print(f"Genre strings in use:  {len({t['genre'] for t in tracks if t['genre'].strip()}):>5}\n")

    print(f"Mixed In Key exclusions: {len(excluded)} tracks, left out of the BPM/key counts")
    print(f"Missing BPM:           {len(no_bpm):>5}  ({pct(len(no_bpm), len(eligible))} of {len(eligible):,})")
    print(f"No mixer-readable key: {len(no_key):>5}  ({pct(len(no_key), len(eligible))})")
    print(f"Tracks to fix:         {len(to_fix):>5}  (missing BPM or key)\n")

    yg_ok = len(year_or_genre) / total < YEAR_GENRE_LIMIT if total else False
    print("Standing Condition (Library):")
    print(f"  year/genre under 5% missing: {'met' if yg_ok else 'NOT met'} "
          f"({pct(len(year_or_genre), total)})")
    print(f"  BPM and key on every eligible track: {'met' if not to_fix else 'NOT met'} "
          f"({len(to_fix)} to fix)")
    print(f"  genres on the taxonomy: {off_total} off-taxonomy track(s)")

    if args.summary:
        return
    for title, group in (("Missing BPM", no_bpm), ("No mixer-readable key", no_key),
                         ("Missing year", no_year), ("Missing genre", no_genre)):
        if group:
            print(f"\n=== {title} ({len(group)}) ===")
            for t in sorted(group, key=lambda t: (t['artist'].lower(), t['title'].lower())):
                print(describe(t))


if __name__ == '__main__':
    main()
