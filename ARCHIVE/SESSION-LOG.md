# Session Log (Archive)

Append-only archive of older dated entries from `SESSION-LOG.md`. `gtd-finish-session`
moves entries here once the live log passes its retention floor. This project sets no
`[session_log]` table in `.gtd/config.toml`, so the gtd defaults apply (keep at least
the 5 most recent, plus anything from the last 14 days).

Entries before 2026-09-18 were written while the log lived in
`PROJECT-LOCAL-CONTEXT.md`, and some of them point at a `docs/SESSION-LOG.md`
that no longer exists. Those bodies are preserved verbatim as historical
evidence — every archived entry now lives in this file.

Oldest entries first.

---

### 2026-02-14
- ✅ Built interactive inconsistency resolver (detect → research → fix/ignore per group)
- ✅ Added `add_tracks_to_playlist()` AppleScript capability
- ✅ Created `/resolve-inconsistencies` slash command (229 groups detected in 8,549 DJ tracks)

### 2026-02-15
- ✅ Fixed AppleScript track update reliability with artist+name search fallback
- ✅ Eliminated dependency on fresh XML exports for track updates

### 2026-02-16
- ✅ Added locked fields: consistent metadata preserved, only inconsistent fields resolved
- ✅ Added targeted web search (Source C) for year-only inconsistency groups
- ✅ Resolver displays locked fields with "(locked)" indicator

### 2026-02-17 (morning)
- ✅ Mixer reads from "Mixer input" Apple Music playlist via AppleScript (no hardcoded track list or XML)
- ✅ Added BPM, Comments, Rating fields to `load_playlist_from_app()`
- ✅ Added `load_dj_playlists_from_app()` for candidate library (disabled for now)
- ✅ Time-budgeted optimizer: runs attempts until time limit instead of fixed count
- ✅ Bridge key suggestions for high-cost transitions (shows what keys to look for)
- ✅ 3x penalty for unreachable harmonic transitions
- ✅ SA performance optimization: delta cost (O(1) vs O(n)), integer key IDs, flat cost arrays → 2.8x speedup
- ✅ Created OPTIMIZER-PLAN.md (Python + Rust optimization roadmap)
- ✅ Created DOE-ANNEALING-PARAMS.md (experiment plan for tuning SA parameters)

### 2026-02-17 (evening)
- ✅ DOE for SA annealing parameters completed: 9 variations (init temp 300/500/700 × final temp 0.05/0.1/0.15), 879 total attempts
- ✅ **DOE conclusion**: nominal values (500 → 0.1, 410k iterations) confirmed optimal — no variation statistically better
- ✅ **Key insight**: solution quality is driven by random initial arrangement, not temperature schedule (Pearson r = -0.135)
- ✅ Time budget increased from 3 to 5 minutes (~80 attempts for 17 tracks)
- ✅ DOE results saved to `mixer/doe_temperature_results.csv` (879 rows)
- ✅ `DOE-ANNEALING-PARAMS.md` updated with full findings

### 2026-02-17 (night)
- ✅ **Phase 5: Rust SA engine implemented** (`src/ydj_mixer_engine/`)
- ✅ Rust 1.93.1 + maturin 1.12.2 installed; crate built with PyO3 + rand
- ✅ `optimize_mix()` in Rust: full timed outer loop, delta cost, escape mode, shift optimization
- ✅ Python fallback: `USE_RUST = False` if `ydj_mixer_engine` not importable
- ✅ **Measured speedup: 60x** (Python 0.2 att/s → Rust 12.0 att/s, 17 tracks)
- ✅ Rust finds better solutions (40.5 vs 44.5 best cost in 10s) due to 40x more attempts
- ✅ `.gitignore` updated (Rust `target/`), `requirements.txt` updated (maturin)
- ✅ `OPTIMIZER-PLAN.md` updated with Phase B status and measured results
- **Build command**: `cd src/ydj_mixer_engine && maturin develop --release`

### 2026-02-17 (late night)
- ✅ **Held-Karp exact optimizer implemented** (`src/ydj_mixer_engine/src/held_karp.rs`)
- ✅ DP on bitmask subsets: state (mask, last_track, shift_idx), O(n²·2ⁿ·9)
- ✅ Backtracking without parent table (searches DP table; all costs are exact half-integers)
- ✅ `optimize_mix_exact()` exported via PyO3 in `lib.rs`
- ✅ `mixer.py` dispatch: n ≤ 20 → HK exact; n > 20 → SA; no Rust → Python SA
- ✅ `USE_RUST_EXACT` flag; `HELD_KARP_MAX_TRACKS = 20` constant
- ✅ Verified against brute-force: 20 random tests (n=4–6), all match exactly
- ✅ **Performance: n=17 in 0.43s, n=20 in 4.2s** (global optimum, no time budget needed)
- ✅ **Improved mix output**: bridge hints now appear as `>> ` rows between tracks
  - Both harmonic bridges (h_cost ≥ 5) and tempo bridges (t_cost > 0) shown
  - BPM range = intersection of both neighbors' ±4 BPM windows (correct bridge target)
  - Keys expanded to all ±1 semitone variants (12 keys for 4 effective keys, no spaces around /)
  - Format: `>> [label] - keys: K1/K2(+1)/K3(-1)/... - BPM xxx`
- ✅ `run-mixer.sh`: added `source "$HOME/.cargo/env"` so Rust engine loads correctly
- ✅ `HELD-KARP-PLAN.md` status updated to COMPLETE
- ✅ `OPTIMIZER-PLAN.md` updated with Phase C entry
- **Build command**: `cd src/ydj_mixer_engine && maturin develop --release`

### 2026-02-18
- ✅ **Bridge candidate smart playlists**: 24 key-filter playlists + 24 Candidates playlists created in Apple Music
  - Key-filter naming convention confirmed: `XA or Y(+1) or Z(-1)` where Y/Z are the base keys that reach XA via ±1 semitone shift
  - Example: `6A or 11A(+1) or 1A(-1)` (not `6A(-1)` — the sign indicates the shift applied to the base key)
  - Candidates playlists filter: IN key-filter playlist AND IN "DJ All" AND NOT IN "Mixer input"
  - 22 key-filter playlists created manually; 21 Candidates playlists renamed via AppleScript (`osascript`)
  - `mixer/create_key_playlists.py` written but unused (Apple Music `duplicate` creates regular playlists, not smart ones)
- ✅ **AppleScript rename capability confirmed**: can rename any playlist (smart or regular) via `first playlist whose name is "..."` + `set name`

### 2026-04-28
- ✅ **Karaoke processing breakthrough** — replaced slow `geq` color-swap pipeline with luminance-LUT approach
  - New batch tool: `karaoke-processing/karaoke-process` (bash + ffmpeg), installed at `~/.local/bin/karaoke-process` (on PATH, callable from anywhere)
  - Approach: convert to grayscale (`hue=s=0`), then `lutrgb` maps luminance bands to fixed colors:
    - `val < lo` → black `(0,0,0)`
    - `lo ≤ val < hi` → white `(255,255,255)`
    - `val ≥ hi` → green `(0,200,0)`
  - Defaults: `-lo 40 -hi 80`, edge masks `-t 5% -b 15% -l 15% -r 5%`
  - Edge masking via `drawbox` (full strips by default, or `--corners-only` for just the implied corners)
  - **Still-frame mode** (`-f SECONDS`): emits a masked-only PNG and a fully-processed PNG at that timestamp — used to tune `-lo`/`-hi` thresholds and mask geometry without re-encoding the whole video
  - Output naming encodes parameters: `[outer box-T-B-L-R bwg-LO-HI].mp4` for video, `[frame-N processed-... bwg-LO-HI].png` for stills
  - Full-video mode: re-encodes video (libx264, yuv420p, crf 18), copies audio, strips chapters/data tracks
  - Performance: near realtime on 1080p (vs `geq` at ~0.1x); a 4-minute song now processes in minutes, not 40 min
  - Goal/rationale and channel-specific findings (Musisi/Sing King/Party Tyme starting points, tuning workflow) lifted into `karaoke-process.md`; the old `geq`-based design doc was moved to Trash since the technical pipeline is fully superseded
- ✅ **yt-dlp setup**: Configured `~/.config/yt-dlp/config` for YouTube downloading
  - h264 codec (not AV1 — macOS Quick Look incompatible), 1080p max, Safari cookies for YouTube Premium
  - No metadata embedding, no thumbnails (Apple Music tags set manually)
  - Downloads to `~/Movies/YouTube Downloads/`
- ✅ **YouTube rename script** (`downloads/rename_youtube.py`):
  - Reads artist list **live** from Apple Music via AppleScript (`get_all_artists_from_app()` in `common/apple_music.py`) — no CSV/XML dependency, ~5s for ~3,700 artists
  - Karaoke files use `[Karaoke]` (square brackets); video files use `(Video)` / `(Lyrics Video)` (parens)
  - Aggressive karaoke-noise stripping when filename contains "karaoke" anywhere (handles KaraFun, Zoom Karaoke, fullwidth brackets `【】`, embedded pipes, etc.)
  - Normalizes to `Artist - Title (Video/Karaoke/Lyrics Video).mp4` format
  - Handles: feat. normalization, fullwidth Unicode, @handles, karaoke prefix, noise tags
  - Idempotent (skips already well-formed files), duplicate-safe (adds index suffix)
  - Dry-run by default, `--apply` to rename

_Earlier entries (2026-02-18 and before) archived to `docs/SESSION-LOG.md`._

### 2026-04-29
- ✅ **Karaoke filename support** in `downloads/rename_youtube.py`:
  - Karaoke files now get `[Karaoke]` (square brackets) instead of `(Karaoke)` (parens) — visually distinguishes karaoke from video files
  - `BAD_CHARS_RE` updated to preserve brackets (was stripping them); `OUR_OUTPUT_TAGS` regex now matches any combination of `(Video)`, `(Lyrics Video)`, `[Karaoke]`, and `(N)` index suffixes
  - Aggressive karaoke-noise stripping: 7 patterns + branded channel list (KaraFun, Zoom Karaoke, Sing King, Musisi, Party Tyme) handle fullwidth brackets `【】`, embedded pipes, trailing dash segments, "Karaoke Version from..." suffixes
  - Fullwidth char mappings added: `U+3010` `U+3011` `U+29F8` etc.
  - Tested on 16 newly-downloaded karaoke files — all renamed cleanly
- ✅ **Live Apple Music artist fetch** (replaces stale CSV dependency):
  - New helper `get_all_artists_from_app()` in `common/apple_music.py` — bulk AppleScript property fetch with `---SEP---` separator, ~5s for 3,770 artists
  - `rename_youtube.py` now calls this directly; `import pandas` removed
  - Excludes "Various Artists" entries; canonicalizes case via longest-name preference per normalized key
  - **Why:** user had not exported XML in months — CSV (Feb 13) was 2.5 months stale, missed all newly-added artists
  - Legacy CSVs (`data/cleaned_music_library.csv`, `data/your_music_library.csv`) flagged for deletion (no remaining consumers)
- ✅ **Tagging run on 37 newly-added tracks** via `/fill-missing-genres-years`:
  - Research script (Source A duplicates + Source D MusicBrainz) wrote `/tmp/recommendations.json`
  - Filled Source B (LLM knowledge) + Source C (web search) for all 37 tracks
  - **Genre-mapper gotcha discovered:** `"new wave"` (no hyphen) does NOT match `"New-Wave"` canonical (with hyphen) via substring scoring — for synth-pop/new-wave tracks, use `"synth-pop"` as the source tag instead. Similarly `"dance"` maps to bare `"Dance"` not the compound `"Dance, Disco, R&B, Soul, Funk"`; use `"disco"` instead.
  - Final consensus: **10 high / 24 medium / 3 low** confidence (improved from 6/21/10 after fixing tag choices)
  - Interactive tagger launched in new Terminal window for keypress-based confirmation

