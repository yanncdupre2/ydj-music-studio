# Session Log

## Recent Sessions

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
