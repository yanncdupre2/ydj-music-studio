#!/usr/bin/env python3
"""Phase 2: Interactive batch updater for Apple Music metadata.

Reads a recommendations JSON (with all 4 sources filled in) and presents
each track for a single-keypress decision: 1 (primary), 2 (alternate), S (skip).

Usage:
    python3 tag_tracks.py --input /tmp/recommendations.json
    python3 tag_tracks.py --input /tmp/recommendations.json --dry-run
"""
import argparse
import json
import os
import subprocess
import sys
import termios
import tty

# Allow imports from library-management/ and parent
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from sources.genre_mapper import YDJ_GENRES
from common.apple_music import verify_track


def getch():
    """Read a single character from stdin without waiting for Enter."""
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        ch = sys.stdin.read(1)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
    return ch


def _applescript_string(text):
    return text.replace('\\', '\\\\').replace('"', '\\"')


def update_track_metadata(track_id, year, genre, artist=None, name=None):
    """Update year and/or genre of the track with this database ID. Returns True on success.

    The track is found by its database ID only, never by artist + name: two copies of
    a song can share both (an older purchase, an Apple Music copy, "Love to Go" next to
    "Love To Go" since Music compares names without case), and a name lookup wrote to
    whichever copy came first. When artist and name are given, the write is refused
    unless that ID's track has exactly that artist and name (case included).

    Args:
        track_id: Database ID of the track to write
        year: Year to set (or None to skip)
        genre: Genre to set (or None to skip)
        artist: Expected artist (optional guard)
        name: Expected track name (optional guard)
    """
    updates = []
    if year:
        updates.append(f'set year of targetTrack to {int(year)}')
    if genre:
        updates.append(f'set genre of targetTrack to "{_applescript_string(genre)}"')

    if not updates:
        return True

    update_commands = '\n        '.join(updates)
    guard = ''
    if artist and name:
        guard = f'''
        considering case
            if (artist of targetTrack) is not "{_applescript_string(artist)}" or (name of targetTrack) is not "{_applescript_string(name)}" then
                return "error: track {track_id} is " & (artist of targetTrack) & " - " & (name of targetTrack)
            end if
        end considering'''

    script = f'''
    tell application "Music"
        try
            set targetTrack to (first track of library playlist 1 whose database ID is {int(track_id)})
        on error errMsg
            return "error: " & errMsg
        end try{guard}
        {update_commands}
        return "success"
    end tell
    '''

    try:
        result = subprocess.run(
            ['osascript', '-e', script],
            capture_output=True, text=True, check=True
        )
        out = result.stdout.strip()
        if out != "success":
            print(f"  {out}")
        return out == "success"
    except subprocess.CalledProcessError as e:
        print(f"  error: {e.stderr.strip()}")
        return False


def main():
    parser = argparse.ArgumentParser(description='Interactive batch tagger for Apple Music')
    parser.add_argument('--input', required=True, help='Recommendations JSON file')
    parser.add_argument('--dry-run', action='store_true', help='Show what would be updated without writing')
    args = parser.parse_args()

    with open(args.input, 'r') as f:
        recommendations = json.load(f)

    total = len(recommendations)
    updated = 0
    skipped = 0
    errors = 0

    print(f"{'='*60}")
    print(f"BATCH TAGGER — {total} tracks")
    if args.dry_run:
        print("(DRY RUN — no changes will be written)")
    print(f"{'='*60}")

    for i, rec in enumerate(recommendations, 1):
        consensus = rec.get('consensus', {})
        year = consensus.get('year')
        primary = consensus.get('genre_primary')
        alternate = consensus.get('genre_alternate')
        confidence = consensus.get('confidence', '?')

        # Header line
        year_str = str(year) if year else '????'
        print(f"\n[{i}/{total}] {rec['artist']} - {rec['name']} | Year: {year_str} ({confidence})")

        # Options
        opt1 = primary or '(none)'
        line = f"  1: {opt1}"
        if alternate:
            line += f"  |  2: {alternate}"
        line += "  |  S: Skip"
        print(line)

        # Wait for keypress
        sys.stdout.write("  > ")
        sys.stdout.flush()
        while True:
            ch = getch().upper()
            if ch == '1' and primary:
                genre = primary
                break
            elif ch == '2' and alternate:
                genre = alternate
                break
            elif ch == 'S':
                genre = None
                break
            elif ch == '\x03':  # Ctrl-C
                print("\nAborted.")
                sys.exit(1)

        if ch == 'S':
            print("S — skipped")
            skipped += 1
            continue

        print(f"{ch} — {genre}")

        # The prompt above identified this track by artist + name, but the write
        # resolves it by database ID. IDs go stale between the research run that
        # captured them and this tagging run, so confirm the ID still points at
        # the track the user just approved before writing anything to it.
        matches, actual_artist, actual_name = verify_track(
            rec['track_id'], rec.get('artist', ''), rec.get('name', '')
        )
        if not matches:
            print(f"  SKIPPED track {rec['track_id']}: ID mismatch!")
            print(f"    Expected: {rec.get('artist')} - {rec.get('name')}")
            print(f"    Actual:   {actual_artist} - {actual_name}")
            errors += 1
            continue

        if args.dry_run:
            print(f"  (dry run) Would set year={year}, genre={genre}")
            updated += 1
        else:
            ok = update_track_metadata(
                rec['track_id'], year, genre,
                artist=rec.get('artist'),
                name=rec.get('name')
            )
            if ok:
                updated += 1
            else:
                print(f"  ERROR updating track {rec['track_id']}")
                errors += 1

    # Summary
    print(f"\n{'='*60}")
    print(f"Done: {updated} updated, {skipped} skipped, {errors} errors")
    print(f"{'='*60}")


if __name__ == '__main__':
    main()
