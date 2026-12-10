# Session Log

## Recent Sessions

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
