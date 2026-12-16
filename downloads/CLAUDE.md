# Downloads - AI Agent Context

This subfolder gets songs from YouTube into Apple-ready files with consistent names.
`README.md` is the full reference; this file is what an agent must not get wrong.

## Quick Context

**Flow:** "ydj dl" YouTube playlist -> `/ydj-dl` (yt-dlp) -> `rename_youtube.py`
dry run -> owner approves -> `--apply` -> owner imports into Apple Music.

**Formats:** the global yt-dlp config (`~/.config/yt-dlp/config`) only produces
H.264/AAC `.mp4`, so there is no conversion step. Still-picture uploads become
AAC `.m4a` by stream copy. The old MKV/Opus shell scripts were retired 2026-12-09.

## Key Files

- `rename_youtube.py` - the renamer: parse the title, pick artist vs. title with
  the live Apple Music artist list, clean tags, check the picture, rename
- `../.claude/commands/ydj-dl.md` - the `/ydj-dl` procedure (download, report, rename dry run)
- `../common/apple_music.py` - `get_all_artists_from_app()`, the live artist list
- Outside the repo: `~/.config/yt-dlp/config`, `ydj-dl-archive.txt`,
  `ydj-dl-sources.jsonl` (same folder), downloads in `~/Movies/YouTube Downloads/`

## Execution Constraints

- **Dry run first, always.** Show the owner the whole dry run (renames, still
  pictures, files for review) and point out judgment calls. Run `--apply` only
  after they approve it.
- **Use the venv:** `venv/bin/python3 downloads/rename_youtube.py` from the
  project root. Bare `python3` lacks pandas.
- **Never edit or delete** `ydj-dl-archive.txt` or `ydj-dl-sources.jsonl`; both
  are append-only. Never delete or recreate the "ydj dl" playlist (its ID is in
  the `/ydj-dl` command).
- **Trash, never `rm`:** a replaced `.mp4` goes to `~/.Trash` (`move_to_trash()`),
  which never overwrites a file already there.
- **No "/" in any filename.** yt-dlp's "⧸" becomes " + " (reserved for mashups),
  or a space inside a library artist's name ("AC/DC" -> "AC DC").
- **Mashups:** `Artist 1 & Artist 2 - Song A + Song B (Credit Mashup)`, original
  artists in song order; no credit, no "Mashup" word. Official "x" / "vs"
  credits are not mashups. Full rules: `../PROJECT-LOCAL-CONTEXT.md`, "YouTube
  Downloading".
- **Type labels match the library's:** `(Video)`, `(Lyrics Video)`,
  `(Visualizer Video)`, `(Live Video)`, `[Karaoke]`.

## Changing the parser

`rename_youtube.py` is mostly regular expressions grown one download batch at a
time, and a fix for one layout can break another. Before committing a change, run
the old and new versions over the library's existing titles and "Artist - Name"
strings and read every decision that changed; each should be a fix. This was the
check for the 2026-12-05 and 2026-12-08 batches (2,257 titles, 2,349 strings).

The still-picture threshold (`STILL_THRESHOLD = 0.02`) rests on 2 stills and 100
library videos. If a dry run misjudges a slow animated cover or a static lyric
video, record the case before moving the threshold. Known miss: a slideshow with
a few slides passes as a moving picture, because the three frames land on
different slides (TODO.md tracks a scene-change check). Point out " (Video)"
additions that may be slideshows.

## Related Files

- `../PLANNING.md` - program scope; Downloads is the acquisition step
- `../PROJECT-LOCAL-CONTEXT.md` - "YouTube Downloading": naming rules, Safari account
- `../library-management/` - tagging after import (year/genre; BPM/key via Mixed In Key)