### 2026-05-02
- ✅ **`karaoke-process-v2` prototype**: parallel script alongside the original `karaoke-process` (kept untouched). All v1 functionality preserved.
- ✅ **`-splash SECONDS`**: single-pass `concat` filter inside `filter_complex` — splash branch trims `[0:v]` to `[0,N)`, body branch trims `[N,end]` and runs the mask+LUT chain, then both concat. Audio is stream-copied (`-c:a copy -map 0:a:0`) so it's bit-perfect, no AAC frame-boundary issues. Accepts decimals. Verified on ROSÉ & Bruno Mars - APT (5s splash → splash-5; also tested at 4.5s).
- ✅ **`-z PERCENT`**: `scale=iw*z:ih*z, crop=W:H` after the mask, before the grayscale+LUT. Output dims unchanged. Verified that filter ordering matters — running the LUT *after* the scale keeps the output deterministic (3 colors), running it before would produce gray/dark-green pixels at scaled text edges.
- ✅ **`--invert-bands`**: swaps mid/high outputs in the LUT — `< lo → black`, `lo ≤ val < hi → green`, `≥ hi → white`. Rescues Party Tyme-style channels. Filename token changes from `bwg-LO-HI` to `bgw-LO-HI`. Validated on APT (`-lo 40 -hi 200 --invert-bands`): orange sung renders green, white unsung renders white.
- ✅ **`-splash` × `-f` interaction**: in still-frame mode, `-splash` is ignored with a notice (still-frame is for tuning, not segment-aware).
- ✅ **`--outline N` integrated** (default 2; 0 disables): stacked-offset gray copies for a neon-style two-ring halo. Inner stamps at ±N (gray 80), outer stamps at ±2N (gray 220), 8 compass directions, alpha-composited so the colored text core is preserved. Filter-chain slot: after LUT, before encode. Splash branch stays unaltered (outline lives only in body branch). When N=0, outline chain is skipped and the script falls back to the simpler `-vf` path. End-to-end validated on APT (full re-encode with `--outline 2 -splash 4.5 -z 10 --invert-bands --corners-only -t 0% -r 0% -b 30% -l 15%`): duration matches original, audio bit-perfect, splash untouched, body has visible 4px halo. Performance: ~3-4x slower than no-outline due to 16 overlay stamps per frame.
- ✅ **APT (Party Tyme) added as channel reference** in `karaoke-process.md`. Old "do not run" guidance for Party Tyme replaced with `--invert-bands` recipe.
- ✅ **Working folder relocated**: ~2GB karaoke-production assets moved into `docs/karaoke-production/`. `*.mp4` was already gitignored, so videos won't sync.
- 📌 **Test artifacts**: outline experiment PNGs and APT v2 test outputs live directly under `docs/` (per project convention "save test images/videos under docs, not /tmp").

