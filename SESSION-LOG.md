# Session Log

## Recent Sessions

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
