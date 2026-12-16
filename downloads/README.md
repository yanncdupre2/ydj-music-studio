# Downloads - YouTube acquisition and renaming

Gets songs from YouTube into files Apple Music imports as they are: H.264/AAC
`.mp4` for music videos, AAC `.m4a` for uploads that are only a still picture over
the audio, all named `Artist - Title (type)`.

## The flow

1. **Queue** - add the song to the **"ydj dl"** YouTube playlist (the to-get queue).
2. **Download** - run `/ydj-dl` in Claude Code, or the yt-dlp command below.
3. **Rename** - dry-run `rename_youtube.py`, review it, then `--apply`.
4. **Import** the files into Apple Music by hand.
5. **Tag** - year and genre with `/fill-missing-genres-years`; BPM and Camelot key
   with a Mixed In Key pass (see `../PLANNING.md`, Architecture Decisions).

No conversion step: the yt-dlp config only produces H.264/AAC `.mp4`.

## yt-dlp config

`~/.config/yt-dlp/config` (outside this repo) applies to every yt-dlp run:

- **Format:** H.264 video at 1080p or less plus M4A (AAC) audio, merged into
  `.mp4`. If that pair isn't offered it takes a single H.264 file at 1080p or
  less, then the best single file.
- **Output:** `~/Movies/YouTube Downloads/<title>.mp4`
- **No embedded metadata or thumbnails** - tags are set in Apple Music.
- `--no-overwrites`, `--progress`
- **Cookies from Safari** (YouTube Premium). Safari must be signed in to the
  YouTube account that owns the "ydj dl" playlist (`../PROJECT-LOCAL-CONTEXT.md`).

## Downloading the "ydj dl" playlist (`/ydj-dl`)

The full procedure is `../.claude/commands/ydj-dl.md`. Without Claude Code:

```bash
yt-dlp --download-archive ~/.config/yt-dlp/ydj-dl-archive.txt \
  --print-to-file 'after_move:%(.{filepath,artists,channel})j' ~/.config/yt-dlp/ydj-dl-sources.jsonl \
  "https://www.youtube.com/playlist?list=PL_S6BfDZ5FTYSBd1-eE1ZAY6ISaevy30R"
```

- **Download archive** `~/.config/yt-dlp/ydj-dl-archive.txt` - one line per video
  fully downloaded. Re-runs skip those, so the playlist never needs emptying.
  A failed download (unavailable, private, blocked by a rights claim) is not in
  the archive and is retried on the next run.
- **Sources file** `~/.config/yt-dlp/ydj-dl-sources.jsonl` - one JSON line per
  download: its path, the artist YouTube Music credits, and the channel. The
  rename step uses it to name uploads whose title has no artist.
- Both files are append-only: never edit or delete them by hand. Never delete and
  recreate the "ydj dl" playlist either; its ID would change.
- `The playlist does not exist` means Safari is not signed in to the right account.

A single video downloads with `yt-dlp "https://www.youtube.com/watch?v=..."`. It
skips the archive and the sources file, so the rename step can't take the artist
from YouTube for it.

## Renaming (`rename_youtube.py`)

Run from the project root with the venv (the script imports pandas through
`common/apple_music.py`):

```bash
venv/bin/python3 downloads/rename_youtube.py              # dry run: shows what would change
venv/bin/python3 downloads/rename_youtube.py --apply      # rename; still pictures become .m4a
venv/bin/python3 downloads/rename_youtube.py --dir PATH   # another folder
venv/bin/python3 downloads/rename_youtube.py --no-probe   # names only: don't look at the picture
```

It reads every `.mp4` in `~/Movies/YouTube Downloads/` and ignores other files.

### Names it produces

```
Artist - Title (Video).mp4               music video
Artist - Title (Lyrics Video).mp4        lyrics video
Artist - Title (Visualizer Video).mp4    visualizer ("Official Visual")
Artist - Title (Live Video).mp4          live performance ("(LIVE)")
Artist - Title [Karaoke].mp4             karaoke (square brackets)
Artist ft. Guest - Title (Remix).mp4     featured artist and remix kept
Artist - Title.m4a                       still picture: audio only
```

