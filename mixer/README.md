# Mixer - Playlist Optimization

Orders a playlist for harmonic mixing and smooth tempo, using the Camelot wheel
and an exact (Held-Karp) or simulated-annealing optimizer.

## Usage

Run from the project root with the wrapper, which loads `~/.cargo/env` and the
venv so the Rust engine is importable:

```bash
./run-mixer.sh              # default 5-minute time budget
./run-mixer.sh 2            # 2-minute budget (positional, float minutes)
./run-mixer.sh 0.5 --export # quick run + write the order back to Apple Music
```

- **Input:** the Apple Music playlist named **"Mixer input"**. The name is
  hardcoded (`mixer.py`); there is no flag to pick another playlist yet.
- **`--export`** (opt-in): creates a new playlist `Mixer output <timestamp>` in
  the optimized order. It never changes "Mixer input". On a partial failure it
  reports the added/failed counts and does not roll back tracks already added.

### Track requirements

Each track needs:
- a **BPM** in Apple Music's BPM field
- a **Camelot key** as the first word of the **Comments** field (e.g. `5A`,
  `08B` - leading zeros are stripped)

Tracks missing either are skipped with a `WARNING` line.

## Files

- **`mixer.py`** - loads the playlist, runs the optimizer, prints and saves the result
- **`camelot.py`** - Camelot wheel logic: key parsing, semitone shifts, compatibility
- **`create_key_playlists.py`** - one-time helper that created the per-key smart
  playlists in Apple Music (`"6A or 1A(-1) or 11A(+1)"`, ...)
- **`HELD-KARP-PLAN.md`**, **`OPTIMIZER-PLAN.md`**, **`DOE-ANNEALING-PARAMS.md`** -
  design and tuning records
- **`mixes/`** - generated mix reports (gitignored)
- Rust engine source: `../src/ydj_mixer_engine/` (build steps in
  `../PROJECT-LOCAL-CONTEXT.md`)

## How It Works

### Camelot wheel and key shifts
Keys map to a 12-position wheel, A = minor and B = major. Each track may also be
pitch-shifted by -1, 0 or +1 semitone, which moves it to a different Camelot
key and opens up more transitions.

### Cost of a transition
| Transition | Harmonic cost |
|---|---|
| Same key (8A -> 8A) | 0 |
| Same number, other letter (8A -> 8B) | 0.5 |
| Neighbour number, same letter (8A -> 9A) | 0.5 |
| Anything else | 5 |
| ...and no single bridge key could fix it | 15 |

Tempo: no cost within 4.5 BPM; a 15-point penalty (5 x weight 3) above that.
Beyond 9 BPM the jump counts as a tempo break: 30 points, and the key is ignored.
Each shifted track adds 1 point. The optimizer minimizes the total.

### Engines
`mixer.py` picks the engine automatically:
1. **Held-Karp (Rust)** for playlists of **20 tracks or fewer** - finds the
   guaranteed best order, usually in seconds; the time budget doesn't matter.
2. **Simulated annealing (Rust)** for larger playlists - runs as many attempts
   as fit in the time budget and keeps the best.
3. **Simulated annealing (Python)** if the Rust engine isn't built - much slower.

The first lines of output say which engine loaded.

## Output

- **Terminal:** the final order with BPM, original key, shift, effective key and
  the harmonic (H) / tempo (T) cost of each transition. High-cost transitions get
  a `>> [... bridge]` line suggesting the keys and BPM range of a track to insert
  between them.
- **Report:** the same order and bridge suggestions as Markdown in
  `mixer/mixes/mix_<timestamp>.md`.
- The order is flipped, if needed, so the BPM trends upward. Reversing doesn't
  change the cost.

## Configuration

Constants at the top of `mixer.py`:
- `TEMPO_THRESHOLD = 4.5` - BPM difference allowed without penalty
- `TEMPO_PENALTY = 5`, `TEMPO_COST_WEIGHT = 3`, `TEMPO_BREAK_FACTOR = 2` - tempo penalty and break size
- `EXACT_MATCH_COST = 0`, `SAME_KEY_SCALE_CHANGE_COST = 0.5`, `KEY_DIFF_ONE_COST = 0.5`,
  `KEY_DIFF_ONE_SCALE_CHANGE_COST = 5`, `NON_HARMONIC_COST = 5` - harmonic costs
- `SHIFT_PENALTY = 1` - cost of each shifted track
- `OPTIMIZER_TIME_LIMIT_MINUTES = 5` - default budget (overridden by the CLI argument)
- `HELD_KARP_MAX_TRACKS = 20` - largest playlist solved exactly
- `TOTAL_ITERATIONS = 410000`, `INITIAL_TEMP = 500`, `FINAL_TEMP = 0.1` - annealing
  schedule (confirmed by the DOE in `DOE-ANNEALING-PARAMS.md`)

## Open Items

- Choose the input playlist by name instead of the hardcoded "Mixer input"
- Suggest real bridge tracks from the DJ library (code exists in `mixer.py`,
  disabled)
- Visual flow chart of the transitions