### 2026-05-03
- ✅ **SwiftUI app `karaoke-process-gui`**: macOS app wrapping `karaoke-process-v2` with three image panels (AVPlayer-based player, mask+zoom preview, LUT+outline preview), each with white aspect-ratio borders that trace the actual video edges (not panel chrome). Two-column parameter sidebar — Margins+Zoom on the left, Thresholds+Outline+Splash+Preset on the right — plus a wide bottom Refresh Previews bar with playhead-time readout. SPM executable target → `KaraokeProcessGUI.app` via `build.sh` (ad-hoc codesigned). Uses `NSViewRepresentable` around `AVPlayerView` (NOT SwiftUI's `VideoPlayer`, which crashed at startup on macOS 26 with `getSuperclassMetadata` in `_AVKit_SwiftUI`).
- ✅ **Foreground progress bar**: `ProcessService` runs ffmpeg as a foreground child with stderr streaming. Parses `time=HH:MM:SS.ss` lines vs. asset duration loaded from `AVURLAsset.load(.duration)`. ETA computed from elapsed wall time and progress fraction. Cancel button kills the child cleanly; closing the window also cancels. Result is a proper "Done — Reveal in Finder" / "Failed — last 1.2KB of stderr" terminal state.
- ✅ **Persisted presets**: `PresetStore` writes JSON to `~/Library/Application Support/KaraokeProcessGUI/presets.json` (pretty-printed, sorted-keys for diff-friendliness). Seeded with `Sing King` and `Musisi` on first launch. Backward-compatible decoder (`decodeIfPresent ?? default` per field) so future schema additions don't lose existing user presets. **Splash params are intentionally NOT included in saved presets** — splash is per-file, captured from playhead. "Save current as preset…" runs an `NSAlert` with text input; if the name exists, a second `NSAlert` confirms overwrite. Menu (not Picker) for the dropdown so the save action lives alongside preset names.
- ✅ **Color picker for sung text**: SwiftUI `ColorPicker` (under the hood: `NSColorPanel`) with the small swatch sitting next to the Invert bands toggle to save vertical space. App sets the shared color panel's mode to `.crayon` at launch (user can switch via the panel toolbar; macOS remembers afterward). Saved as 6-digit hex in `ProcessingParameters.sungColor`.
- ✅ **Splash auto-capture**: toggling "Preserve intro splash" ON snaps the duration field to the current video playhead time; user can edit the seconds field afterward. Old "Set splash to playhead" button removed. Splash duration is a `TextField` (no slider) — accepts decimals, comma → dot.
- ✅ **`karaoke-process-v2` flag additions**:
  - `-o OUTPUT_DIR` — redirects output PNGs/MP4 to specified dir (created if needed). Used by the GUI for per-launch tmpdir at `$TMPDIR/KaraokeProcessGUI-<pid>/`.
  - `--sung-color HEX` — customize sung-text color (the band currently rendered as green). Default `00C800` (preserves legacy filename format). Hex normalization: strip leading `#`, uppercase, validate `^[0-9A-F]{6}$`. Filename gains `-sungXXXXXX` token only when non-default; default green is filename-stable for backward compat with existing workflows.
- ✅ **v2 splash SAR fix**: explicit `setsar=1` on both concat branches in splash mode. Surfaced when running v2 from the GUI on the user's Music/Karaoke copy of APT (SAR `19520:19521`) with zoom enabled — zoom's `crop` filter normalized body SAR to 1:1, splash branch kept original SAR, concat refused. Fix is backward-compatible (already-1:1 sources are unchanged).
- ✅ **Quick Action wrapper**: `karaoke-processing/Karaoke Process v2.workflow/` — single Run-Shell-Script action `for f in "$@"; do open -a /Applications/KaraokeProcessGUI.app "$f"; done`. Restricted to movie file types (`com.apple.Automator.fileSystemObject.movie`). Drop into `~/Library/Services/`, then right-click any video → Quick Actions → "Karaoke Process v2".
- 📌 **Crash report access**: user granted read access to `~/Library/Logs/DiagnosticReports/` in `~/.claude/settings.json`. Project also has `crash-reports/` (gitignored) for preserved copies.
- 📌 **gitignore additions**: `.build/`, `*.app/`, `DerivedData/` (Swift toolchain artifacts), `crash-reports/`, `*.ips`.

### 2026-05-07 (evening)
- ✅ **Background darken feature for `karaoke-process-v2` + GUI**: Optional pre-LUT pass that pushes pixels matching a target color toward black so the LUT can quantize colored Karafun backgrounds (deep blue, olive, orange) into the low-luminance bucket. **Script:** 4 new flags — `--bg-color HEX` (activator), `--bg-strength N` (DS, 0-100, default 85), `--bg-range N` (CR, 0-100, default 35), `--bg-blend N` (default 10). Pipeline insertion: `mask → bg-darken → zoom → grayscale → LUT → outline`; splash branch unaffected. When bg-darken is active, the script always uses `filter_complex` (split/overlay needs labeled pads); when off, the existing `-vf` simple-chain path is preserved. Filename token: ` bg-RRGGBB-DSnn-CRnn-BLnn`. **GUI:** new "Background darken" section in `ParametersPanel` left column (between Margins and Zoom — matches pipeline order) with checkbox + SwiftUI `ColorPicker` (uses standard macOS color panel with built-in eyedropper for sampling video pixels) + 3 sliders. Default bg color `0040C0` (representative blue) used on first activation; subsequently it remembers last pick. Models gained 5 new fields (`bgDarkenEnabled`, `bgColor`, `bgStrength`, `bgRange`, `bgBlend`), all decoded with `decodeIfPresent ?? default` so existing presets keep working and new presets persist all 5 fields.
- 📌 **Filter design pivot mid-implementation**: Originally wired up with `hsvkey` (matches our `docs/bg-removal-tests/` validation scripts), but discovered during CLI integration testing that `hsvkey` is broken in ffmpeg 8.1 — even when the input pixel exactly matched the target hue/sat/val, the alpha output stayed at 255. Confirmed by direct testing on a pure-blue PNG: `hsvkey hue=242 sat=0.64 val=0.72 similarity=0.10` produced mean alpha 255 (no keying); `colorkey color=0x4742B8 similarity=0.10` produced mean alpha 0 (full key). Switched to `colorkey` (RGB-distance based). Re-validated bg-darken end-to-end on Depeche Mode video at frame 120s with `--bg-color 4742B8 --bg-strength 95 --bg-range 35` — bg goes pure black, lyrics render cleanly through the LUT. **CR slider mapping:** `colorkey`'s useful similarity range on Karafun frames is 0.05-0.20 (text edges start eating around 0.20). Mapped CR (0-100%) → similarity (0.01-0.30) linearly so the user's earlier intuition ("35% works") still gives a sensible result (~0.11) and the full slider range stays meaningful.
- 📌 **Backstory — earlier "successful" hsvkey tests were a mirage**: Across a long sequence of `docs/bg-removal-tests/` sweeps we'd locked in DM=CR35/DS95, C=CR45/DS95 etc. with hsvkey and saw what looked like darkening in the inline previews. Post-mortem: hsvkey at sim≈0.35 keys ~3% of pixels (alpha mean ~252 of 255) on a pure-blue input, so the dim layer barely showed through. The visual difference between settings was real but tiny; we ascribed more to it than was there. The colorkey switch revealed the actual full-strength behavior. Validation images confirming the new chain are in `docs/v2-cli-tests/`.
- ✅ **Documentation updates**: `karaoke-process.md` gained a `--bg-color` section under the v2 prototype docs; "Output Naming" section updated with a bg-darken filename example.
- 📌 **Test artifact location**: bg-darken FFmpeg validation lives in `docs/bg-removal-tests/` (12 final PNGs from `run_ds_sweep.sh` plus 6 `DS95_CR{35,45}` follow-ups, all gitignored — local working set only). Script-level CLI tests in `docs/v2-cli-tests/` (still-frame and splash-mode encodes for DM/C). Both folders untracked; nothing committed in `docs/`.
- 📌 **GUI binary location**: `/Applications/KaraokeProcessGUI.app` updated to the bg-darken build. Old app moved to `~/.Trash/KaraokeProcessGUI-pre-bgdarken-<timestamp>.app` (per global "never `rm`" preference).

### 2026-05-07
- ✅ **GUI splash auto-capture bug fix**: When user toggled "Preserve intro splash" with the playhead at e.g. 5 s, the captured splash duration was a stale fraction (e.g. 0.5 s) instead of 5.00 s. Root cause: `ContentView` held `AVPlayerWrapper` as plain `@State`, so updates to `@Published var currentSeconds` did NOT trigger `ContentView` re-renders; the snapshot `currentPlayheadSeconds: player.currentSeconds` passed into `ParametersPanel` was therefore captured at some earlier render and never refreshed. The Refresh-Previews button was unaffected because its action reads `player.currentSeconds` directly inside the closure. **Fix:** `ParametersPanel` now takes `player: AVPlayerWrapper` as `@ObservedObject` (replacing the two `Double` snapshot params), and reads `player.currentSeconds` / `player.durationSeconds` live in the splash-toggle `onChange` and the bottom `t = ...` readout. The bottom readout had the same staleness issue and is now also live.
- ✅ **Delete preset**: New destructive item in the Preset dropdown menu — `Delete preset "{name}"…` — appears only when `currentPreset == .named(name)`. Since any parameter edit flips `currentPreset` back to `.custom` (via `userTouchedParameters`), this condition is equivalent to "a preset is currently selected and unmodified", which is what the user requested. Implementation: `PresetStore.delete(name:)` removes from the in-memory dict + persists; `PresetDeleteDialog.runConfirmation(name:)` is an `NSAlert` with Delete/Cancel buttons (warning style). On confirm, preset is deleted, `currentPreset` flips to `.custom`, and current parameters stay put. Built-in presets (Sing King, Musisi) ARE deletable — they only seed on first launch (when `presets.json` is absent), so deleting them is permanent unless the user removes the JSON file. User accepted this tradeoff implicitly by not flagging built-ins as protected.
- 📌 **Verified**: rebuilt via `./build.sh`, sent old `/Applications/KaraokeProcessGUI.app` to Trash (`KaraokeProcessGUI-pre-deletefix-*.app`), installed new build. User confirmed both fixes working end-to-end.

### 2026-05-08
- ✅ **Mask-margin-zero bug fix in `karaoke-process-v2`**: Setting any margin to 0% (via CLI or GUI slider) produced an entirely black "masked" preview/output. Root cause: ffmpeg's `drawbox` documents that `w=0` or `h=0` is interpreted as the full input dimension, so a strip with a zero side painted the whole frame black. The script previously emitted four `drawbox` calls unconditionally (top/bottom/left/right strips, or four corners with `--corners-only`); when a side was 0, the corresponding strip's width or height was 0 → full-frame fill. Fix: build `mask_filter` from non-empty strips only; if all four margins are 0, fall back to a passthrough `null` filter. Same logic applied to the `--corners-only` path. Verified with synthetic input (red 320x240): all-zero margins pass through; mixed zero/non-zero margins mask only the requested sides; defaults (5/15/15/5) unchanged.
- ✅ **CLI rename + outro support**: dropped `-splash` (v2 was still in validation, GUI is the only consumer). Added four flags: `--intro-preserve N`, `--intro-blackout N`, `--outro-preserve N`, `--outro-blackout N`. Each `*-preserve`/`*-blackout` pair errors out if both are passed (instead of silent precedence); `intro_secs + outro_secs < duration` enforced. Filter chain refactored into a generalized concat builder: each side may produce an `[intro]` or `[outro]` branch (preserve = trim only; blackout = trim + `drawbox=...:fill` covering the full frame); the body branch trim becomes `start=intro_secs:end=duration−outro_secs` with the relevant fields omitted when one side is off. Audio is still mapped from `0:a:0` and stream-copied — the rebuilt video timeline matches the original audio. Filename tokens: ` intro-keep-N` / ` intro-bo-N` / ` outro-keep-N` / ` outro-bo-N`. Validated with the matrix: preserve+preserve, blackout+blackout, mixed, intro-only, outro-only, no-flags, both error paths, duration overflow, still-frame ignore note, and the bg-darken+outline+intro+outro stack. Mask-zero fix and intro/outro feature shipped in the same commit.
- ✅ **GUI Intro/Outro UI**: replaced the single "Splash" section with parallel **Intro** and **Outro** sections in the right column. Each: enable toggle (autocaptures from playhead — Intro = `currentSeconds`, Outro = `duration − currentSeconds`), duration text field, horizontal **Preserve | Blackout** radio group. New `IntroOutroMode` enum (preserve/blackout). `cliArgs(includeIntroOutro:)` (renamed from `includeSplash:`) emits the right flag based on mode. Old `splashEnabled` / `splashSeconds` / `introBlackoutEnabled` fields removed from `ProcessingParameters`; presets always saved those defaulted to false/5/false, so old preset files decode cleanly to new defaults via `decodeIfPresent`. Preset semantics unchanged: intro/outro params are carried over (not overwritten) when applying a preset, and reset to defaults before saving.
- 📌 **GUI binary location**: `/Applications/KaraokeProcessGUI.app` updated to the intro/outro build. Old app moved to `~/.Trash/KaraokeProcessGUI.app.<timestamp>` (per global "never `rm`" preference).

### 2026-05-09
- ✅ **`--no-lut` mode**: Skips the grayscale + 3-band LUT step so multi-color text (per-singer colors in Party Tyme duets, background vocals) is preserved on a black background instead of being collapsed to a single sung color. Mask, `--bg-color`, `-z`, `--outline`, intro/outro all still apply. `-hi`, `--invert-bands`, `--sung-color` are silently ignored. New "Apply LUT" toggle in the GUI inline with the threshold-section header — when off, only the Low slider stays visible (relabeled "Black floor"); High, Invert bands, Sung-color picker hide.
- ✅ **Floor-to-black step in `--no-lut` mode**: Replaces the LUT's low-band quantization. `split → hue=s=0,lutrgb=if(lt(val,lo),0,255) → blend=multiply` — pixels below `-lo` go pure (0,0,0); pixels above keep their original color. Same `-lo` parameter as the LUT mode (no new flag). Without this, anti-aliased edges and bg-darken residue confused the outline chain's `gt(val,1)` text detector. **Side fix**: bg-darken's `lutyuv` step also pulls chroma toward neutral 128 by the same K factor — at DS=100 matched pixels become true black on their own. In LUT mode this chroma move is a no-op since the downstream `hue=s=0,lutrgb` overwrites chroma anyway. Filename token: `nolut` → `nolut-LO` (e.g. `nolut-40`).
- ✅ **Negative zoom**: `-z PERCENT` validation widened to `[-100, 100]` (was `> 0 and ≤ 100`). Negative branch uses `scale=iw*F:ih*F,pad=W:H:(W-iw)/2:(H-ih)/2:color=black` — text shrinks toward center, surrounded by pure black. Useful for Party Tyme channels where lyrics sit too close to frame edges. Filename token: `zoom-N` (positive, unchanged) or `zoomout-N` (negative). GUI slider range: `1...100` → `-20...20`.
- ✅ **v1 → consolidated rename (2026-05-09)**: `karaoke-processing/karaoke-process-v2` is now the single canonical script `karaoke-processing/karaoke-process`. The original v1 script (the basic mask + LUT pipeline) has been retired — feature parity reached and exceeded. Touched: 2 path strings in `App.swift`, 1 user-facing error message in `ContentView.swift`, the script's internal usage/help/example lines, the `karaoke-process.md` doc (drop "v2 Prototype" framing, replace with "Advanced Options"), `PROJECT-LOCAL-CONTEXT.md`, `README.md`, `PLANNING.md` (active prose only — historical Decision blocks left intact as record). Quick Action workflow renamed `Karaoke Process v2.workflow` → `Karaoke Process.workflow` (Info.plist NSMenuItem default updated; reinstalled in `~/Library/Services/`). Old v1 script + old workflow files moved to Trash per global "never `rm`" preference. App rebuilt and installed; smoke-tested via PATH binary.
- ✅ **Validation on Britney Spears - Criminal (Party Tyme channel)**: end-to-end matrix with `--no-lut --outline 2 -lo 50` (visible halo around multi-color text on pure-black bg), `--no-lut --bg-color 130FE6 --bg-strength 95 --outline 2` (default lo=40 sufficient — bg-darken pushes luma well below 40), `--no-lut -lo 50 -z -10 --outline 2` (text shrunk into black padding, halo+floor intact), and LUT-on regression (`-lo 40 -hi 200 --invert-bands` unchanged). One discovered constraint: Party Tyme's blue background has luma ~41 after `hue=s=0`, just barely above default `lo=40`. So default `lo` doesn't push bare blue to black on its own — same dynamic as default LUT (which mapped the same blue to white, not black). Recommend `lo ≥ 50` or enable bg-darken. Documented in karaoke-process.md.
- ✅ **GUI Refresh Previews pipe-deadlock fix**: `PreviewService.ShellRunner.run` blocked forever on stderr-heavy source files. Mechanism: macOS `Pipe()` buffers hold ~64 KB; the old code only read them inside `terminationHandler`. ffmpeg dumps full input-file metadata to stderr on every invocation; the script runs ffmpeg twice for previews (mask PNG + processed PNG). Files with embedded Serato/MixedInKey markers (Dire Straits - Money For Nothing karaoke source) emitted ~38 KB stderr per call → ~76 KB total → buffer fills → ffmpeg blocks on write → terminationHandler never fires → GUI spins. Reproduced with a standalone Swift program using the old pattern (timed out past 30 s); confirmed fix reaches 0.322 s with both PNGs produced. **Fix:** drain both pipes incrementally via `readabilityHandler` accumulating into a small `PipeBuffers` reference-typed helper (kept the buffers off captured local vars so Swift 6 sendable-capture rules don't fire warnings; chose a class over `actor` to keep the call sites synchronous and minimize churn). Same approach `ProcessService` already used for the full encode path. Aspect ratio (4:3 vs the user's usual 16:9 sources) is a coincidence — the real trigger was metadata volume; this video happened to be 4:3 *and* metadata-heavy. **GUI binary**: `/Applications/KaraokeProcessGUI.app` updated to the fix; old app moved to `~/.Trash/KaraokeProcessGUI.app.<timestamp>` per global "never `rm`" rule.
- 📌 **Test asset**: `docs/Dire Straits - Money For Nothing [Karaoke].mp4` is the canonical reproducer for stderr-heavy karaoke sources. Stays in `docs/` (gitignored via `*.mp4`).

### 2026-05-10
- ❌ **Party Tyme YouTube playlist automation (abandoned)**: Attempted to automate discovery of Party Tyme karaoke videos on YouTube using YouTube Data API v3. Built `youtube_party_tyme_playlist.py` to read top-rated videos from Apple Music, search the Party Tyme channel, and optionally create a YouTube playlist of matches. Match quality was too poor to be useful (4/20 correct songs in testing). The Party Tyme channel (@partytymekaraokechannel6967) publishes both audio-only tracks AND full lyric videos — the search just couldn't reliably surface the lyric videos over the audio ones. The channel remains a valid manual source for karaoke videos; it's the automated search workflow that isn't worth the effort. Script removed. **Side benefit kept**: added `load_playlist_from_music_app()` + batched helpers to `common/load_from_music_app.py` — reads any named Apple Music playlist (including smart playlists) efficiently in 100-track batches rather than a single slow AppleScript loop. **GCP asset kept**: YouTube Data API v3 key in `~/.shared-scripts/.env` under GCP project "YDJ Music Studio"; may be useful for other YouTube automation.

### 2026-05-12
- ✅ **Mixer ascending-BPM presentation**: After Held-Karp/SA produces `global_overall_best_order`, `mixer/mixer.py` now computes mean BPM of the first half (`order[:n//2]`) vs second half (`order[n//2:]`) and reverses the order when the last half is lower. Justification: edge cost is symmetric (`harmonic_cost_from_keys` uses absolute Camelot distance; tempo cost uses `abs(bpm1 - bpm2)`), and shifts are stored per track-index (not per position), so reversal preserves the exact cost. Reversal logged to stdout when it happens. Skipped for `n < 2`.
- ✅ **Mixer per-run timestamped text export**: `mixer/mix_YYYY-MM-DD_HH-MM-SS.txt` written after the existing console output. Header lines (lines starting with `#`) include generation timestamp and cost breakdown; data rows have `Pos  BPM  Shift  OrigKey  EffKey  Artist - Title`. Path is resolved via `os.path.dirname(os.path.abspath(__file__))` so it always lands next to the script regardless of CWD. `.gitignore` gains `mixer/mix_*.txt` so per-run outputs don't clutter `git status`.

### 2026-05-16
- 📌 **Karaoke folder read access**: Added `Read(//Users/fydupre/Music/Karaoke/**)` to project `.claude/settings.local.json` so Claude can read karaoke source files from `~/Music/Karaoke/` without per-prompt approval. Folder stays at its native location (not moved under the project).


### 2026-05-18
- ✅ **Doctrine conformance pass** via `/conform-project`:
  - Flipped stub read order in `AGENTS.md` / `CLAUDE.md` / `GEMINI.md` to the canonical sequence (GLOBAL-CONTEXT → PROJECT-LOCAL-CONTEXT → PLANNING).
  - `PLANNING.md` Project Metadata block: removed the `**Status:** In Progress` line (deprecated 2026-05-18 — status lives only in the `## Status` checkboxes); unchecked the `Planning` checkbox so only `In Progress` is checked.
  - `PLANNING.md` Out of Scope: removed stale item "Direct Apple Music library write operations (deferred to Phase 4 for safety)" — Phase 4 shipped year + genre writes and they're in production.
  - PLC: added missing `## Current Priority / Next Actions` section, drafted from the open Phase 2/3 items in PLANNING (BPM/key audit, BPM tagging, mixer export-back, candidate-library re-enable).
  - PLC: added Phase 5 (Rust engine) to the Completed Phases list.
  - PLC: archived 7 older session entries (2026-02-14 through 2026-02-17 late-night) to new `docs/SESSION-LOG.md` per the 5-most-recent-OR-3-months retention rule. PLC keeps the 12 entries from 2026-02-18 onward (plus today).
- 📌 **Deferred (Tier 3, manual)**: `PLANNING.md` Project Metadata is still missing `Last Renamed:` (project was renamed DJ Music Library Manager → YDJ Music Studio) and carries a non-canonical `**GitHub:**` field that doctrinally belongs in PLC's External References.
- 📌 **Still drift-prone**: PLC's session log uses `## Recent Session (YYYY-MM-DD)` as separate top-level headings rather than the canonical single `## Recent Sessions` with `### YYYY-MM-DD` subentries. Left as-is for now — loose-match acceptable, restructuring would be churn.



### 2026-05-23
- ✅ **Doctrine conformance pass** via `/conform-project` (run 1 — created `conform-log.md`):
  - PLC structure tree: corrected stale paths `common/metadata_utils.py` → `common/load_from_music_app.py`, `library-management/rename_files.py` → `rename_music_file.py`, and the snake_case naming example.
  - PLC: corrected stale slash-command reference `/update-project-todos` → `/update-project-status`.
  - `PLANNING.md`: collapsed 10 granular dated karaoke implementation paragraphs into 2 milestone bullets (dual-rolling-log anti-pattern; detail lives in this log).
  - Archived the out-of-window `2026-02-18` session entry to `docs/SESSION-LOG.md` (retention rule).
  - Removed the empty `data/` directory (only an empty gitignored `data/exports/`) to Trash; trimmed its references from the PLC and README structure trees.
- ✅ **`PLANNING.md` Project Metadata**: set `Last Renamed: 2026-02-13`, and added `Todoist Project ID`/`Todoist Project Name` (see Todoist link below).
- ✅ **Genre/year tagging** via `/fill-missing-genres-years`: filled 5 tracks (Etienne Daho 1998, Janie 2020, Zaoui 2023, Brigitte 2015 → French; Yazoo "Don't Go" 1982 → New-Wave/Synth-Pop). "Genre or Year Blank" playlist now empty.
- ✅ **Todoist linked** via `/update-project-status`: created + linked a dedicated "YDJ Music Studio" Todoist project (ID `6ghVHmCJ3F5RJHhq`).
- ✅ **Created `TODO.md`** (first backlog file) with five inline area tags (`[mixer]` `[library]` `[downloads]` `[karaoke]` `[infra]`), triaged interactively. `## Now` empty; Next = library audit + mixer export-back; Later = BPM + Camelot-key tagging.
- ✅ **Dropped phase numbering** (design change): PLANNING `Strategy and Phases` → `Strategy and Breakdown` by the 5 areas; de-phased Success Criteria; stripped `(Phase C)`/`(Phase 5)` from decision headings; PLC `Completed Phases` → `Status by Area`; README `Development Status` → area bullets. Incidental phase mentions inside decision/risk bodies kept as historical record.
- ✅ **Restructured this log** to canonical `## Recent Sessions` + `### YYYY-MM-DD` subentries (resolves the `/update-project-status` freshness-scan misfire).
- No TODO.md `## Done` items to drain (TODO.md created empty this session).



### 2026-06-14
- ✅ **Doctrine conformance pass** via `/conform-project` (run 2) — 3 findings, all fixed:
  - PLC §2.6 — collapsed the Current Priority empty-state to the canonical minimal form `*(none — mirrors TODO.md ## Now)*` (was verbose with area-tag legend + backlog-location hint; drift-prone per doctrine).
  - PLC §2.9.5 — qualified `sources/musicbrainz.py` → `library-management/sources/musicbrainz.py` in External APIs (consistency with the Key Files entry).
  - TODO.md line 12 — auto-fixed `non-ascii:em-dash` on the metadata-quality audit item: `—` → ` - `.
- ✅ **Added Doctrine Compliance stamp** at EOF of PROJECT-LOCAL-CONTEXT.md (`v2.1`, `2026-06-14`) per DOCTRINE.md §8.1.
- ✅ **conform-log.md** — appended run 2 entry; bumped frontmatter to `last_conformed: 2026-06-14`, `conform_runs: 2`.
- 📌 **Improvements landed since run 1** (informational, not findings this pass): Project Metadata's `Last Renamed` populated, Todoist Project ID/Name present, and the Recent Sessions log already restructured to canonical `## Recent Sessions` + `### YYYY-MM-DD` (resolved a "still drift-prone" item from run 1).
- No TODO.md `## Done` items to drain (no completions this session).



### 2026-06-27 — Session close

<!-- gtd-session: 238bfc81-c404-491a-bbd1-6f766ecc299e -->

**Outcomes:**
- Implemented mixer export-back to Apple Music (mixer/mixer.py --export); verified live end-to-end with order preserved.
- Reworked the per-run mix report into Markdown (mixer/mixes/mix_*.md), persisting per-track key shifts and bridge/insertion recommendations.
- Fixed literal backslash-u escape sequences in PROJECT-LOCAL-CONTEXT.md that blocked the gtd session-close transaction.

**Decisions:**
- Export is opt-in via --export, not automatic, to respect the project's safety-first stance on live-library mutation.
- Exported playlists use a timestamped name to avoid duplicate-append and to match the mix-file scheme.
- One always-written Markdown artifact per run (not a separate companion doc); the .txt report format is retired.
- Generated mixes live in a dedicated gitignored mixer/mixes/ folder.

**Completed tasks:**
- [mixer] Export the optimized order back to Apple Music as a new playlist

**Unresolved:**
- Underlying gtd-system bug: session-close regex replacement chokes on literal backslash-u text in retained Recent Sessions entries; to be fixed in the gtd tool separately.
- mixer/CLAUDE.md still lists export-back under Future Development - fold into next /rebaseline-project.
- Cosmetic: Shift column renders +0 for unshifted tracks (consistent with console; leave or blank-out later).
- Two test playlists remain in Apple Music for the user to delete at leisure.

**Possible next-session objectives:**
- [library] Audit metadata quality - surface tracks missing BPM or key data (recommended)
- [infra] Apple Music backup/restore workflow before bulk library writes

### 2026-07-18 — Session close

<!-- gtd-session: f8ed7c0f-48a0-41eb-86ef-ca9ab2b6e0ff -->

**Outcomes:**
- Normalized Recent Sessions oldest-to-newest and archived entries beyond the configured retention limits.

### 2026-09-18 — Session close

<!-- gtd-session: 3a7fbaf7-354f-45ba-ba13-e38e5499a152 -->

**Outcomes:**
- Separated session history from operating context: `gtd session migrate-history` moved the 5 Recent Sessions entries out of PROJECT-LOCAL-CONTEXT.md into a new SESSION-LOG.md (latest entry) and ARCHIVE/SESSION-LOG.md (the other 4, joining the 19 already there). All 24 original entries verified byte-identical by per-entry digest; none lost, none duplicated.
- Repointed startup routing: AGENTS.md now sends agents to `gtd session context` for current state plus the latest session entry, keeps the explicit PROJECT-LOCAL-CONTEXT.md reference, and states that no history lives there.
- Corrected stale references across PLC, PLANNING, README, TODO and mixer/CLAUDE.md: the retired `/rebaseline-project` and `/update-project-status` commands, the removed Current Priority mirror, a structure tree listing a nonexistent GEMINI.md plus two never-written TBD modules, and a `docs/SESSION-LOG.md` pointer in the archive preamble.
- Corrected consequential claims against the code rather than the prose: mixer export-back is shipped (opt-in `--export`, mixer/mixer.py:1008), the documented mixer command was replaced with the real `run-mixer.sh` entry point and its time-budget argument, and the tagger's keypress guard was traced to library-management/tag_tracks.py:151 sitting immediately before the live AppleScript write.
- Bounded two overstated claims to their evidence: the 60x mixer speedup is one 2026-02-17 benchmark on a 17-track playlist, not a general guarantee; `--export` reports partial-failure counts and does not roll back tracks already added.
- Reconciled project Claude auto-memory: the Party Tyme chromakey memory said a `--bg-chromakey` flag still had to be built when `--no-lut` + `--bg-color` already shipped, and the preset-storage memory still named the removed `splashEnabled`/`splashSeconds` fields instead of the current intro/outro fields.

**Decisions:**
- Session history is owned by SESSION-LOG.md and ARCHIVE/SESSION-LOG.md; PROJECT-LOCAL-CONTEXT.md holds only current operating knowledge. Agents read `gtd session context` rather than scrolling a log.
- Stale-but-historical text inside archived session entries is preserved verbatim, including a now-broken `docs/SESSION-LOG.md` pointer. The archive's own preamble carries the correction instead, so preservation and accurate navigation do not compete.
- Superseded guidance in PLANNING Notes is marked superseded with its date rather than deleted, so the reason the constraint once existed stays legible.
- Phase-era wording inside Key Decisions and Risks bodies stays untouched, continuing the 2026-05-23 decision to keep those as historical record.

**Unresolved:**
- Standing Condition (Mixer) is only partially met: `--export` and exact n<=20 ship, but the input playlist name is still the literal "Mixer input" at mixer/mixer.py:221. Recorded in PLANNING and carried by a new [mixer] task rather than left implied.
- Standing Condition (Infra) 'backup/restore documented and tested' was unmet with no task carrying it — it had only ever appeared as a possible next-session objective on 2026-06-27. Now carried by a new [infra] task.
- mixer/CLAUDE.md 'Phase 3 priorities' item 4 (visual flow chart of transitions) is unbuilt and has no task. Left as a local wish-list item, deliberately not promoted to a portfolio task.
- PLANNING Inflow still records 'observed cadence: not derivable from this repository'. No ingestion log exists yet, so the quarterly figure remains a stated expectation rather than a measurement.
- Doctrine Compliance stamp added to PLC on 2026-06-14 is no longer present in the file; not restored, since conform-log.md is the surviving record and the conform workflow itself is retired.

**Possible next-session objectives:**
- [infra] Document and test the Apple Music backup/restore workflow - it gates the remaining bulk-write work (recommended)
- [library] Audit metadata quality - surface tracks missing BPM or key data

### 2026-09-19 — Session close

<!-- gtd-session: 3f7819c9-aa35-4d79-b351-a825bf4cebb3 -->

**Outcomes:**
- Ran a strategic review: validator clean, program kind re-tested against its guardrail, five areas assessed.
- Confirmed the program claim holds - the inflow (new music needing categorization) is external, genuine, and correctly excludes re-tagging as the program's own work.
- Found the inflow record is a proxy rather than a measurement: 'Last inflow: 2026-06-27' is the last commit date, so P-PLAN-009 is armed against repo activity instead of arrivals and will fire in June 2027 for the wrong reason.
- Established the measurement is already available: common/apple_music.py:207 reads 'date added of aTrack' and line 501 parses it, so a read-only pass yields a real arrival histogram without any new ingestion log.
- Found both Later tasks blocked on a capability that does not exist: BPM and Comments are read (apple_music.py:213,219) but no write path exists anywhere - every writer sets year and genre only (tag_tracks.py:49,53).
- Corrected five PLANNING sections against the code and the program kind: Objective (three domains -> five areas, karaoke named), Scope (stale XML/read-only entries, release language), Standing Conditions (which are live vs settled, Library unmeasured), Risks (phase framing, Risk 3 resolved, MusicBrainz moved out of Future), Open Questions (#2 closed, #3 sharpened to the write gap).
- Noted ~/YDJ Library.xml is absent while library-management/cleanup.py:145 still depends on it through apple_music.py:8.

**Decisions:**
- Still a program. The inflow is external and continues regardless of repo activity; three months of exclusively GTD-plumbing commits reflect dormant work, not a dead inflow.
- The dormancy horizon stays at 12 months until the cadence measurement replaces it, rather than being adjusted on a guess.
- Downloads and Karaoke Standing Conditions are marked satisfied-and-stable rather than deleted, so it stays visible which conditions are live work and which record a bar already cleared.
- Blocking dependencies are expressed in the two Later task titles, since the task schema has no dependency field.

**Unresolved:**
- Observed cadence and last inflow remain a stated expectation until the [infra] measurement task runs; the dormancy horizon has no measured basis until then.
- Whether AppleScript can write BPM and Comments is unproven; two tagging tasks stay blocked behind the spike.
- The Library Standing Condition (<5% missing year/genre) has never been measured, so it cannot currently be evaluated either way.
- cleanup.py's XML dependency is recorded but not resolved; it is the last manual-export path in the codebase.
- Now holds two tasks after three months of an empty Now - the review's judgment, not yet evidence that the work resumed.

**Possible next-session objectives:**
- [infra] Measure inflow cadence from Apple Music Date Added and re-base the dormancy horizon (recommended)
- [library] Audit metadata quality - surface tracks missing BPM or key data

### 2026-09-19 — Session close

<!-- gtd-session: 777f5e73-64fe-4593-abb3-e170dbfc6078 -->

**Outcomes:**
- Rewrote PLANNING.md as a current charter: 407 -> 272 lines, validator clean, all six required program sections intact.
- Replaced the 10-entry historical 'Key Decisions and Rationale' narrative with 'Architecture Decisions in Force' - only decisions still governing behavior, each verified against code, with superseded reasoning left to Git and ARCHIVE/SESSION-LOG.md rather than copied into a new historical document.
- Reconciled the XML-vs-AppleScript decision to current reality: live AppleScript is the read and write path; the single remaining XML consumer is cleanup.py:145 via apple_music.py:8, and that export is absent as of 2026-09-19.
- Replaced 'Python First, Rust Later' with the current architecture: Rust inner loop via PyO3, ImportError fallback to pure Python (mixer.py:13-26), Held-Karp exact for n <= 20 (HELD_KARP_MAX_TRACKS=20, dispatched mixer.py:652), time-budgeted SA above.
- Reconciled the karaoke v1/v2 evolution into single current guidance: one canonical script, channel fit chosen by mode (--invert-bands, --no-lut) rather than by declaring channels unsupported - which reverses the 2026-04-28 'not a good fit' caveat that the shipped flags had already made false.
- Restructured the Objective around the program's actual center: library enrichment is the continuing work, and an area table states what each other area contributes and which reference owns its detail.
- Removed superseded annotations, resolved Open Questions #2 and #5, obsolete phase language, and the duplicated Notes section; operational detail now links to its owning reference instead of being restated.
- Corrected a safety claim before it shipped: a draft heading asserted library writes are gated per track and never unattended. Four other scripts in library-management/ write to the live library behind a single run-level input() confirmation, so the guarantee was narrowed to the interactive taggers and the batch writers named.
- Corrected two downstream consumers: PROJECT-LOCAL-CONTEXT.md's Purpose now points at PLANNING's Objective instead of restating a drifted three-domain summary, and README.md's unqualified '60x throughput' claim was bounded to its single 2026-02-17 17-track benchmark, matching the bound already recorded for PLANNING and PLC.

**Decisions:**
- Requirement dispositions: backup-before-bulk-writes -> Standing Condition (Infra) + existing task; read-only-XML-first -> superseded by shipped live writes; Python-first -> satisfied by the Rust port; compound taxonomy, artist+name search, Rust fallback, Held-Karp dispatch, modular per-area context -> verified still in force and retained.
- Three requirements were found unmet with nothing carrying them and were preserved as explicit Open Questions rather than dropped: sub-threshold genre reclassification, the never-built isolated test library, and the uneven track-identity protection between the two taggers.
- No tasks were added and no code was changed. Each preserved obligation is an owner decision about scope or priority, which this cleanup was not authorized to make.
- Verified claims are stated with their evidence and bounded by it; performance figures name their benchmark rather than generalizing.

**Unresolved:**
- Sub-threshold genres: PLC, common/README.md and library-management/CLAUDE.md all promise that <20-song genres 'will be reclassified later'. No task or Standing Condition carries it. Schedule, redefine, or retire.
- Isolated test library: live writes were adopted on the understanding that AppleScript work could be tested against a separate library. It was never built; the keypress gate and --dry-run are preview and consent, not isolation.
- Track-identity protection is uneven: resolve_tagger.py verifies identity via verify_track() and passes artist+name; tag_tracks.py does neither and writes by database ID alone, which is the staleness failure the 2026-02-15 decision was adopted to fix. Both values are in scope at tag_tracks.py:137.
- Four run-level-gated batch writers can still write to the production library outside the documented workflow; the outstanding backup/restore condition is what covers them.
- Inflow cadence, the BPM/Comments write path, and the Library <5% measurement remain open and are carried by existing Now/Next tasks.

**Possible next-session objectives:**
- [infra] Measure inflow cadence from Apple Music Date Added and re-base the dormancy horizon (recommended)
- Decide the three preserved obligations: sub-threshold genres, isolated test library, tagger identity protection

### 2026-09-19 — Session close

<!-- gtd-session: 1e01d0fc-430b-4bca-9f6d-136bd4cc994f -->

**Outcomes:**
- Closed the track-identity gap in tag_tracks.py: it now calls verify_track() before writing and passes artist+name into update_track_metadata(), matching resolve_tagger.py. Verified offline with AppleScript stubbed - a stale ID is skipped with no write, a good track is written with artist+name, and --dry-run issues no writes while still running the check.
- Replaced the per-track AppleScript read pattern in common/load_from_music_app.py with bulk column reads. The full 19,061-track library now loads in 6.19s; the previous pattern was still unfinished after 20 minutes. Verified byte-identical output against the legacy reader across all 14 columns on 300-row samples from both DJ master playlists.
- Found and fixed two silent-corruption traps while building the bulk reader. Python counts \x1c-\x1f as whitespace, so run_applescript()'s .strip() ate trailing separators and returned short columns (Album came back 1,861 of 2,361). Absent properties also arrive as the literal text 'missing value', not ''. A desync assertion now refuses skewed rows rather than silently misaligning one track's metadata onto another - it is what caught the first bug.
- Measured the Library Standing Condition for the first time: across 8,612 DJ tracks, 0 missing year and 0 missing genre (0.00%, target <5%) - the condition is met. BPM is absent on 15 tracks (0.17%) and a Camelot key on 17 (0.20%).
- Answered the sub-threshold genre question with data: 7 genre strings covering 44 DJ tracks sit under 20 songs, 3 of them off-taxonomy (Special, K-Pop, Alternative).
- Corrected the library-size claim across PLANNING, PLC and library-management/CLAUDE.md: 19,061 tracks total, of which the DJ library is 8,613 unique tracks (MASTER LIST DJ AUDIO 6,252 + MASTER LIST DJ VIDEO 2,361, zero overlap). The docs had said '10,000+' throughout.
- Recorded the owner's decision on the isolated test library, and the no-deletion property it depends on, as a Standing Condition rather than a one-time check.

**Decisions:**
- No separate test library. --dry-run plus the per-track keypress is sufficient preview and consent, conditional on no script in this program deleting a library track - verified today and now carried as a Standing Condition so a future delete path forces the decision to be revisited.
- The DJ library, not the whole Apple Music library, is the enrichment scope: 8,613 tracks in the two master playlists used to run a dance party. Standing Conditions are measured against that subset.
- Legacy per-track readers (get_tracks_batch, get_playlist_tracks_batch) are retained for compatibility and marked legacy rather than deleted; nothing calls them.
- The bulk reader fails loudly on column desync rather than returning rows that look plausible but attach the wrong metadata to a track.

**Unresolved:**
- Sub-threshold genres: a 44-track cleanup across 7 strings. Still no task or Standing Condition carries it - schedule, redefine, or retire.
- BPM/Comments write path: still unproven, but the backlog it blocks is 15 and 17 tracks, so hand-correction in Music.app may retire the need. Decide whether the spike is still worth doing.
- One DJ track ID (8,612 of 8,613) did not match a row in the library read - likely a cloud or unavailable track, not investigated.
- The Camelot-key count uses a \d{1,2}[AB] pattern over Comments, so 17 is approximate.
- Four run-level-gated batch writers can still write to the production library outside the documented workflow.
- Inflow cadence remains a stated expectation; the [infra] measurement task is still open and now has a fast reader to build on.

**Possible next-session objectives:**
- [infra] Measure inflow cadence from Apple Music Date Added - the bulk reader makes this cheap now (recommended)
- Decide the sub-threshold genre cleanup (44 tracks) and whether the BPM/Comments spike is still warranted

### 2026-09-19 — Session close

<!-- gtd-session: 096bfd55-f03c-4431-bace-6ec910adf292 -->

**Outcomes:**
- Retagged the 2 K-Pop tracks to Pop through the interactive tagger (user confirmed each keypress); verified afterwards that both now read genre=Pop with year still 2025, since the request set year to None so only genre was written.
- K-Pop is retired from the taxonomy: the DJ subset went from 30 to 29 distinct genre strings and from 3 off-taxonomy strings to 2.
- Corrected the scope of the sub-threshold commitment before acting on it. It was never a 44-track job: 4 of the 7 sub-threshold strings are canonical master-list genres that are simply small inside the DJ subset - Classical, Lyrical has 5 DJ tracks but 1,459 library-wide. Only 5 tracks were genuinely off-taxonomy.
- Grounded each proposed mapping in existing library tagging rather than a generic rule. K-Pop -> Pop is supported by BTS (4/4 Pop) and by track 61814, a near-duplicate of 61723 already tagged Pop. For 3SEX the user's blanket 'Alternative -> Alternative, Indie, Grunge, Punk' rule was not supported by their own data (0 of 120 tracks by Indochine and Christine and the Queens use that genre), so New-Wave, Techno-Pop, Electro-Pop, Synth-Pop was proposed and approved as the only genre both artists share.
- Found that track 61063 (Indochine & Christine and the Queens - 3SEX) cannot be written by any supported path: cloud status = subscription, and it is unreachable through library playlist 1 by either database ID or artist+name. verify_track() returned NOT_FOUND and the tagger would have skipped it. Recorded as an open question with the manual workaround.
- This also explains the loose end from the previous session: the one DJ track that failed to match (8,612 of 8,613 ids) is this same subscription track.
- Reconciled the now-disproved taxonomy rule in its four homes - PLANNING, PROJECT-LOCAL-CONTEXT, common/README.md and library-management/CLAUDE.md all said smaller genres 'will be reclassified later', which conflated 'small' with 'off-taxonomy'.

**Decisions:**
- Canonical genres that are small within the DJ subset are left alone. Small is not the same as off-taxonomy, and remapping Classical, Lyrical on the basis of 5 DJ tracks would be a taxonomy change rather than a cleanup.
- Special (2 tracks, New Year countdown audio + video) is deliberately retained off-taxonomy. Holiday was offered as a canonical alternative and declined; it stays as a party-utility category.
- 3SEX maps to New-Wave, Techno-Pop, Electro-Pop, Synth-Pop rather than the blanket Alternative mapping, on the evidence of how both artists are already tagged.
- No bespoke write path was built for the subscription track. A playlist-scoped write would bypass the taggers' consent model for a single track; hand-editing in Music.app is the recorded workaround.

**Unresolved:**
- Track 61063 still carries genre 'Alternative'. It needs a manual Get Info edit in Music.app, and that edit may not survive a library re-sync.
- Whether subscription tracks are in scope for tagging at all is undecided. If they are, the write path needs a playlist-scoped lookup that no current code has.
- Tracks 61723 and 61814 are near-duplicates of the same song ('Golden (Lyrics Video)' vs 'Golden (Lyric Video)') differing by one character; both are now Pop, but the duplicate pair itself is unreconciled and is what /resolve-inconsistencies exists for.
- BPM (15 tracks) and Camelot key (17 tracks) gaps are unchanged; the BPM/Comments write-path spike is still undecided.
- Inflow cadence remains a stated expectation; the [infra] measurement task is still open.

**Possible next-session objectives:**
- [infra] Measure inflow cadence from Apple Music Date Added - the bulk reader makes this cheap (recommended)
- Reconcile the duplicate 'Golden' pair (61723 / 61814) via /resolve-inconsistencies

### 2026-10-10 — Session close

<!-- gtd-session: e3506137-a692-4eb1-8e98-5ebb06233d4b -->

**Outcomes:**
- Added the /ydj-dl Claude Code command (.claude/commands/ydj-dl.md): downloads the private "ydj dl" YouTube playlist with a dedicated --download-archive (~/.config/yt-dlp/ydj-dl-archive.txt), reports failures, then dry-runs rename_youtube.py.
- First run downloaded all 36 playlist entries (35 new, 1 already present); all 36 are archived, so re-runs fetch only new additions.
- Fixed rename_youtube.py: yt-dlp's "⧸" slash stand-in now maps to " + " instead of being stripped (which glued words together).
- Renamed the 42 files in ~/Movies/YouTube Downloads/ by hand where the rename script mis-parsed (swapped or missing artists, glued words); all mashups now read "Artist 1 & Artist 2 - Song A + Song B (...)".

**Decisions:**
- Dropped the planned /ydj-dl-empty (YouTube Data API OAuth playlist emptying): Google Cloud OAuth app setup (Branding, publishing) was more friction than the feature is worth. The download archive makes emptying unnecessary, and clearing the playlist by hand on its web page is quick. Code restorable from ec85626.
- No slashes anywhere in library filenames, for cross-platform export; pipes were rejected too (illegal on Windows). Use " + " between mashed-up song titles.
- yt-dlp keeps using Safari cookies; the user accepts re-signing in to Safari as ycdupre@gmail.com when the session lapses.

**Unresolved:**
- Apple Music titles already in the library may still contain "/"; a read-only scan was offered but not taken up.
- A half-configured "ydj-dl" OAuth app (Testing, no client) remains in the ydj-music-studio Google Cloud project; harmless, unused.

**Possible next-session objectives:**
- Audit metadata quality: surface tracks missing BPM or key data (recommended)
- Import today's downloads into Apple Music and tag year/genre

### 2026-10-11 — Session close

<!-- gtd-session: 68d7591f-5ebd-4e52-9f24-6620a3d44bf6 -->

**Outcomes:**
- Backfilled year and genre for the 26 newly imported tracks via /fill-missing-genres-years; "Genre or Year Blank" is now empty.
- Resolved 12 variant groups via /resolve-inconsistencies (Rush, Condemnation, Sorry, Hips Don't Lie, Stronger, Love To Go and others); fixed two tracks the tools missed directly via AppleScript.
- Renamed 21 mashups across the Apple Music library to "Artist 1 & Artist 2 - Song A + Song B (credit)", fixing typos (Smath Mouth, Propaganga, P-Machiney, Loose Yourself) on the way; restored two truncated Matt One mashup titles.
- Recorded the year rule, the mashup naming convention and /ydj-dl in PROJECT-LOCAL-CONTEXT.md.

**Decisions:**
- Mashups take the mashup's own year; remixes, edits, videos and live versions take the original release year.
- Mashup artist field holds the original artists in song order; performer/remixer credit (including YDJ and Pomplamoose covers) goes in parentheses. Official "x"/"vs" collab credits are not mashups and stay as released.

**Unresolved:**
- Two MPEG-4 videos (Love To Go, Stronger 2013 copy) were not updated by the tagger/resolver even though their groups were resolved; cause unknown (skipped keypress or a silent write miss). Fixed by hand.
- User will rename by ear: Dua Lipa vs. Snap, the New Order/Depeche Mode/Daft Punk mashups, B.O.B. "Airplanes Mashup", Fort Minor "Remember the name Mashup".
- Duplicate "Stronger (Video)" (purchased + downloaded) left for the user to prune.

**Possible next-session objectives:**
- Audit metadata quality: surface tracks missing BPM or key data (recommended)
- Investigate the missed tagger writes on MPEG-4 videos

### 2026-11-10 — Session close

<!-- gtd-session: fc9f0c1f-eb26-4747-8457-cf0e4f01f329 -->

**Outcomes:**
- Built `pillarbox/` (README there): `scan.py` finds DJ videos whose picture doesn't fill 16:9, `widen.py` crops or non-linearly fills one video, `apply.py` converts library files in place behind a `-backup` copy with a log and restore. Committed in 069d9fb, bf594d2, 7257c56, 9ccdffa.
- Scanned MASTER LIST DJ VIDEO (2,440 entries, 2,368 unique files) in ~7 min: 13 squeezed 5:4 pillarbox, 123 4:3 pillarbox, 198 widescreen letterboxed inside 4:3, 82 other pillarbox, 20 soft/blurred sides, 522 native 4:3 files, 445 letterbox, 952 ok.
- Converted 231 videos in place, all verified before the swap (shown frames, identical audio packets and checksum, identical tags incl. Serato/MIK): 95 near-16:9 letterbox-in-4x3 cropped, 13 pillarbox-5x4 shape-corrected and filled to 1920x1080, 123 pillarbox-4x3 cropped to 4:3. User spot-checked in Music; the 231 backups (13.7 GB) were trashed and the Trash emptied.
- Added `common/playlist_paths.swift` + `get_playlist_file_paths()`: playlist file paths via the iTunesLibrary framework in ~9 s, where Music's `location` over AppleScript takes ~0.2 s per track.
- Logged a Next task to deduplicate MASTER LIST DJ VIDEO and remove or relocate the 4 tracks with missing video files.

**Decisions:**
- Per-category treatment: near-16:9 letterbox-in-4x3 -> crop; pillarbox-5x4 (4:3 PAL that lost its pixel shape) -> correct to 4:3, 5% zoom, cubic non-linear fill (x1.08 centre, x1.95 edge); pillarbox-4x3 -> pure crop at the measured shape, no zoom or stretch, not forced to exactly 1440 wide.
- Library files are replaced at the same path so Apple Music needs no re-import; each original is kept as `<name>-backup` until checked.
- 5:4 band narrowed to 1.20-1.275: pictures measuring 1.275-1.29 are 4:3 with dark edges, not PAL squeeze.
- Verification checks what is played (shown frames, audio packet list + checksum), not container header counts, which old YouTube uploads often get wrong.

**Unresolved:**
- 3 files in MASTER LIST DJ VIDEO have no video stream (Flight Facilities - Down To Earth (Wankelmut Remix), Lost Frequencies ft. Janieck Devy - Reality, Marlon Roudette - When The Beat Drops Out); 2 videos were too dark to classify.
- Love To Go is one of the 9 videos listed 9x in the playlist; possibly related to the open task about two MPEG-4 videos left unwritten.
- Extreme Ways (Bourne identity version) is a 320x172 source; the user plans to delete it.
- The soft-sides detector is about half false positives (lyric videos, plain backgrounds); treat that category as a review list.

**Possible next-session objectives:**
- Audit metadata quality: surface DJ tracks missing BPM or key data (Now top) (recommended)
- Deduplicate MASTER LIST DJ VIDEO and resolve the 4 missing and 3 audio-only video entries
- Decide treatment for the remaining pillarbox candidates

### 2026-11-11 — Session close

<!-- gtd-session: c694d160-dbbd-47bc-a592-83b83744cee2 -->

**Outcomes:**
- Checked every local library video (2,650 files) for duplicates: no byte-identical files. The '9 videos listed 9x' in MASTER LIST DJ VIDEO was a Music.app bug that stores the last batch added to a playlist again as a block (also 18 tracks x19 in MASTER LIST DJ AUDIO): real entries, but the same track and file.
- Compared the video/audio data and sampled frames of every same-name pair; about 12 were the same video under two names. The user removed the weaker copy of each in Music.app (files to the Trash), the repeated playlist entries, the stale entries whose files were gone (Muse Plug In Baby, VIZE End Of Slaphouse), the extra Weird Al entry that shared a file, and moved the 3 audio-only files to MASTER LIST DJ AUDIO.
- Re-verified after cleanup: MASTER LIST DJ VIDEO 2,350 and MASTER LIST DJ AUDIO 6,272 entries, no repeats, no same-title duplicates. Library 18,881 tracks, DJ library 8,622; counts refreshed in PLANNING, PROJECT-LOCAL-CONTEXT and library-management/CLAUDE.md.
- PROJECT-LOCAL-CONTEXT now says to count playlists by unique track, and records the duplicate-video rule (purchased + plain pair is kept; judge by content, not title; Keep File when entries share a file).
- Added a Next task to download the two DJ videos still missing locally.

**Decisions:**
- A Purchased (possibly DRM-locked) copy plus a plain copy of the same video is a deliberate pair, not a duplicate (32 such pairs).
- Repeated playlist entries and duplicate tracks are removed by hand in Music.app, not by script, keeping the no-deletion Standing Condition intact.

**Completed tasks:**
- Deduplicate MASTER LIST DJ VIDEO (9 videos listed 9x each, e.g. Love To Go) and remove from Music or relocate the 4 tracks whose video files are missing (see pillarbox/data/report.csv) [library]

**Unresolved:**
- Relinking the missing Moon Ray - Comanchero entry pointed it at the DJ ÖZGÜR remix file, so MASTER LIST DJ VIDEO lists that remix twice (one entry now reads as kind Music). Carried by the new download task.
- Love To Go was in both repeated blocks; whether the repeats explain the open 'two MPEG-4 videos left unwritten' task is not verified.
- Ideas NYE 2027 still holds 271 entries for 29 songs; small repeats remain in 'Ignore year or genre inconsistencies', 'Purchased' and 'Serie Rock' (left as is).

**Possible next-session objectives:**
- Audit metadata quality: list DJ tracks missing BPM or key, fix them, and decide whether the BPM/Comments write spike and the two blocked Later tasks can go (Now top) (recommended)
- Measure inflow cadence from Date Added (cheap now via the iTunesLibrary framework) and re-base the dormancy horizon
- Download the two missing DJ videos and remove the extra DJ ÖZGÜR - Comanchero entry

### 2026-11-11 — Session close

<!-- gtd-session: 553bf0c0-a31e-446f-afa4-41040a496188 -->

**Outcomes:**
- Integrated the Lefaou hard-drive MP3s: 1,449 added to the Apple Music library in playlist "Lefaou import", verified one-to-one against the library (copied into the media folder, correct artist/title, length within 1 s, genre and year blank, no duplicates). Library now 20,330 tracks; DJ playlists unchanged (6,272 + 2,350); no existing track modified or removed.
- Moved 223 source files to the Trash (108 damaged, 62 below 192 kbps or fake bitrate, 53 in-folder duplicates); skipped 353 already owned. The user is trashing the rest of the source folder.
- PLANNING: library count 20,330; Last inflow 2026-11-11 (this import); Date Added is readable through the iTunesLibrary framework, which unblocks measuring inflow cadence.
- PROJECT-LOCAL-CONTEXT: count refreshed and a new "Importing files" note (add one file at a time, Music copies into its media folder, strip stacked ID3v1 tags before rewriting MP3 tags). library-management/CLAUDE.md count refreshed.

**Decisions:**
- Import rules: 192 kbps floor (spectral cutoff exposes fake high bitrates); library only, the user moves tracks into the DJ playlists by hand; genre and year blanked because filename years are CD-rip years; audio imported for the 51 songs owned only as video.
- Same Artist - Title is a duplicate regardless of the filename year; length differences over 25 s were imported with an (Edit)/(Long Version) label.
- The 9 upgrade candidates (higher-bitrate copies of owned 128-160k tracks) and the 15 borderline files (10-25 s off the owned copy) are dropped with the source folder; no task carried.

**Unresolved:**
- "Genre or Year Blank" is library-wide and now holds the 1,449 imports, which are outside the DJ tagging scope until moved into the DJ playlists; a /fill-missing-genres-years run would process all of them.

**Possible next-session objectives:**
- Measure inflow cadence from Date Added via the iTunesLibrary framework and re-base the dormancy horizon in PLANNING Inflow (recommended)
- Audit metadata quality: surface DJ tracks missing BPM or key data

### 2026-11-21 — Session close

<!-- gtd-session: cfc736ed-da14-44c3-88f1-c6085fe44a99 -->

**Outcomes:**
- Delogo shipped (852cfbb): `delogo/delogo.py` finds fixed overlays of any colour (edges that hold still while the picture changes), tracks when each is on screen and erases it with ffmpeg removelogo; `pillarbox/apply.py --delogo` swaps a reviewed render in place. Erasure "Oh L'Amour" done.
- rename_youtube: the karaoke cleanup no longer eats the artist or title, and exact artist matches take the library's spelling (417ea8e, 2b69819). Two /ydj-dl runs renamed and imported.
- Library backup/restore shipped and tested end to end (b16e6c8): `common/library_backup.py` backs up and verifies the library; restore goes through Music's Choose Library.
- Artist spelling cleanup (1a550a7): `library-management/artist_spellings.py` with per-artist review against MusicBrainz, a journal and undo. 81 artists and 714 tracks changed, 89 files moved. On 2026-11-22 Björk was switched back to the accented spelling (15 files moved).
- VirtualDJ incident: the cleanup's VirtualDJ step rewrote database.xml with LF line endings. VirtualDJ set it aside as broken and the user restored the 2026-10-15 copy from Time Machine. The step was removed and scripts no longer edit VirtualDJ files.
- Cloud-only duplicates: the 23 "File permission error (-54)" refusals are cloud-only copies of local files that were already fixed. 151 cloud duplicates found. Their downloaded copies were added to the playlists only the cloud copy was in (22 additions) and given the cloud copy's higher stars (7 tracks). All 151 are in the playlist "Cloud duplicates to delete".

**Decisions:**
- Delogo is a separate tool. apply.py --delogo only swaps in a render the user has watched; it never renders one itself.
- Restore goes through Music's Choose Library, never by copying files back: AMPLibraryAgent overwrote a file-level restore.
- Artist spellings are approved one artist at a time, with a backup taken first and every write journaled for undo.
- Scripts never edit VirtualDJ's database.xml or lists. Cue points lost when files move are accepted.
- Cloud-only duplicates are not downloaded, since that would only duplicate local files. Their playlists and stars are carried to the downloaded copy, and the user deletes them by hand.

**Completed tasks:**
- Document and test an Apple Music backup/restore workflow before further bulk writes [infra]

**Unresolved:**
- Deletions by hand in Music: the 151 tracks in "Cloud duplicates to delete" (then the playlist itself) and the 3 "YDJ restore test" playlists. Also by hand: set the artist on subscription track Mylene Farmer "XXL (Blue Stahli Remix)".
- 22 cloud-only tracks share a title with a downloaded track but differ in length; not reviewed.
- 247 tracks have no artist.
- 4 library backups, 2.0 GB, in ~/Music/Music/YDJ Library Backups. Keep the newest and move the older ones to the Trash once the artist changes are confirmed.
- VirtualDJ appeared to re-read cue points from file tags for two moved videos; not confirmed.
- Delogo falsely flags static scenes with flickering light; use --skip.

**Possible next-session objectives:**
- Run the BPM/Comments AppleScript write spike; it decides whether BPM and Camelot-key tagging can be done at all (recommended)
- Audit which DJ tracks are missing BPM or key

### 2026-11-22 — Session close

<!-- gtd-session: 9488512f-074e-48c9-ad1e-2d88ca5754f6 -->

**Outcomes:**
- Karaoke tooling moved from the Intel ffmpeg 4.3.1 (/usr/local) to the Apple-silicon ffmpeg 8.1.1 (/opt/homebrew), ahead of removing the Rosetta Homebrew; coordinated with the global-agent-tools session (8d2cfc0). The Party Tyme and both Sing King workflows now call /opt/homebrew/bin/ffmpeg. The GUI no longer puts /usr/local/bin on PATH; it was rebuilt and reinstalled.
- Before the edit, both ffmpeg builds ran every workflow command on a 45 s Britney Spears - Criminal sample. Output matched apart from normal encoder differences. 8.1.1 is 2-5x faster, drops 2 duplicate frames that 4.3.1 added at the end, and with -shortest stops exactly at the end of the audio. After the edit, these passed on 8.1.1: plutil -lint, the commands taken from the edited files, one real Automator run, and a GUI preview and full render.
- Retired two workflow copies whose source is the automator-workflows repo (8d2cfc0, 88a3a06): the interactive ffmpeg workflow (same script as the installed 'Convert Video with ffmpeg') and this repo's older Karaoke Process copy. karaoke-process.md and PROJECT-LOCAL-CONTEXT.md now point to automator-workflows and no longer say to copy the old version over the installed one. The GUI's hint no longer says 'Karaoke Process v2'.

**Decisions:**
- Workflows call ffmpeg by the absolute path /opt/homebrew/bin/ffmpeg, with no /usr/local fallback: Automator's PATH has no Homebrew, and the Intel Homebrew in /usr/local (run under Rosetta) is being removed before macOS 28.
- The automator-workflows repo is the source for installed Quick Actions. This repo keeps no copies of them.
- The three legacy karaoke workflows (Party Tyme, Sing King left and right) stay as runnable references for now. Whether to retire or fix them is a Later task.

**Unresolved:**
- Homebrew's ffmpeg 8.1.1 has no drawtext, subtitles or ass filters. Nothing in this repo uses them.
- /Applications/ffmpeg is a 2020 Intel-only build that stops working when Rosetta goes. Nothing here uses it; the global-agent-tools session removes it once automator-workflows stops using it.
- Moving to ffmpeg 9 is a later, separate step run from global-agent-tools.

**Possible next-session objectives:**
- Run the BPM/Comments AppleScript write spike; it decides whether BPM and Camelot-key tagging can be done at all (recommended)
- Audit which DJ tracks are missing BPM or key

### 2026-11-24 — Session close

<!-- gtd-session: 077a0916-f694-4ab0-9c8e-cafe5d1b8fa5 -->

**Outcomes:**
- Rebuilt the venv from a trimmed requirements.txt on python@3.14, at the GAT session's request: 35 packages down to 6 (pandas 3.1.1, numpy 2.5.5, mutagen 1.48.1, maturin 1.16.0); fuzzywuzzy, python-Levenshtein, python-dateutil and pytz left requirements.txt. The old venv is in the Trash as ydj-venv-2026-11 (b9fafb3).
- Moved the mixer engine to pyo3 0.30.1, rand 0.10.4 and rustc 1.100 with no source change (68b88a4). Held-Karp gives identical cost, order and shifts for n = 6-20; SA, which is unseeded, was compared by distribution: 20 alternating runs at n = 40 gave median 147.25 (old) vs 145.5 (new); throughput up 1-5%. Results reported back to GAT.
- Docs: venv setup names python@3.14 because bare python3 is 3.15 with no packages; dependency lists updated; rename_music_file.py's tkinter needs python-tk@3.14, which GAT installed the same day (Tk 9.1) (692ed2f, this close).
- Read-only iTunesLibrary audit of the 8,622 DJ tracks: 0 missing year or genre, taxonomy unchanged (30 strings, 2 known off-taxonomy). 53 tracks lack BPM or a mixer-readable key; 9 of them are deliberate exclusions in playlist "Mixed in Keys Exlusions", leaving 44, 34 never run through Mixed In Key (23fb21b, 3a66a22).
- Measured inflow cadence from Date Added: additions in 29 of the last 36 months, longest lull 4 months (library) and 5 (DJ lists). PLANNING Inflow re-based on it.
- Created playlist "Needs Mixed In Key (2026-11-24)" with the 40 of the 44 that Mixed In Key can analyse; database IDs checked against artist and title, read back live 40 of 40.

**Decisions:**
- BPM and Camelot key come from Mixed In Key, not from this repo (owner, 2026-11-24). The AppleScript BPM/Comments write spike and in-repo BPM and key detection are retired; PLANNING Open Question 3 is resolved.
- Dormancy horizon stays at 12 months, now about 2.5 times the longest measured lull.
- Tracks in "Mixed in Keys Exlusions" (DJ mixes, medleys, full concerts) are left without BPM/key on purpose and are not counted as a gap.

**Completed tasks:**
- [library] Audit metadata quality - surface tracks missing BPM or key data
- Measure inflow cadence from Apple Music Date Added and re-base the dormancy horizon in PLANNING Inflow [infra]

**Dropped tasks:**
- Spike: verify AppleScript write support for BPM and Comments (blocks BPM and Camelot-key tagging) [library]
  - Reason: Superseded: BPM and key come from Mixed In Key (decided 2026-11-24), so no AppleScript BPM/Comments write path is needed.
- [library] BPM detection + tagging for tracks missing tempo data (blocked: no AppleScript BPM write path)
  - Reason: Superseded: Mixed In Key writes BPM; building BPM detection here would duplicate it (decided 2026-11-24).
- [library] Camelot key detection + tagging into the Comments field (blocked: no AppleScript Comments write path)
  - Reason: Superseded: Mixed In Key writes the Camelot key into Comments; building key detection here would duplicate it (decided 2026-11-24).

**Unresolved:**
- Untested whether Mixed In Key's tag writes show up in Music without a refresh; check one track after the MIK pass.
- rename_music_file.py's GUI has not been opened since Tk went from 8.6 to 9.1; launch it once before relying on it.
- The SA engine is unseeded, so future engine upgrades can only be compared by cost distribution, not exact output.

**Possible next-session objectives:**
- Investigate why tag_tracks/resolve_tagger left two MPEG-4 videos unwritten (Love To Go, Stronger) before further bulk writes (recommended)
- Build the repeatable DJ coverage audit, then re-measure BPM/key after the Mixed In Key pass

### 2026-12-09 — Session close

<!-- gtd-session: b26b90bf-e98e-4e2b-b5e6-d3ae97c6473a -->

**Outcomes:**
- Two /ydj-dl batches (2026-12-05; 2026-12-08: 51 of 53, 2 blocked by Sony claims) renamed and imported. rename_youtube.py now parses their title layouts (ea9af1d, 274faab, 2cad3a3); old vs new on 2,257 library titles and 2,349 library "Artist - Name" strings: every changed decision is a fix.
- /ydj-dl records each download's artist and channel; the rename step adds "(Video)" to moving pictures and turns still-picture uploads into .m4a without re-encoding (be2be2a).
- tag_tracks/resolve_tagger now write by the verified database ID (1734c56). Same-name twins had taken 2 of 69 writes in this session's /fill-missing-genres-years run (Stairway To Heaven, Lush Life), the same cause as the Love To Go / Stronger miss; both corrected and the overwritten Mothership Stairway restored. Run: 70 tracks, 69 written, library backed up first.
- New library-management/compilation_check/: OCR of a "Top 100" compilation video, matched against the library to a CSV. First run, 200 songs: EDM 62/100 owned as video, popular 49/100; the one missed match (Guru Josh / Guru Josh Project) is fixed in the repo version.
- 96 Mixed In Key tracks added to "MASTER LIST Key and Energy Set (ALL)" with right-click Add to Playlist: 9,416 -> 9,512 entries, no repeats. The repeated-entries bug is triggered by dragging several tracks (PROJECT-LOCAL-CONTEXT).
- DJ coverage after the Mixed In Key pass (2026-12-09): 8,680 DJ tracks, 5 without BPM, 1 without a mixer-readable key, down from 44 gaps.
- Mixer README rewritten to the current mixer (b5f92ec). PLANNING "Track identification", PROJECT-LOCAL-CONTEXT and README updated for this session's changes.

**Decisions:**
- Library writes find a track by database ID only, guarded by its exact artist and name; never by an artist + name lookup (PLANNING, Track identification).
- A slash inside a library artist's name becomes a space in filenames ("AC/DC" -> "AC DC"); " + " stays reserved for mashups (owner, 2026-12-08).
- Filename labels: "(LIVE)" becomes "(Live Video)" and visualizers "(Visualizer Video)" (owner, 2026-12-05).
- Still-picture YouTube uploads are kept as .m4a audio, not imported as videos.

**Completed tasks:**
- Investigate why tag_tracks/resolve_tagger left two MPEG-4 videos unwritten (Love To Go, Stronger) before further bulk writes [library]
- In Music, by hand: delete the tracks in playlist "Cloud duplicates to delete" (Option-Delete) and then the playlist; delete the 3 "YDJ restore test" playlists; set artist "Mylène Farmer" on subscription track "XXL (Blue Stahli Remix)" [library]
- Limit "Genre or Year Blank" (or /fill-missing-genres-years) to the DJ playlists; it now also holds the 1,449 out-of-scope Lefaou imports [library]

**Unresolved:**
- Pink Floyd "Another Brick In The Wall (Parts 1, 2 & 3)" and Queen "Don't Stop Me Now" were blocked; other uploads download today (Pink Floyd OtYmTHwRKO8 or AcTTWHJGx-k, Queen HdiILZVAk5A). The owner is choosing a source.
- The still-picture threshold (0.02) rests on 2 stills and 100 library videos; watch the next dry runs for a slow animated cover or a mostly static lyric video judged wrong.
- compilation_check needs a new layout function for each video's overlay positions.

**Possible next-session objectives:**
- Run compilation_check on "100 most streamed edm songs.mp4" and queue the missing tracks in "ydj dl" (recommended)
- Build the repeatable DJ coverage audit (year, genre, BPM, mixer key), reusing this session's iTunesLibrary count

### 2026-12-10 — Session close

<!-- gtd-session: 31b8ff2a-ea89-42eb-a242-cd4e193a330b -->

**Outcomes:**
- downloads/README.md and CLAUDE.md now describe the current flow (yt-dlp config, /ydj-dl, rename_youtube.py, still pictures to .m4a); the 5 MKV/Opus shell scripts were retired for one-off ffmpeg recipes; mixer/CLAUDE.md rewritten around the shipped Rust engine; README, PROJECT-LOCAL-CONTEXT and PLANNING no longer describe MKV/Opus conversion (e196d41).
- New library-management/coverage_audit.py (+ coverage_audit.swift): DJ coverage of year, genre, taxonomy, BPM and mixer-readable key in ~6 s, using the mixer's own key rule (24d47ea). Its first run found 10 BPM/key gaps, not the 6 counted earlier: 4 tracks carried Mixed In Key's two-key comment, which the mixer skips.
- The owner closed the gaps with Mixed In Key and by hand: 10 -> 1. Audit 2026-12-10, 8,679 DJ tracks: 0 missing year, genre or BPM; 1 unreadable key (We Are the World 25, a start/end pair). Keys for Girlfriend (10B), Sex and Candy (10A) and Higher Love (8A) were chosen from Hooktheory and Karaoke Version.
- Two .m4v DJ videos Mixed In Key would not open (Wellerman Pirates, Belly Dancer Exotic Car) were remuxed to .mp4 with audio and video bit-identical, tags set to the library's name and artist, and relinked by the owner; same tracks, playlists and metadata. The subscription 3SEX in MASTER LIST DJ AUDIO was replaced by the Matched copy.
- PROJECT-LOCAL-CONTEXT records how to replace a track's file (remux, tag trap, relink by hand); PLANNING carries the 2026-12-10 numbers and marks Open Question 1 moot for the DJ library.

**Decisions:**
- Two keys in Comments mean start key / end key, start first ("12B/7B - Energy 5"); a track that starts and ends in the same key carries one key even when a breakdown moves elsewhere. Mixed In Key's own two-key output is checked by hand (owner; PLANNING, aadc30c).
- The MKV/Opus conversion scripts are retired: the yt-dlp config only produces H.264/AAC .mp4 (owner).

**Completed tasks:**
- In Music: close the last DJ metadata gaps after the Mixed In Key pass: BPM for "3SEX" (subscription track, Get Info); a real key for Fatal Bazooka - MC Quebec City (comment says "All"); BPM for Wellerman [Kid 220 Mix] (Video), Belly Dancer (Exotic Car Video), Mylène Farmer - Live à Bercy La poupée qui fait non and Etienne Daho - Et si je m'en vais avant toi (fixed BPM); year 2009 and genre "EDM, House, Techno" on the new Stereo Love (Video) [library]
- Add a repeatable DJ coverage audit to the repo: iTunesLibrary dump counting missing year, genre, BPM and mixer-readable key, leaving out "Mixed in Keys Exlusions" [library]
- Rewrite downloads/README.md and downloads/CLAUDE.md for the current flow (yt-dlp mp4 config, /ydj-dl, rename_youtube.py, still pictures to .m4a); both still describe the old MKV/Opus pipeline. Check mixer/CLAUDE.md against mixer/README.md at the same time [downloads]

**Unresolved:**
- Music re-reads a relinked file's tags; setting a file track's location by script is writable per the dictionary but untested.
- Higher Love has a second, identical copy (359567992BEBADAC, same album and length) outside the DJ playlists; not reviewed as a duplicate.
- The Matched 3SEX's artist reads "Indochine ft.Christine and the Queens" (no space): a candidate for artist_spellings.py.
- Library BPMs are half-time for Girlfriend (82) and Sex and Candy (81) and double-time for We Are the World 25 (150); this matters only if they enter a mix.

**Possible next-session objectives:**
- Download Moon Ray - Comanchero (Video) through /ydj-dl and Sk8er Boi from iCloud, then remove the extra DJ ÖZGÜR entry (Now) (recommended)
- Make the mixer read start/end key pairs
- Rewrite library-management/CLAUDE.md

### 2026-12-10 — Session close

<!-- gtd-session: a23172f4-5d3d-4c26-ac40-08a21e50d0e8 -->

**Outcomes:**
- /ydj-dl batch (2026-12-10): Sk8er Boi, Moon Ray - Comanchero and two Gaullin uploads downloaded, renamed (Moon Ray and Gaullin by hand), imported, run through Mixed In Key and tagged (library backed up first). The playlist's 2 hidden SME-blocked videos (Pink Floyd, Queen) were the retries; the owner removed them and emptied the playlist.
- Moon Ray - Comanchero (Video) cleaned before import with delogo: BECO DVD corner logo and the 0:20-0:38 credit block removed, audio identical. A 16:9 crop was tried and rejected. New delogo options --span N=START-END and --box W:H:X:Y (filled with ffmpeg's delogo) made it one pass (6edc450).
- Now task done: the extra DJ ÖZGÜR - Comanchero entry was removed with Keep File; the real entry keeps its file.
- /resolve-inconsistencies: 28 groups found; 27 fixed (60 tracks, all verified consistent), Comanchero original + DJ ÖZGÜR remix ignored. Reissue years corrected (ABBA 1976/1975, This Corrosion 1987, I Feel You 1993, Hystereo 2014...). Library backed up first.
- Coverage 2026-12-10: 8,683 DJ tracks, 0 missing year, genre or BPM; 1 unreadable key (We Are the World 25, waiting on the start/end-key task). Full pillarbox report rebuilt after a single-file scan replaced it; pillarbox README now warns about that.

**Decisions:**
- A song's original release year is its first appearance, album or single, whichever came first (owner; PROJECT-LOCAL-CONTEXT year rule).
- A plain letterbox video keeps its bars when the widescreen picture is already a crop of the original: the 16:9 crop of Comanchero lost too much at the sides (owner).

**Completed tasks:**
- Download the missing DJ videos: Moon Ray - Comanchero (Video) (re-download; no Moon Ray track is left in the library) and Avril Lavigne - Sk8er Boi (Video) (iCloud purchase; not in MASTER LIST DJ VIDEO now, add it back); run both through Mixed In Key. Then remove the extra 'DJ ÖZGÜR - Comanchero' entry 2225F126A020E1CC (media kind song, left by the 2026-11-11 Moon Ray relink) with Keep File: it shares the real DJ ÖZGÜR file [library]

**Unresolved:**
- rename_youtube.py --apply also renames files listed under 'No artist detected' (it would have renamed the compilation_check video; worked around by moving it aside).
- The delogo fill leaves soft smudges where Comanchero's credit block crossed the dancer (0:20-0:38); accepted by the owner over the credits.

**Possible next-session objectives:**
- Check We Are the World 25's start and end keys on the keyboard and fix the Avril Lavigne years (Now + Next) (recommended)
- Make the mixer read start/end key pairs
- Improve /fill-missing-genres-years: curated-only votes and a consistency check on touched groups

### 2026-12-16 — Session close

<!-- gtd-session: 5fcb1156-d9f7-44b6-b26f-cea7178a4928 -->

**Outcomes:**
- ydj-dl batch: 6 playlist entries downloaded (0 skipped, 0 failed) and renamed; 4 names fixed by hand (Toxic (Uncut Video), L'Amour Toujours capitalization, XXL (Blue Stahli Remix) instead of the @bluestahli handle). One still-picture upload became an .m4a through the script; L'Amour Toujours (Extended) became an .m4a by audio stream copy after the owner found it was a 5-6 slide text slideshow the frame check had labeled (Video).
- Owner imported the batch: 1080p Toxic (Video) and Toxic (Uncut Video) replaced the 640x348 and 640x356 copies; the XXL Blue Stahli remix was kept as audio only (owner's 128 kbps MP3, already matched by iTunes Match).
- /fill-missing-genres-years tagged the 6 new tracks; 'Genre or Year Blank' is empty.
- Download docs now record the slideshow miss (README, CLAUDE.md); /resolve-inconsistencies and /fill-missing-genres-years run the project venv (bare python3 has no pandas, which resolve_inconsistencies.py needs).

**Decisions:**
- Mylène Farmer - XXL (Blue Stahli Remix) takes the original song's year, 1995 (Pop), not the remix's 2024, to match the other XXL tracks. Owner's choice for this track, not a general remix rule.

**Unresolved:**
- ~/Music/iTunes/iTunes Music/Music/Mylène Farmer/Unknown Album/XXL Blue Stahli Remix.m4a (AAC ~270 kbps, dated Nov 21) is referenced by no visible Mylène Farmer track: a fallback if iTunes Match fails, otherwise Trash it.
- Owner's own follow-ups: Mixed In Key pass on the 6 new tracks; waiting on iTunes Match for the two Gigi D'Agostino .m4a files.

**Possible next-session objectives:**
- Run library-management/compilation_check on '100 most streamed edm songs.mp4' and pick what to download (recommended)

### 2026-12-17 — Session close

<!-- gtd-session: fc519681-c37d-4c4d-ac8e-71366e40ee5f -->

**Outcomes:**
- Year fixes, 11 tracks, written by database ID after a library backup (2026-12-16 09.32.56) and checked in Music: Gigi D'Agostino - L'Amour Toujours to 1999 (4 tracks) and Britney Spears - Toxic to 2003 (4 tracks), wrong years the 2026-12-15 batch's tagging copied from older copies; Avril Lavigne Girlfriend (Video) to 2007, Complicated (Avril's Cut Video) to 2002, purchased Sk8er Boi (Video) to 2002.
- compilation_check on '100 most streamed edm songs.mp4' (new 'streams' layout in parse_ocr.py): 105 songs (100 ranks + 5 honorable mentions) -> 62 owned as a music video, 2 only as a lyrics or live video, 6 as audio only, 35 not in the library. Delivered as ~/Movies/YouTube Downloads/edm-streamed-library-check.xlsx (Songs and Summary sheets).
- compilation_check README records the third video, the ranks OCR missed, and the loose matcher's false matches (Stay, My Way) and miss (Fast Car remix under Tracy Chapman), each corrected with --overrides.

**Decisions:**
- Correction to the 2026-12-16 entry: XXL (Blue Stahli Remix) at 1995 follows the documented year rule (variants take the original song's year); it was not an exception to it.

**Completed tasks:**
- Fix Avril Lavigne years: Girlfriend (Video) 2003 -> 2007, Complicated (Avril's Cut Video) 2003 -> 2002, and the purchased Sk8er Boi (Video) 2003 -> 2002 (not in the DJ playlists, so the resolver skips it) [library]

**Unresolved:**
- '100 most streamed edm songs.mp4' is still in ~/Movies/YouTube Downloads/, and rename_youtube.py reads every .mp4 there: move it out before the next /ydj-dl, or leave it out of --apply.

**Possible next-session objectives:**
- Download the EDM songs the owner queues in 'ydj dl' with /ydj-dl, then tag them (recommended)
- rename_youtube.py: catch slideshows in the video check (c1c4c4f9)

### 2026-12-27 — Session close

<!-- gtd-session: 603f14df-016f-4362-846c-c918973d87d8 -->

**Outcomes:**
- New DJ video Alok & VIZE ft. Alida - Love Again (DawidDJ Remix) (Video), built from a VirtualDJ mix export: the export's picture re-encoded at CRF 23 (187 MB to 59 MB) and the original remix's audio as AAC 256k from Apple's encoder, in place of VirtualDJ's re-encode (which carried its -4 dB gain). Sync checked against the export: exact under ffmpeg, 3 ms under AVFoundation.
- Owner imported it, tagged it with Mixed In Key (12A, 128 BPM, Energy 6) and added it to MASTER LIST DJ VIDEO and MASTER MIXED IN KEY PROCESSED (once each). Year 2021 and genre EDM, House, Techno came from the file's tags; coverage_audit shows no gap for it.
- PROJECT-LOCAL-CONTEXT.md, Media Processing (ffmpeg): recipe and constraints for putting the original audio back on a VirtualDJ video-mix export.

**Decisions:**
- VirtualDJ-export audio swaps end as .mp4 with AAC 256k (aac_at, constrained VBR). Apple plays an MP3 stream-copied into .mp4 silent; .mov keeps the MP3 untouched but Mixed In Key won't open it and the library holds none; ALAC added 24 MB for a YouTube-sourced MP3. Video at CRF 23 (VMAF 93.3 against the export).

**Unresolved:**
- Mixed In Key rated the new video Energy 6 and the MP3 Energy 7 for the same music (the video's audio is 4 dB quieter); left as rated unless the owner aligns them by hand.

**Possible next-session objectives:**
- Check We Are the World 25's start and end keys and write its comment start first (c5eac2b7) (recommended)
- If VirtualDJ-export audio swaps recur, script the recipe (offset detection, frame shift, AAC encode, checks)

### 2026-12-28 — Session close

<!-- gtd-session: 60ed8182-6651-4b96-9a88-6efe886736ec -->

**Outcomes:**
- New area VDJ video: `vdj-video/vdj_swap.py` (alignment, plan, build, checks), `vdj-video/avcheck.swift` (AVFoundation playability check) and the `/vdj-swap` command, documented in `vdj-video/README.md`. It keeps a VirtualDJ mix export's picture and puts the original audio track back.
- Validated on the Love Again (DawidDJ Remix) export (same result as the hand-made file: +73 ms, 59 MB, sync 0.0 ms, macOS plays it) and on synthetic exports from an AAC track: copy with held frames, dropped frames, 2 s trim, another song leaking in (warned). Tempo +0.3%, a 10 s jump and the wrong source were refused.
- Testing caught and fixed two bugs: a jump on the audio deck was accepted as 'effects', and the copy-mode packet check misread ffmpeg's framemd5 lines.
- PLANNING.md gains the VDJ video area; PROJECT-LOCAL-CONTEXT.md's long recipe from the previous close became a pointer to the README; README.md lists the sixth workflow.

**Decisions:**
- The audio deck stays untouched in these mixes (no loop, jump, scratch, tempo or pitch change), so the script refuses rather than rebuilds when the offset is not constant. No rebuilding of looped audio in v1.
- AAC sources are stream-copied and the picture shifted by whole frames (sync error at most half a frame); MP3 and other formats become AAC 256k (aac_at), aligned exactly, with gain lowered to a -1 dBFS peak when the master would clip. Output is always .mp4 with AAC.
- The output ends with the export unless the source continues only as a quiet fade, which is kept over the held last frame; --end overrides. Video is libx264 CRF 23 at the export's resolution.
- The tool stops at a checked file; the owner plays it in VirtualDJ, imports it, tags it in Mixed In Key and adds it to the playlists.

**Unresolved:**
- VirtualDJ records at 1280x720 (recordVideoResolution default); 1920x1080 is available in Settings → Options if the owner wants full-HD exports. Not changed: VirtualDJ's files are never edited by scripts.

**Possible next-session objectives:**
- Check We Are the World 25's start and end keys on the keyboard and write its comment (the Now task) (recommended)
- Use /vdj-swap on the next VirtualDJ video-mix export
