# YDJ Music Studio

A comprehensive DJ music production and library management system for organizing, tagging, and optimizing music collections. Combines intelligent playlist optimization (with a Rust SA + Held-Karp engine), automated metadata management for Apple Music libraries, YouTube media processing, karaoke video preparation for FCP overlay blending, and repair of music videos (baked-in bars, burned-in logos).

## Overview

YDJ Music Studio addresses six core workflows for DJs:

1. **Playlist Optimization** — Harmonic mixing via Camelot wheel + BPM continuity. Rust engine combines simulated annealing with Held-Karp exact DP for n ≤ 20 (provably optimal, seconds at that size).
2. **Library Management** — Live AppleScript reads/writes, LLM-powered genre tagging from a canonical 31-genre taxonomy, interactive duplicate/inconsistency resolution.
3. **YouTube Downloads** — yt-dlp downloads straight to Apple-ready H.264/AAC `.mp4` → rename to `Artist - Title (Video/Karaoke/Lyrics Video)` format using a live Apple Music artist list; still-picture uploads kept as `.m4a` audio.
4. **Karaoke Video Prep** — Luminance-LUT pipeline turning a karaoke YouTube video into a black/white/sung-color overlay layer for Final Cut Pro `screen`/`add` blending. Optional `--no-lut` mode preserves multi-color text on a black background. Intro/outro preserve-or-blackout, zoom in/out, inverted-band polarity, outline halo, background darken, and a SwiftUI front-end.
5. **Video Repair** — `pillarbox/` finds videos whose picture doesn't fill 16:9 and crops or non-linearly fills them; `delogo/` finds fixed logos and credit text burned into a video and erases them while they are on screen. Both swap results into the library in place, with a backup and audio/tags verified unchanged.
6. **VDJ Video** — `vdj-video/` keeps the picture of a VirtualDJ mix export (an extended or remix track played untouched, the radio-edit music video cue-jumped or looped to follow it) and puts the original audio track back in place of VirtualDJ's re-encode, lined up to the sample and checked (`/vdj-swap`).

## Key Features

### Mixer (Playlist Optimization)
- Harmonic mixing using Camelot wheel with ±1 semitone key shifting
- BPM continuity optimization with configurable thresholds
- Rust SA engine via PyO3. One benchmark (2026-02-17, 17-track playlist) measured 0.2 → 12.0 attempts/s and ~3,500 attempts in 5 min; a single measurement, not a general guarantee
- Held-Karp exact DP optimizer for n ≤ 20 tracks (global optimum guaranteed; measured 0.43s at n=17, 4.2s at n=20)
- Reads "Mixer input" Apple Music playlist directly via AppleScript (no XML hardcoding)
- Bridge key/BPM hints rendered as `>>` rows between tracks for high-cost transitions

### Library Management
- Canonical 31-genre taxonomy with compound categories (e.g., "EDM, House, Techno")
- 4-source consensus tagging (duplicates / LLM knowledge / web search / MusicBrainz)
- Live AppleScript writes for year + genre (no XML refresh dependency)
- Interactive single-keypress tagger (`tag_tracks.py`) and inconsistency resolver (`resolve_tagger.py`)
- Artist spelling cleanup (`artist_spellings.py`): one spelling per artist, MusicBrainz suggestions, journaled writes with undo
- `/fill-missing-genres-years` and `/resolve-inconsistencies` slash commands

### Downloads Processing
- yt-dlp configured for H.264 ≤1080p + AAC merged into `.mp4`, with Safari cookies for YouTube Premium; no conversion step needed
- `/ydj-dl` downloads the "ydj dl" playlist with a download archive, so re-runs skip songs already fetched
- `rename_youtube.py` normalizes downloads using a live Apple Music artist list (~5s for 3,700 artists, no CSV/XML staleness)
- Picture check: moving pictures get "(Video)"; still-picture uploads have their AAC audio copied to `.m4a` without re-encoding

