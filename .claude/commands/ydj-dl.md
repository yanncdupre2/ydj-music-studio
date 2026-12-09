Download every new song from the "ydj dl" YouTube playlist, then dry-run the rename.

## Workflow

You are working in the `ydj-music-studio` project. Downloads use the global yt-dlp
config at `~/.config/yt-dlp/config` (h264 ≤1080p, Safari cookies, saves to
`~/Movies/YouTube Downloads/`).

- **Playlist:** `https://www.youtube.com/playlist?list=PL_S6BfDZ5FTYSBd1-eE1ZAY6ISaevy30R`
- **Download archive:** `~/.config/yt-dlp/ydj-dl-archive.txt` — one line per video
  yt-dlp has fully downloaded. It lets re-runs skip songs already fetched (renaming
  defeats `--no-overwrites`), so the playlist never needs emptying. Never edit or
  delete it by hand.
- **Sources file:** `~/.config/yt-dlp/ydj-dl-sources.jsonl` — one JSON line per
  downloaded file: its path, the artist YouTube Music credits (`artists`) and the
  channel. The rename step reads it to name uploads whose title has no artist
  ("Hey Jude (Remastered 2015)" from "The Beatles - Topic"). Append-only; never edit
  it by hand.

### Step 1: Download (ONE command, run in the background)
```bash
yt-dlp --download-archive ~/.config/yt-dlp/ydj-dl-archive.txt \
  --print-to-file 'after_move:%(.{filepath,artists,channel})j' ~/.config/yt-dlp/ydj-dl-sources.jsonl \
  "https://www.youtube.com/playlist?list=PL_S6BfDZ5FTYSBd1-eE1ZAY6ISaevy30R"
```
Run it with `run_in_background` and wait for it to exit; do not poll. Do not pass
`--ignore-errors` / `--abort-on-error` overrides — the config's defaults apply.

If it fails with `The playlist does not exist`, the Safari session is not signed in
to the YouTube account that owns the playlist. Stop and tell the user to open the
playlist URL in Safari while signed in, then re-run.

### Step 2: Report
From the output, report to the user:
- How many entries the playlist had, how many were downloaded this run, and how many
  were skipped as already in the archive
- Every entry that **failed** (unavailable, private, age-gated, format error), by
  title — these are NOT in the archive, so the next run retries them

### Step 3: Rename dry-run
```bash
cd /Users/fydupre/Projects/ydj-music-studio && venv/bin/python3 downloads/rename_youtube.py
```
(The project venv is required: the script imports pandas.) Besides fixing names, the
dry-run samples three frames of every file whose name gives no type:
- **moving picture** → ` (Video)` is added
- **still picture** (a cover over the audio) → listed under "Still picture": on apply,
  the AAC audio is copied to `Artist - Title.m4a` without re-encoding and the `.mp4`
  goes to the Trash
- **no artist in the title** → the artist YouTube Music credits, from the sources file
  (noted "artist from YouTube"); with none, the file is listed for review

Show all of it — renames, still pictures, files for review — and point out judgment
calls (a duplicate of something already in the library, a label or fan channel's
upload, a title the script left odd). Only run
`venv/bin/python3 downloads/rename_youtube.py --apply` after the user approves.