- **Artist or title first?** YouTube titles come both ways. A live list of the
  Apple Music library's artists (read by AppleScript) decides, and an exactly
  matched artist gets the library's spelling ("ERASURE" -> "Erasure") when the
  library spells that artist only one way.
- **Noise removed:** "Official Music Video", quality words (4K, HD), "AI
  Remastered" upscale tags, record-label credits ("[Ultra Records]"), karaoke
  channel names, emoji.
- **Slashes:** no "/" in any library filename. yt-dlp's "⧸" stand-in becomes
  " + ", except inside a library artist's name ("AC⧸DC" -> "AC DC").
- **Mashups:** `Artist 1 & Artist 2 - Song A + Song B (Credit Mashup)`. The full
  naming rules are in `../PROJECT-LOCAL-CONTEXT.md`, "YouTube Downloading".
- **Same target name twice:** the later file gets " (2)".

### Video or still picture

A file whose name gives no type gets three frames checked (at 20%, 50% and 80%
of its length, at 64x36 in grayscale):

- **Moving picture** - " (Video)" is added.
- **Still picture** (mean frame difference under 0.02) - listed under "Still
  picture". On `--apply` its AAC audio is copied to `Artist - Title.m4a` without
  re-encoding, the two lengths are checked to agree within a second, and the
  `.mp4` goes to the Trash. Audio that isn't AAC is reported and the file left
  as it is.

The 0.02 threshold rests on 2 still uploads and 100 library videos. A slow
animated cover or a mostly static lyric video could be judged wrong, so read
the still-picture list in each dry run. A slideshow fails the other way: when
the three frames land on different slides it reads as a moving picture
(2026-12-15: a 5-6 slide, mostly-text slideshow got " (Video)"; a TODO tracks
the fix). Check the " (Video)" additions too.

### No artist in the title

"Hey Jude (Remastered 2015)" from "The Beatles - Topic" gets the artist YouTube
Music credits, from the sources file (noted "artist from YouTube"). Without one it
uses the channel when the channel is a library artist ("Deep Purple Official").
A label or fan channel gives nothing, and the file is listed under "No artist
detected - please review".

### Review before `--apply`

The parser still gets some titles wrong. Read the whole dry run, fix outliers by
hand, and watch for a song already in the library or an upload from a label or
fan channel.

## A file that isn't H.264/AAC

Nothing in the flow produces one. A stray file from another source converts by
hand:

```bash
# H.264 + AAC in another container (.mkv): copy the streams, no quality loss
ffmpeg -i in.mkv -c copy -movflags +faststart out.mp4

# VP9/AV1 video or Opus audio: re-encode, 1080p at most
ffmpeg -i in.webm \
  -vf "scale='min(1920,iw)':'min(1080,ih)':force_original_aspect_ratio=decrease:force_divisible_by=2" \
  -c:v libx264 -crf 21 -preset medium -c:a aac -b:a 192k -movflags +faststart out.mp4

# Opus audio file
ffmpeg -i in.opus -c:a aac -b:a 192k -movflags +faststart out.m4a
```

Then move the original to the Trash. The five shell scripts that did this in
bulk for the old MKV/Opus downloads were retired on 2026-12-09; they are in Git
history.

## Files

| Path | What it is |
|---|---|
| `rename_youtube.py` | The renamer |
| `CLAUDE.md` | Agent context for this folder |
| `../.claude/commands/ydj-dl.md` | The `/ydj-dl` procedure |
| `~/.config/yt-dlp/config` | yt-dlp settings (outside the repo) |
| `~/.config/yt-dlp/ydj-dl-archive.txt` | Videos already downloaded |
| `~/.config/yt-dlp/ydj-dl-sources.jsonl` | Artist and channel of each download |
| `~/Movies/YouTube Downloads/` | Where downloads land |

## Dependencies

- **yt-dlp** - Homebrew, `/opt/homebrew/bin/yt-dlp`
- **ffmpeg / ffprobe** - Homebrew, `/opt/homebrew/bin` (the frame check and the
  `.m4a` copy)
- **Project venv** - `venv/bin/python3`
- **Music.app** - its artist list is read live by AppleScript