### Karaoke Video Processing (`karaoke-process`)
- Luminance-LUT pipeline: grayscale → 3-band mapping (`< lo` → black, mid → white, `≥ hi` → sung-color) for clean FCP overlay blending
- `--no-lut` opt-out preserves the original multi-color text (per-singer colors in duets) on a black background; uses `-lo` as a floor-to-black threshold
- Configurable edge masking (full strips or `--corners-only`) to hide channel logos/watermarks
- Independent intro/outro segments (`--intro-preserve`, `--intro-blackout`, `--outro-preserve`, `--outro-blackout`)
- `-z N%` — uniform centered zoom (positive scales up + crops; negative scales down + center-pads with black for channels where lyrics sit too close to the edges)
- `--invert-bands` — swap mid/high LUT outputs (rescues channels where unsung is brighter than sung, e.g. Party Tyme)
- `--outline N` — high-contrast two-ring gray halo (default 2; 0 disables) for readability over busy backgrounds
- `--bg-color HEX` (+ `--bg-strength`, `--bg-range`, `--bg-blend`) — background darken for Karafun-style colored backgrounds
- `--sung-color HEX` — customize the sung-text color (default green `00C800`)
- Still-frame mode (`-f SECONDS`) for fast threshold/mask tuning
- SwiftUI GUI front-end (`KaraokeProcessGUI.app`) with live previews, persisted presets, foreground progress bar, and Finder Quick Action wrapper

### Video Repair (`pillarbox/`, `delogo/`)
- `pillarbox/scan.py` reports every video in `MASTER LIST DJ VIDEO` with bars baked into the picture (cached; HTML report with thumbnails)
- `pillarbox/widen.py` fills 16:9 with a non-linear stretch, or crops to the real picture; 5:4 PAL pictures are shape-corrected
- `delogo/delogo.py` detects fixed overlays whatever their colour (edges that hold still while the picture changes), tracks when each is on screen, and erases it with ffmpeg `removelogo`; a preview image shows each mask and result
- `pillarbox/apply.py` swaps results into the library in place: `-backup` copy, verification (same frames, bit-identical audio, identical tags incl. Serato / Mixed In Key cues), log, `--restore`, `--trash-backups`. `--delogo` swaps in a `[delogo].mp4` you have watched; it never renders one unreviewed

## Quick Start

### Prerequisites
- macOS with Apple Music
- Python 3.x
- ffmpeg/ffprobe (install via `brew install ffmpeg`)

### Setup
```bash
cd ~/Projects/ydj-music-studio
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Export Apple Music Library
1. Open Apple Music → File → Library → Export Library
2. Save as `~/YDJ Library.xml`

### Back Up the Apple Music Library (before any bulk write)
```bash
venv/bin/python common/library_backup.py backup --note "before X"  # verified clone; Music can stay open
venv/bin/python common/library_backup.py list
venv/bin/python common/library_backup.py restore NAME              # then Option-launch Music → Choose Library
```

### Run Mixer
```bash
./run-mixer.sh                  # uses Rust engine (built once via maturin) with Python fallback
```

### Build Rust Mixer Engine (one-time after clone)
```bash
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
source "$HOME/.cargo/env"
source venv/bin/activate
pip install maturin
cd src/ydj_mixer_engine && maturin develop --release
```

### Process YouTube Downloads
```bash
/ydj-dl                                        # Claude Code: download the "ydj dl" playlist + rename dry-run
yt-dlp "https://www.youtube.com/watch?v=..."   # uses ~/.config/yt-dlp/config
venv/bin/python3 downloads/rename_youtube.py   # dry-run rename (live Apple Music artist list)
venv/bin/python3 downloads/rename_youtube.py --apply  # rename; still-picture uploads become .m4a
```

### Karaoke Video Processing
```bash
karaoke-process "/path/to/karaoke.mp4"                                      # defaults
karaoke-process "/path/to/karaoke.mp4" -lo 40 -hi 200 --invert-bands -z 10  # Party Tyme polarity
karaoke-process "/path/to/karaoke.mp4" --no-lut -lo 50 --outline 2          # multi-color duet, lyrics on black
karaoke-process "/path/to/karaoke.mp4" --bg-color 4742B8 --bg-strength 95   # Karafun-style colored bg
```

See `karaoke-processing/karaoke-process.md` for the full reference (channel-specific starting points, tuning workflow, all options).

### Video Repair
```bash
venv/bin/python pillarbox/scan.py                        # report videos with baked-in bars -> pillarbox/data/report.html
venv/bin/python pillarbox/apply.py VIDEO                 # crop/fill in place, keeping "<name>-backup.mp4"

venv/bin/python delogo/delogo.py VIDEO --detect-only     # list fixed overlays + preview image (seconds)
venv/bin/python delogo/delogo.py VIDEO                   # render "VIDEO [delogo].mp4" next to it; watch it
venv/bin/python pillarbox/apply.py --delogo VIDEO        # swap the watched [delogo].mp4 in place

