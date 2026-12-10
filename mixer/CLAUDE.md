# Mixer - AI Agent Context

This subfolder orders a playlist for harmonic mixing and BPM continuity.
`README.md` is the full reference (usage, costs, engines, constants); this file is
what an agent changing the code must know.

## Quick Context

**State:** shipped and in use. A Rust engine (PyO3/maturin) solves playlists of
20 tracks or fewer exactly with Held-Karp, and larger ones by time-budgeted
simulated annealing. A pure-Python annealing loop is the fallback when the
engine isn't built. Input is the Apple Music playlist "Mixer input", read live by
AppleScript; `--export` writes the order to a new playlist.

**Run:** `./run-mixer.sh [minutes] [--export]` from the project root.
`./run-mixer.sh 0.5` is a quick check. Music must be running with a "Mixer input"
playlist.

## Key Files

- `mixer.py` - everything Python: load, cost tables, engine dispatch (`:652`),
  Python annealing fallback, report, export
- `camelot.py` - Camelot wheel: key parsing, semitone shifts, `extract_key_from_comments()`
- `create_key_playlists.py` - one-time helper that built the per-key smart playlists
- `../src/ydj_mixer_engine/src/` - Rust: `lib.rs` (Python entry points),
  `cost.rs`, `annealing.rs`, `held_karp.rs`
- `../run-mixer.sh` - loads `~/.cargo/env` and the venv, then runs `mixer.py`
- `../common/apple_music.py` - `load_playlist_from_app()`, `add_tracks_to_playlist()`
- `HELD-KARP-PLAN.md`, `OPTIMIZER-PLAN.md`, `DOE-ANNEALING-PARAMS.md` - design and tuning records

## Architecture

- **Python owns all I/O and reporting.** It turns the playlist into flat tables
  (BPMs, key ids, shift table, direct and indirect harmonic costs) plus
  cost and annealing parameter dicts, and passes them to Rust. The Rust engine
  holds no constants of its own.
- **Constants live only at the top of `mixer.py`.** Change a cost or threshold
  there and both engines follow.
- **The tempo formula exists twice:** in `mixer.py` (`tempo_cost_value()`,
  `_fast_edge_cost()`, used by the fallback and the report) and in `cost.rs`.
  Changing the formula, not just a constant, means changing both, then
  rebuilding (`maturin develop --release`; steps in `../PROJECT-LOCAL-CONTEXT.md`).
- **`mixer.py` is a top-level script.** Argument parsing and the playlist load run
  at import. Don't import it from other code.
- **Keys come from Mixed In Key.** Comments read `07A - Energy 7`;
  `extract_key_from_comments()` takes the first word and strips leading zeros.
  A track without a BPM or a readable key is skipped with a `WARNING`. This repo
  never writes BPM or Comments (`../PLANNING.md`, Architecture Decisions).

## Execution Constraints

- **Writes are additive.** `--export` creates `Mixer output <timestamp>` and never
  changes "Mixer input" or any other existing playlist. Keep it that way.
- **Don't modify `camelot.py`** except to fix a bug; the harmonic logic is tested.
- **Annealing parameters** (`TOTAL_ITERATIONS`, `INITIAL_TEMP`, `FINAL_TEMP`) were
  confirmed by a DOE (`DOE-ANNEALING-PARAMS.md`). Change them only with new
  measurements.

## Open Items

- The input playlist name is hardcoded: `mixer.py:221`,
  `load_playlist_from_app("Mixer input")`. A [mixer] task in `../TODO.md` carries it.
- Suggesting real bridge tracks from the DJ library: `find_insertion_candidates()`
  and `report_tempo_break_insertions()` exist, but their call sites
  (`mixer.py:617-632`, `:1025`) are commented out by design.
- Visual flow chart of the transitions.
