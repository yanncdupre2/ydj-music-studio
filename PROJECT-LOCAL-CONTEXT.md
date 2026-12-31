# Project Specific Context

## Purpose
See `PLANNING.md` (Objective) for what this program is and which area serves
which. This file holds current operating knowledge only: constraints, commands,
paths, and integrations.

**Karaoke video processing pipeline**: `karaoke-processing/karaoke-process` is the single canonical script (the v1 prototype was retired 2026-05-09 once the consolidated script reached feature parity). On top of the basic luminance-LUT pipeline it offers: independent intro/outro segments via `--intro-preserve N` / `--intro-blackout N` / `--outro-preserve N` / `--outro-blackout N` (each side can preserve the segment unaltered or replace it with a fully black frame; pairs mutually exclusive; intro+outro must sum < duration); `-z PERCENT` (uniform centered zoom; positive = scale up + center-crop, negative = scale down + center-pad with pure black, range -100…100); `--invert-bands` (swap mid/high LUT bands — rescues Party Tyme/APT-style channels); `--outline N` (high-contrast two-ring gray halo, default 2); `--no-lut` (skip the LUT entirely; preserve multi-color text on a black background — useful for Party Tyme duets where different singers use different font colors; uses `-lo` as a floor-to-black threshold instead of the LUT low band); `-o OUTPUT_DIR` (redirect outputs); `--sung-color HEX` (customizable sung-text color, default `00C800`); and `--bg-color HEX` + `--bg-strength` / `--bg-range` / `--bg-blend` (optional background darken for Karafun-style colored backgrounds; bg-darken's `lutyuv` step also pulls chroma toward neutral 128 so matched pixels actually go to true black even without the LUT). Pipeline insertion order in body: `mask → bg-darken → zoom → (LUT or floor-to-black) → outline`; intro/outro branches stay untouched. The filter chain is a 3-way concat `[intro][body][outro]` (or 2-way / no-concat depending on which sides are active). A SwiftUI macOS app `karaoke-processing/karaoke-process-gui/` wraps the script with live previews, persisted presets (including bg-darken and applyLut fields), white aspect-ratio borders on all image panels, and a foreground progress bar driven by parsing ffmpeg stderr. The "Karaoke Process" Finder Quick Action opens the app on a right-clicked video; its source is in the automator-workflows repo. End-to-end validated on ROSÉ & Bruno Mars - APT (LUT mode), Depeche Mode/Christophe/Frank Sinatra Karafun samples (LUT + bg-darken), and Britney Spears - Criminal (Party Tyme, --no-lut + bg-darken + outline + zoomout).

## Status by Area
- **Mixer:** Rust SA + Held-Karp engine shipped (throughput measured 60x once, 2026-02-17, on a 17-track playlist (0.2 → 12.0 attempts/s) — a single benchmark, not a general guarantee; exact for n ≤ 20); live "Mixer input" reading, timestamped Markdown mix report, and opt-in `--export` write-back to a new Apple Music playlist (shipped 2026-06-27). **Open:** the input playlist name is still a string literal at `mixer/mixer.py:221` (`load_playlist_from_app("Mixer input")`) — track lists are no longer hardcoded, but the playlist name is.
- **Library:** 4-source genre/year tagging, inconsistency resolver, and live AppleScript year+genre writes in production. Measured 2026-11-24 (iTunesLibrary dump, 8,622 DJ tracks): 0 missing year or genre; 43 lack BPM, 49 lack a key the mixer can read (53 tracks; 9 are deliberate exclusions in playlist "Mixed in Keys Exlusions", leaving 44: 34 never run through Mixed In Key, 4 with dual keys like `10B/10A`); 30 genre strings in use, 2 off-taxonomy. BPM and key come from Mixed In Key, not from this repo. Re-measured 2026-12-10 with `library-management/coverage_audit.py` (8,683 DJ tracks, 11 in "Mixed in Keys Exlusions"): 0 missing year, genre or BPM; 1 track without a mixer-readable key, We Are the World 25, whose start/end pair `7B/12B` waits on the [mixer] start/end-key task. Artist spelling cleanup (`artist_spellings.py`) first run 2026-11-21: 81 artists, 714 tracks changed, 89 files moved; Björk switched to "Björk" 2026-11-22. 23 tracks refused with "File permission error (-54)" are cloud-only duplicates of local files that were fixed. The 151 cloud-only duplicates of downloaded tracks (those 23 included) were deleted by hand by 2026-12-08, after their playlist memberships and stars were carried to the downloaded copies (see `library-management/README.md`); the subscription track "XXL (Blue Stahli Remix)" now reads "Mylène Farmer". **Open:** 247 tracks have no artist at all.
- **Downloads:** complete — `/ydj-dl` + `rename_youtube.py`; the yt-dlp config yields H.264/AAC `.mp4`, so no conversion step. The MKV/Opus shell scripts were retired 2026-12-09 (Git history; one-off ffmpeg recipes in `downloads/README.md`).
- **Karaoke:** `karaoke-process` script + SwiftUI GUI mature and in use.
- **Pillarbox:** `scan.py` / `widen.py` / `apply.py` shipped 2026-11-10. First pass converted 231 videos in place (95 near-16:9 `letterbox-in-4x3` cropped, 13 `pillarbox-5x4` shape-corrected and filled, 123 `pillarbox-4x3` cropped to 4:3); backups checked and discarded. Not yet treated: 103 `letterbox-in-4x3` not near 16:9, 82 `pillarbox-other`, 21 `soft-sides` (about half false positives), and the 4:3 `native-narrow` files.
- **Delogo:** `delogo.py` shipped 2026-11-20. Validated on Erasure "Oh L'Amour (Ooh La La Extended Live Video)" (RobsonVJ logo + credit block, both found and erased), a synthetic orange-logo / translucent-cyan-text clip over sharp 1080p footage (exact spans, no false hits), and three clean videos. Known false hit: static scenes with flickering light (Metallica "One" 7:31). Writes `[delogo].mp4` next to the input; once watched, `pillarbox/apply.py --delogo` swaps it into the library in place (backup, verify, log). Opt-in per video, not a library sweep. No library video has been swapped yet. Hand overrides since 2026-12-10: `--span N=START-END` (exact on-screen time for a fade the tracker caught late) and `--box W:H:X:Y` (a rectangle filled with ffmpeg's `delogo`, for a logo on a bar edge). First used on Moon Ray - Comanchero (Video) before import: credit block by `--span 4=20-38.5`, corner logo by `--box 111:49:1074:624`.
- **VDJ video:** `vdj_swap.py` + `/vdj-swap` shipped 2026-12-27: keeps a VirtualDJ mix export's picture and puts the original audio track back (AAC copied untouched; anything else to AAC 256k), refusing when the audio deck was looped, jumped or retimed. First used on Alok & VIZE ft. Alida "Love Again (DawidDJ Remix) (Video)" (by hand, then re-run by the script to the same result); validated on synthetic exports for the copy, dropped-frame, trim and refusal paths.
- **Infra:** shared `common/` utils, genre taxonomy, venv + Rust build in place. Library backup/restore (`common/library_backup.py`) shipped and tested 2026-11-21.

## Constraints and Conventions

### Safety Constraints
- **AppleScript writes are live**: Year and genre updates go directly to Apple Music via AppleScript
- **Always backup before bulk operations**: `venv/bin/python common/library_backup.py backup --note "before X"`. Apple Music library contains 20,330 tracks (8,622 in the DJ playlists)
- **Interactive confirmation**: Tagger requires manual keypress (1/2/S) per track — no unattended bulk writes

### Genre Taxonomy Rules
- Use compound genres exactly as they appear in library (e.g., "EDM, House, Techno")
- 31 canonical genres; the list was derived from genres having 20+ songs
- A canonical genre may still be small inside the DJ subset (e.g. `Classical,
  Lyrical` has 5 DJ tracks but 1,459 library-wide). Small is not the same as
  off-taxonomy — only off-taxonomy strings need reclassifying
- As of 2026-09-19 the DJ subset uses 29 genre strings, 2 off-taxonomy:
  `Special` (2, deliberately retained) and `Alternative` (1, on a subscription
  track that no supported write path can reach)
- Compound genres solve "is it House or Techno?" ambiguity problem

### Code Conventions
- Python 3.x for all automation scripts
- Bash/shell scripts for media processing (ffmpeg-based)
- Each subfolder has its own `CLAUDE.md` for focused AI agent context
- Shared utilities go in `common/` folder

### File Naming
- Use kebab-case for folders: `library-management`, `ydj-music-studio`
- Python modules: snake_case (e.g., `apple_music.py`, `load_from_music_app.py`)
- Shell scripts: snake_case with `.sh` extension

## Architecture / Key Paths

### Project Structure
```
ydj-music-studio/
├── PLANNING.md                    # Identity, objective, scope, durable decisions
├── TODO.md                        # Canonical tasks (machine-maintained)
├── PROJECT-LOCAL-CONTEXT.md       # This file (how/where/with what)
├── SESSION-LOG.md                 # Session history (read via `gtd session context`)
├── ARCHIVE/SESSION-LOG.md         # Older session entries, oldest first
├── AGENTS.md                      # Agent entry point (read order)
├── CLAUDE.md                      # Provider redirect → AGENTS.md
├── README.md                      # User-facing overview
├── requirements.txt               # Python dependencies
├── .gtd/config.toml               # GTD project config (portfolio root, sources)
├── .gitignore                     # Exclude venv, data, media
│
├── common/                        # Shared utilities across subprojects
│   ├── apple_music.py             # XML reader + AppleScript playlist/metadata access
│   ├── load_from_music_app.py     # Bulk Apple Music library/playlist reader
│   ├── playlist_paths.swift       # Playlist file paths via iTunesLibrary framework (fast)
│   ├── genres.json                # Canonical 31-genre taxonomy
│   └── README.md
│
├── mixer/                         # Playlist optimization engine
│   ├── CLAUDE.md                  # Mixer-specific AI context
│   ├── mixer.py                   # Simulated annealing optimizer
│   ├── camelot.py                 # Camelot wheel system
│   ├── create_key_playlists.py    # One-time Candidates-playlist setup utility
│   └── README.md
│
├── library-management/            # Tagging, cleanup, organization
│   ├── CLAUDE.md                  # Library mgmt AI context
│   ├── cleanup.py                 # Discrepancy finder and resolver
│   ├── rename_music_file.py       # File renamer based on metadata
│   ├── research_tracks.py         # 4-source metadata research
│   ├── compilation_check/         # OCR a "Top 100" video, check its songs against the library
│   ├── coverage_audit.py/.swift   # DJ coverage: missing year, genre, BPM, mixer key (read-only)
│   ├── tag_tracks.py              # Interactive keypress tagger (live writes)
│   └── README.md
│
├── downloads/                     # YouTube download processing
│   ├── CLAUDE.md                  # Download processing AI context
│   ├── rename_youtube.py          # Rename YouTube downloads (Artist - Title format); still pictures to .m4a
│   └── README.md
│
├── venv/                          # Python virtual environment (gitignored)
├── karaoke-processing/            # Karaoke video processing batch tool
│   ├── karaoke-process            # Bash + ffmpeg script (installed at ~/.local/bin/karaoke-process)
│   ├── karaoke-process-gui/       # SwiftUI front-end (installed at /Applications/KaraokeProcessGUI.app)
│   └── karaoke-process.md         # Authoritative reference: goal/rationale, usage, options, channel-specific starting points, tuning workflow
├── pillarbox/                     # Find + fix videos with bars baked into the picture (see README)
│   ├── scan.py                    # Playlist scan -> data/report.html + report.csv (cached, read-only)
│   ├── widen.py                   # Non-linear 16:9 fill or crop-to-picture; copies audio + Serato/MIK tags
│   └── apply.py                   # In-place library conversion: "-backup" copy, verify, swap; log in data/conversions.log (--delogo swaps in a checked [delogo].mp4)
├── delogo/                        # Detect + erase fixed overlays (logos, credit text) burned into a video (see README)
│   └── delogo.py                  # Colour-agnostic detection, removelogo fill while on screen; preview in data/previews/
├── vdj-video/                     # Original audio back on a VirtualDJ video-mix export (see README; /vdj-swap)
│   ├── vdj_swap.py                # Offset check, build (x264 CRF 23 + AAC copy or 256k), verification
│   └── avcheck.swift              # AVFoundation check: both tracks playable, audio decodes in full
└── src/
    └── ydj_mixer_engine/          # Rust SA + Held-Karp engine
        ├── Cargo.toml             # pyo3 + rand deps
        ├── pyproject.toml         # maturin build config
        └── src/
            ├── lib.rs             # PyO3 module, optimize_mix() entry point
            ├── annealing.rs       # SA loop: timed outer loop, delta cost, escape mode
            └── cost.rs            # Edge cost on flat integer arrays, shift optimizer
```

### Key Files
- `library-management/research_tracks.py` - 4-source metadata research (duplicates, LLM, web, MusicBrainz)
- `library-management/tag_tracks.py` - Interactive single-keypress batch tagger (AppleScript writes)
- `library-management/compilation_check/` - Read a YouTube "Top 100" compilation's overlays (ffmpeg frames + Vision OCR) and report which songs the library has as video, audio or not at all (CSV); see its README
- `library-management/resolve_inconsistencies.py` - Phase 1: detect inconsistency groups + MusicBrainz research
- `library-management/resolve_tagger.py` - Phase 2: interactive resolver (Fix/Ignore/Skip per group)
- `library-management/sources/genre_mapper.py` - Genre mapping and consensus logic
- `library-management/sources/duplicates.py` - Source A: duplicate-based metadata inference
- `library-management/sources/musicbrainz.py` - Source D: MusicBrainz API queries
- `run-tagger.sh` - Wrapper to run tag_tracks.py from project root
- `run-resolver.sh` - Wrapper to run resolve_tagger.py from project root
- `mixer/create_key_playlists.py` - One-time utility: duplicates a template playlist and renames copies (used for Candidates playlists via AppleScript rename)
- `mixer/mixer.py` - SA optimizer: Rust engine (USE_RUST) with Python fallback; reads "Mixer input" playlist
- `mixer/OPTIMIZER-PLAN.md` - Python + Rust optimization roadmap (Phase B complete)
- `mixer/DOE-ANNEALING-PARAMS.md` - SA parameter DOE results (nominal values confirmed optimal)
- `src/ydj_mixer_engine/src/lib.rs` - PyO3 entry point: `optimize_mix()` and `optimize_mix_exact()` exported to Python
- `src/ydj_mixer_engine/src/annealing.rs` - Rust SA loop: timed multi-attempt, delta cost, escape mode
- `src/ydj_mixer_engine/src/cost.rs` - Edge cost, shift optimizer on flat integer arrays
- `src/ydj_mixer_engine/src/held_karp.rs` - Held-Karp DP exact optimizer (n ≤ 20)
- `common/apple_music.py` - XML reader + AppleScript playlist management (BPM/Comments/Rating fields)
- `common/genres.json` - Canonical 31-genre taxonomy
- `downloads/rename_youtube.py` - YouTube download renamer (uses Apple Music artist list for disambiguation)
- `karaoke-processing/karaoke-process` - Bash + ffmpeg script (single canonical version; v1 prototype retired 2026-05-09). Full feature set: `--intro-preserve` / `--intro-blackout` / `--outro-preserve` / `--outro-blackout` (independent intro/outro segment handling, mutually exclusive within each side; concat builder produces 0/2/3-way concat depending on what's active), `-z` (zoom; positive = scale up + crop, negative = scale down + center-pad with pure black), `--invert-bands`, `--outline N`, `--no-lut` (skip LUT, use `-lo` as floor-to-black threshold), `-o OUTPUT_DIR`, `--sung-color HEX`, `--bg-color HEX` + `--bg-strength` / `--bg-range` / `--bg-blend` (background darken via `colorkey`; lutyuv step also neutralizes chroma). Mirrored to `~/.local/bin/karaoke-process`.
- `karaoke-processing/karaoke-process.md` - Authoritative reference: goal/rationale, options, defaults, still-frame mode, output naming, channel-specific starting points (Musisi/Sing King/Party Tyme/APT), advanced-options section (intro/outro, zoom, invert-bands, outline, bg-color, no-lut), GUI app section, tuning workflow
- `karaoke-processing/karaoke-process-gui/` - SwiftUI macOS app source. SPM executable target. Build via `./build.sh` → `KaraokeProcessGUI.app` (ad-hoc codesigned). Sources: `App.swift` (entry + AppDelegate + AppState singleton + script discovery), `ContentView.swift` (top-row split + bottom-row split + status row), `ParametersPanel.swift` (2-col params + bottom Refresh bar + ColorPickers for sung-color and bg-color + Background darken section + Intro section + Outro section + Apply LUT toggle inline with thresholds header; observes `AVPlayerWrapper` directly so playhead reads are always live), `VideoPanel.swift` (NSViewRepresentable around AVPlayerView + AVPlayerWrapper with currentSeconds/durationSeconds/videoAspectRatio), `PreviewPanel.swift` (NSImage display with optional aspect-ratio white border), `Models.swift` (ProcessingParameters + Codable + CurrentPreset enum + IntroOutroMode enum; bg-darken + intro/outro + applyLut fields included), `Presets.swift` (PresetStore JSON persistence + save/delete + PresetSaveDialog + PresetDeleteDialog NSAlert flows; bg-darken + applyLut fields persist; intro/outro fields excluded from saved presets), `PreviewService.swift` (shells `karaoke-process -f -o cacheDir`, parses Created: paths from stdout, returns NSImages), `ProcessService.swift` (foreground Process with stderr streaming, `time=` regex parsing for progress bar, terminationHandler for cleanup).
- "Karaoke Process" Quick Action - single Run-Shell-Script action that calls `open -a /Applications/KaraokeProcessGUI.app "$f"` for each selected movie. Installed in `~/Library/Services/`. Canonical source: `~/Projects/automator-workflows/workflows/Karaoke Process.workflow` (this repo's older copy was retired 2026-11-22; never copy a workflow from here over the installed one). Right-click any video in Finder → Quick Actions → "Karaoke Process".
- `karaoke-processing/PROCESS PARTY TYME.workflow/` - Legacy reference workflow encoding the blue-background chromakey trick (drawbox blue cover + `colorkey=0x130FE6` over black). Now subsumed by `--no-lut` + `--bg-color` workflow; kept for historical reference.
- `karaoke-processing/Replace Lower Left Corner w BK (Sing King).workflow/` and `Replace Lower Right Corner w BK (Sing King).workflow/` - Legacy reference workflows for Sing King logo masking (now superseded by `--corners-only` + margin tuning).
- `~/Library/Application Support/KaraokeProcessGUI/presets.json` - User-saved processing presets (pretty-printed JSON, sorted-keys). Seeded with Sing King + Musisi on first launch; user owns it after that.
- `~/.local/bin/karaoke-process` - Installed canonical script (PATH-accessible from anywhere)
- `/Applications/KaraokeProcessGUI.app` - Installed GUI app; rebuild from `karaoke-processing/karaoke-process-gui/` and replace.
- `~/.config/yt-dlp/config` - yt-dlp configuration (h264/1080p, no metadata, Safari cookies)

## Run Commands / Environment

### Python Environment Setup
```bash
cd ~/Projects/ydj-music-studio
# Use python@3.14 explicitly: bare python3 is Homebrew's 3.15 (checked 2026-11-24)
/opt/homebrew/opt/python@3.14/bin/python3.14 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```
Then build the Rust mixer engine into the venv (see Rust Engine Build below).
To rebuild an existing venv, move the old one to the Trash first.

### Required Python Packages (requirements.txt)
- pandas (brings in python-dateutil and tzdata)
- numpy
- mutagen (audio file metadata)
- maturin (builds the Rust mixer engine)

`library-management/rename_music_file.py` imports tkinter, which Homebrew's
python@3.14 does not include on its own: it needs `python-tk@3.14` (installed
2026-11-24, Tk 9.1; the script imports cleanly, the GUI has not been opened
under Tk 9 yet).

### Library backup and AMPLibraryAgent
```bash
venv/bin/python common/library_backup.py backup --note "before X"   # verified clone, Music can stay open
venv/bin/python common/library_backup.py list
venv/bin/python common/library_backup.py restore NAME   # prepares "Music Library [restored NAME].musiclibrary"
venv/bin/python common/library_backup.py check          # which library Music uses now
```
Library: `~/Music/Music/Music Library.musiclibrary` (~0.5 GB; read from
`defaults read com.apple.Music library-url`). Backups: `~/Music/Music/YDJ Library
Backups/<date time>/` with `manifest.json`. Music's own update-time copies are in
`~/Music/Music/Previous Libraries.localized/`.

The database is held by **AMPLibraryAgent**, which outlives Music and saves to
disk only now and then (usually right after Music launches). Quitting Music does
not save. **Never signal the agent**: `launchctl kill` is refused, and a plain
SIGTERM can make it exit without saving (lost an unsaved playlist in testing) or
be ignored. Never replace the package's files while it runs; it writes its copy
back over them. Restore = Option-launch Music → Choose Library → pick the
prepared package; the original stays untouched, so switching back is the undo.

**Keep Music Media folder organized is ON** (confirmed 2026-11-21): editing a
track's artist or album makes Music move or rename its file on disk (accent
changes move files; case-only changes don't). Any artist-name write must expect
file paths to change: VirtualDJ then shows moved files as new songs without
their cue points (accepted), and pillarbox `conversions.log` paths go stale.

### DJ software
**VirtualDJ** is the DJ app (no Serato installed; the `com.serato.dj` tags in
files are written by Mixed In Key). Its database
`~/Library/Application Support/VirtualDJ/database.xml` (~54k entries, ~80k cue
points) is keyed by file path and written with CRLF line ends. **Never edit it
or its `.vdjfolder` / `.m3u` lists from a script**: on 2026-11-21 a text-mode
rewrite normalized the line ends, VirtualDJ judged the database broken and
started empty, and the original came back only from Time Machine. Reading is
fine. **djay Pro** identifies tracks by Apple Music persistent ID, so file moves
don't affect it.

### Subscription (Apple Music) tracks are not writable
A track with `cloud status = subscription` (a `.m4p` from an Apple Music
subscription) is **not reachable through `library playlist 1`** — neither
`whose database ID is ...` nor `whose artist is ... and name is ...` finds it.
Both are the lookups every writer in this repo uses, so no supported path can
retag one; it is addressable only through a playlist that contains it. Edit
those by hand in Music.app (Get Info → Genre), and expect the edit may not
survive a library re-sync. `verify_track()` returns `NOT_FOUND` for these, so
the taggers skip rather than mis-write — that is the guard working, not a bug.
Known instance: database ID `61063`, Indochine & Christine and the Queens "3SEX".

### Reading the Library (performance)
`common/load_from_music_app.py` reads one property across **every** track in a
single Apple Event (`genre of every track of library playlist 1`), then zips the
columns together. Cost scales with the number of *fields* (14 calls), not tracks:
the full 19,061-track library loads in **~6 seconds**.

Do not reintroduce the per-track pattern (`repeat ... set x to name of aTrack`).
That costs one Apple Event per property per track — ~267,000 events for this
library — and takes 20+ minutes. The legacy `get_tracks_batch()` /
`get_playlist_tracks_batch()` functions still contain it and are retained only
for compatibility; nothing calls them.

Two traps the bulk reader handles, both of which silently corrupt data if
ignored:
- **Never pass bulk output through `run_applescript()`.** It calls `.strip()`,
  and Python treats `\x1c`-`\x1f` as whitespace, so a trailing run of separators
  (i.e. every track whose value is empty) is silently eaten and that column comes
  back short. `_bulk_property()` strips only the newline.
- **Absent properties arrive as the literal text `missing value`**, not `""`.
  The field parsers normalize it.
`_fetch_tracks_bulk()` asserts every column has one entry per track and raises
rather than returning skewed rows.

**`location` is the exception:** Music resolves every file, so even the bulk form
costs ~0.2 s per track (~7 min for the 2,439-track video playlist, past
AppleScript's 2-minute timeout). For file paths use
`common.apple_music.get_playlist_file_paths()`, which runs
`common/playlist_paths.swift` against the library database through the
iTunesLibrary framework: ~9 s for the same playlist.

**Count playlists by unique track, not by entry.** Music sometimes stores the
last batch added to a playlist several more times as a block at the end (seen
2026-11-10: 9 videos x9 in `MASTER LIST DJ VIDEO`, 18 tracks x19 in
`MASTER LIST DJ AUDIO`). The repeats are real entries, so AppleScript's
`count of tracks` and the iTunesLibrary framework both include them, but they
are the same track and file, not duplicates on disk. Dedupe by persistent ID
before measuring, and remove repeats by hand in Music.app (Remove from
Playlist), which deletes no library track.

The trigger, found 2026-12-08: dragging several selected tracks onto a playlist
adds each one once per track dragged (10 tracks -> each x10; a MacRumors thread
on the macOS 27 Music app reports the same). Right-click -> Add to Playlist does
not repeat (96 tracks into `MASTER LIST Key and Energy Set (ALL)`, 0 repeats),
nor does AppleScript `duplicate` one track at a time (`add_tracks_to_playlist`,
mixer `--export`). The Add to Playlist menu did not offer a playlist nested
three folders deep; it appeared once the playlist was moved to the top level.

### Apple Music Integration
**Reading:** Smart playlists read directly via AppleScript (e.g., "Genre or Year Blank")
**Writing:** Year and genre updated via AppleScript (`tag_tracks.py`, `resolve_tagger.py`)
  - By database ID only; the write is refused unless that track has exactly the
    artist and name the user approved (case included). Never look a track up by
    artist + name to write it: same-named copies take the write (PLANNING.md,
    "Track identification")
**XML Export:** Used for bulk metadata reading (`~/YDJ Library.xml`)

**DJ coverage audit** (read-only, ~6 s through the iTunesLibrary framework): run
after an import or a Mixed In Key pass. It counts missing year, genre, BPM and
mixer-readable key over the two DJ playlists, by the mixer's own key rule, with
"Mixed in Keys Exlusions" left out of BPM/key:
```bash
venv/bin/python3 library-management/coverage_audit.py            # counts + every gap
venv/bin/python3 library-management/coverage_audit.py --summary  # counts only
```

**Replacing a track's file** (learned 2026-12-09 on two `.m4v` DJ videos that
Mixed In Key would not open):
- A `.m4v` from Apple's tools is an MP4 holding H.264 + AAC. Remux it with no
  transcoding: `ffmpeg -i in.m4v -map 0 -c copy -map_metadata 0 -movflags
  +faststart out.mp4`, and confirm each stream with
  `ffmpeg -i FILE -map 0:a:0 -c copy -f md5 -` (same for `0:v:0`) on both files.
- **Music re-reads the new file's tags when a track is relinked** and replaces
  the track's name and artist with them; "Keep Music Media folder organized"
  then moves the file to match. Before relinking, make the file's title and
  artist match the library (`-metadata title=… -metadata artist=…` on the
  remux). A `;` in ffprobe's title or artist means the file holds duplicate
  tag atoms: both custom `.m4v` videos (2025) carried the title 3 times and a
  "Florence & Yann Dupre" author credit twice. The 2026-11-11 Moon Ray
  relink took on the DJ ÖZGÜR file's name the same way.
- **Relinking by hand:** Music follows a file moved on the same disk, so moving
  the old file away does not break the link. Delete it, play the track, choose
  Locate and pick the new file. The track keeps its persistent ID, playlists
  and other metadata. VirtualDJ loses the cue points of a moved file (accepted;
  see PLANNING). A script could set `location` of a `file track` instead (the
  dictionary marks it writable), but that is untested here.
- **Swapping a better file in at the same path** needs no relink (2026-12-31,
  David Guetta - Megamashup (Video), 720p to 1080p, as `pillarbox/apply.py`
  does): write the old file's tags onto a copy of the new one with mutagen
  (they hold Mixed In Key's key, energy, beatgrid and cue atoms and Serato's
  markers), check the tags, streams and length, then `os.replace` it over the
  library file. Moving the old file to the Trash instead would not work: Music
  follows the moved file.

**Importing files** (learned on the 2026-11-11 Lefaou import, 1,449 MP3s):
- `add {files…} to user playlist "…"` is unreliable in batches: it can return
  no track IDs, add only part of the list, or add a track to the library but
  not to the playlist. Import one file at a time with `add (POSIX file p)`,
  then find the new track by artist + name + `date added`, and `duplicate` it
  to the playlist. Look the track up before every add, so a retry never adds
  it twice.
- Setting a tag straight after `add` can fail with error -54 while Music is
  still taking the file in; the same write works moments later, so retry it
  every 2 s (2026-12-31 import, 17 files). Set `media kind` to music video on
  an added video.
- Music copies an added file into
  `~/Music/iTunes/iTunes Music/Music/<Artist>/<Album>/`, so the source file is
  free to delete once the import is verified.
- Clean MP3 tags before importing. mutagen merges any ID3v1 tag into the
  ID3v2 frames on load, and some files carry two ID3v1 tags stacked at the
  end, so remove every v1 tag before rewriting v2 and save with
  `v1=0, v2_version=3`. Otherwise stale v1 genre, year and comment values
  come back.

### YouTube Downloading (yt-dlp)
```bash
# Download a video or playlist
yt-dlp "https://www.youtube.com/watch?v=...&list=PL..."
# Config at ~/.config/yt-dlp/config: h264, 1080p, Safari cookies, no metadata/thumbnails
# Downloads to ~/Movies/YouTube Downloads/

# "ydj dl" playlist (the to-get queue): /ydj-dl downloads it with
# --download-archive ~/.config/yt-dlp/ydj-dl-archive.txt, so re-runs skip songs
# already fetched and the playlist never needs emptying (clear it by hand on the
# playlist page if wanted; never delete/recreate it, the ID would change).
# Safari must be signed in as ycdupre@gmail.com.

# Naming: no "/" anywhere in library filenames (cross-platform export); yt-dlp's
# "⧸" stand-in becomes " + ", except inside a library artist's name ("AC⧸DC" ->
# "AC DC"; the artist tag stays "AC/DC"). Mashups: "Artist 1 & Artist 2 - Song A + Song B (...)":
# original artists in song order; performer/remixer credit in parentheses, covers
# and YDJ's own included ("(YDJ Mashup)", "(Pomplamoose ft. KO Mashup Video)");
# no credit -> no "Mashup" word. Official "x"/"vs" collab/remix credits are not
# mashups and stay as released.
# /ydj-dl also appends each download's path, YouTube Music artist and channel to
# ~/.config/yt-dlp/ydj-dl-sources.jsonl; rename_youtube.py uses it to name uploads
# whose title has no artist ("Hey Jude (Remastered 2015)" from a Topic channel).
# For a file whose name gives no type it samples 3 frames: a moving picture gets
# " (Video)"; a still picture (cover over the audio) is listed separately and, on
# --apply, its AAC audio is copied to "Artist - Title.m4a" without re-encoding and
# the .mp4 goes to the Trash (--no-probe skips this). It still mis-parses some
# titles: review the dry-run and fix outliers by hand rather than --apply blindly.

# Rename downloaded files to consistent format (needs the venv: imports pandas)
venv/bin/python3 downloads/rename_youtube.py          # dry-run
venv/bin/python3 downloads/rename_youtube.py --apply  # rename, extract audio
```

### Media Processing (ffmpeg)
ffmpeg is the Apple-silicon Homebrew build, `/opt/homebrew/bin/ffmpeg` (8.1.1 as
of 2026-11-22). The Automator workflows call it by absolute path because
Automator's PATH has no Homebrew; the GUI prepends `/opt/homebrew/bin` to PATH.
The Intel Homebrew in `/usr/local` (ffmpeg 4.3.1, runs under Rosetta) is being
removed, so nothing here may reference `/usr/local`. This build has no
`drawtext`, `subtitles` or `ass` filters (no freetype or libass); nothing in this
repo uses them.

```bash
# Install ffmpeg via Homebrew (if not already installed)
brew install ffmpeg

# A stray non-H.264/AAC file (.mkv, .webm, .opus): one-off ffmpeg recipes in
# downloads/README.md, "A file that isn't H.264/AAC"

# Karaoke video processing — use the karaoke-process batch tool (installed globally)
# Full reference: karaoke-processing/karaoke-process.md
karaoke-process "/path/to/video.mp4"                              # full video, defaults
karaoke-process "/path/to/video.mp4" -lo 24 -hi 80                # custom luminance thresholds
karaoke-process "/path/to/video.mp4" -t 20% -b 20% -l 20% -r 20%  # custom edge masks
karaoke-process "/path/to/video.mp4" -f 90                        # still-frame at 90s (PNG outputs for tuning)
karaoke-process "/path/to/video.mp4" -b 20% -l 20% --corners-only -f 20  # corners-only mask preview
```

**Putting the original audio back on a VirtualDJ video-mix export**: `/vdj-swap`
(`vdj-video/vdj_swap.py`; how it works, its limits and VirtualDJ's recording
settings in `vdj-video/README.md`). The result is always `.mp4` with AAC:
Apple plays an MP3 track inside `.mp4` silent, and Mixed In Key won't open
`.mov`.

### Mixer Usage (Current)
`run-mixer.sh` is the supported entry point — it sources `~/.cargo/env` and the
venv before running, so the Rust engine is importable.
```bash
cd ~/Projects/ydj-music-studio
./run-mixer.sh              # default 5-minute time budget
./run-mixer.sh 2            # 2-minute budget (positional, float minutes)
./run-mixer.sh 0.5 --export # quick run + write the order back to Apple Music
# Reads from the "Mixer input" Apple Music playlist.
# Uses Rust engine (ydj_mixer_engine) if built; Python fallback otherwise.
# --export is opt-in. It creates a NEW playlist "Mixer output <timestamp>";
# it never mutates the input playlist. On partial failure it reports the
# added/failed counts and does not roll back the tracks already added.
```

### Rust Engine Build (after a clone and after every venv rebuild)
Current pins (2026-11-24): pyo3 0.30, rand 0.10, built with rustc 1.100.
Without the build the mixer falls back to the much slower Python loop.
```bash
# Install Rust (one-time)
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
source "$HOME/.cargo/env"
# Build the extension into the venv
cd ~/Projects/ydj-music-studio
source venv/bin/activate
pip install maturin
cd src/ydj_mixer_engine && maturin develop --release
```

## Integrations / Assets

### Apple Music Library
- **Location**: `~/YDJ Library.xml` (manual XML export)
- **Format**: Apple PropertyList (plist) XML
- **Size**: 20,330 tracks total; 8,622 in the DJ library (`MASTER LIST DJ AUDIO` 6,272 + `MASTER LIST DJ VIDEO` 2,350, no overlap). Measured 2026-11-11.
- **Update Frequency**: Manual export as needed

### Genre Taxonomy
- **Location**: `common/genres.json`
- **Source**: Extracted from Apple Music library
- **Count**: 31 compound genres (20+ songs threshold)
- **Format**: Simple JSON array of strings

### Media Files
- **YouTube Downloads**: User's download folder (outside repo)
- **Processed Media**: Moved to `processed/` subfolder after conversion
- **Working Directory**: Downloads happen outside repo; scripts process in-place

### External APIs
- ✅ MusicBrainz: Release dates, genres (integrated in `library-management/sources/musicbrainz.py`, 1 req/sec rate limit)
- Discogs: DJ-focused metadata (future)
- Spotify: Audio features, modern genres (future)
- Last.fm: Genre tags, similar artists (future)

## Slash Commands

Project-local commands (defined in `.claude/commands/`):
- `/fill-missing-genres-years` — End-to-end workflow: research → LLM/web fill → interactive tagging
- `/resolve-inconsistencies` — Detect and resolve year/genre conflicts across track variants (229 groups reported at first detection, 2026-02-14)
- `/ydj-dl` — Download new songs from the "ydj dl" YouTube playlist, then dry-run the rename
- `/vdj-swap` — Put the original audio track back on a VirtualDJ video-mix export, checked, ready to import

Session lifecycle is owned by the installed GTD skills, not by this project:
`gtd-start-session` to open, `gtd-finish-session` to close (it owns TODO
regeneration, commit, push and session-log retention), `gtd-review-project`
for a strategic review. The retired `/rebaseline-project` and
`/update-project-status` commands no longer exist.

## Notes
- Smart playlist "Genre or Year Blank" drives the missing-metadata tagging workflow.
  It does not hold fresh imports, so tag those from an `--input` list (see
  `.claude/commands/fill-missing-genres-years.md`)
- "Ignore year or genre inconsistencies" playlist filters out already-resolved groups
- Year rule: variants (remix, extended, edit, video, live) take the song's original
  release year — MusicBrainz and purchased copies often carry reissue/compilation
  years, so LLM knowledge + web search outvote them. Mashups take the mashup's own
  year (e.g. "Matt One 2026 Mashup" -> 2026). A different-artist edit of a song
  (e.g. a 2022 techno edit of a 1982 track) is better ignored than forced to match.
  The original release year is the song's first appearance, album or single,
  whichever came first (owner, 2026-12-10): "Lucretia My Reflection" is 1987
  (on *Floodland*), not 1988 (the single); "Alexandrie Alexandra" is 1977.
- Interactive scripts (`tag_tracks.py`, `resolve_tagger.py`) put a single-keypress
  prompt (`1` / `2` / `S`) in front of every live AppleScript write, and both
  call `verify_track()` before writing to confirm the database ID still resolves
  to the artist and name shown at the prompt — a mismatch is reported and
  skipped, in `--dry-run` as well. The write itself goes to that database ID and
  re-checks artist and name in the same AppleScript. In `tag_tracks.py` the
  keypress is at `:147`, the identity check at `:172`, and the write at `:186`. `getch()` calls
  `tty.setraw()`, so they need a real TTY: launch `run-tagger.sh` /
  `run-resolver.sh` in a **new Terminal window** via `osascript`, never inline
  in an agent shell. The `osascript` invocations live in the two
  `.claude/commands/` files.
- Duplicate videos: a Purchased copy (sometimes DRM-locked) plus a plain,
  unprotected copy of the same video is kept as a pair on purpose. Only copies
  that are both plain and hold the same content are duplicates. Judge by the
  streams or frames, not the title: labels like "(Lyric Video)" and
  "(Lyrics Video)" sat on identical files, while identical titles sometimes
  hid different videos. Remove the extra in Music.app; when two entries share
  one file, choose Keep File, or the remaining entry loses its video. An
  AppleScript `delete` (only when the owner asks for one) waits on that
  Trash/Keep File dialog and times out (-1712); send it inside `ignoring
  application responses`, then click the button through System Events.
- XML export (`~/YDJ Library.xml`) used for bulk detection; AppleScript used for reads/writes