venv/bin/python pillarbox/apply.py --restore VIDEO       # undo either
venv/bin/python pillarbox/apply.py --trash-backups VIDEO # once happy: backups to the Trash
```

See `pillarbox/README.md` and `delogo/README.md` for how detection works and its limits.

### VDJ Video
```bash
venv/bin/python3 vdj-video/vdj_swap.py ~/Desktop/Untitled.mp4 --track-id ID --analyse  # offset, plan
venv/bin/python3 vdj-video/vdj_swap.py ~/Desktop/Untitled.mp4 --track-id ID            # build + check
```

`/vdj-swap` runs the whole job; see `vdj-video/README.md`.

## Project Structure

```
ydj-music-studio/
├── common/              # Shared utilities (Apple Music reader, genres taxonomy)
├── mixer/               # Playlist optimization (Camelot, SA, planning docs)
├── library-management/  # Tagging, cleanup, inconsistency resolver
├── downloads/           # YouTube downloads: rename, still pictures to .m4a
├── karaoke-processing/  # karaoke-process script + SwiftUI GUI + reference doc
├── pillarbox/           # Find + fix videos with bars baked in; in-place apply with backup
├── delogo/              # Find + erase fixed logos / credit text burned into a video
├── vdj-video/           # Original audio back on a VirtualDJ video-mix export
└── src/ydj_mixer_engine/# Rust SA + Held-Karp engine (PyO3/maturin)
```

Each subfolder contains its own `CLAUDE.md` for focused AI agent context and domain-specific README.

## Documentation

- **[PLANNING.md](PLANNING.md)** - Full project vision, strategy, and area breakdown
- **[PROJECT-LOCAL-CONTEXT.md](PROJECT-LOCAL-CONTEXT.md)** - Current operating knowledge: constraints, commands, paths, integrations
- **[SESSION-LOG.md](SESSION-LOG.md)** - Session history (older entries in [ARCHIVE/SESSION-LOG.md](ARCHIVE/SESSION-LOG.md))
- **[TODO.md](TODO.md)** - Canonical tasks and current next actions
- **Subfolder READMEs** - Domain-specific documentation for mixer, library-management, downloads, pillarbox, delogo, vdj-video

## Status by Area

- **Mixer** — Rust SA + Held-Karp engine (exact for n ≤ 20), live "Mixer input" playlist read, timestamped Markdown mix report with bridge hints, and opt-in `--export` write-back to a new Apple Music playlist. Open: choose the input playlist per run instead of the hardcoded name.
- **Library** — 4-source genre/year tagging, inconsistency resolver, live AppleScript year+genre writes (in production). Open: audit + fill missing BPM/key.
- **Downloads** — complete: `/ydj-dl` download of the "ydj dl" playlist to H.264/AAC `.mp4`, rename to `Artist - Title (type)`, still pictures to `.m4a`.
- **Karaoke** — `karaoke-process` script (`~/.local/bin/karaoke-process`) + SwiftUI GUI (`/Applications/KaraokeProcessGUI.app`), mature and in use.
- **Pillarbox** — scan, widen and in-place apply shipped; 231 videos converted in place. Open: categories not yet treated (see `PROJECT-LOCAL-CONTEXT.md`).
- **Delogo** — detection, erase and in-place swap (`apply.py --delogo`) shipped 2026-11-20; used per chosen video. Known false hit: static scenes with flickering light.
- **VDJ Video** — `vdj_swap.py` + `/vdj-swap` shipped 2026-12-27: AAC sources copied untouched, others to AAC 256k; refuses when the audio deck was looped, jumped or retimed.
- **Infra** — shared `common/` utilities, genre taxonomy, venv + Rust build, tested library backup/restore (`common/library_backup.py`).

See [PLANNING.md](PLANNING.md) for the design breakdown and [PROJECT-LOCAL-CONTEXT.md](PROJECT-LOCAL-CONTEXT.md) for current state.

## Technology Stack

- **Python 3.14** — pandas, numpy, mutagen
- **Rust + PyO3 + maturin** — mixer SA + Held-Karp optimizer (`src/ydj_mixer_engine/`)
- **Bash + ffmpeg** — media processing (downloads, karaoke-process); ffmpeg driven from Python for video repair (pillarbox, delogo) and VDJ video
- **AppleScript** — live Apple Music reads + writes (year, genre, playlists)
- **MusicBrainz API** — release dates and genre lookups for missing metadata

## License

Personal project for YDJ music production workflows.

## GitHub

https://github.com/yanncdupre2/ydj-music-studio
