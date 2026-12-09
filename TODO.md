# TODO — YDJ Music Studio

Backlog for the YDJ Music Studio project. Items are tagged by area:
`[mixer]`, `[library]`, `[downloads]`, `[karaoke]`, `[infra]`.
This file is machine-maintained: `gtd-finish-session` regenerates it. Add, move
or edit tasks through the close request's `task_changes`, never by hand.

## Now

- [ ] In Music: close the last DJ metadata gaps after the Mixed In Key pass: BPM for "3SEX" (subscription track, Get Info); a real key for Fatal Bazooka - MC Quebec City (comment says "All"); BPM for Wellerman [Kid 220 Mix] (Video), Belly Dancer (Exotic Car Video), Mylène Farmer - Live à Bercy La poupée qui fait non and Etienne Daho - Et si je m'en vais avant toi (fixed BPM); year 2009 and genre "EDM, House, Techno" on the new Stereo Love (Video) [library] <!-- gtd-task: 249ee500-37b9-40da-84ec-2630913db13f; outside-session: true -->

## Next

- [ ] Download the missing DJ tracks: Moon Ray - Comanchero (Video) (re-download), Avril Lavigne - Sk8er Boi (Video) (iCloud purchase), and the cloud-only Bronski Beat - Hit That Perfect Beat (12 Inch Version) and Lost Frequencies, Zonderling & Kelvin Jones - Love To Go (Extended Mix); run the last three through Mixed In Key. Then remove the extra 'DJ ÖZGÜR - Comanchero' entry in MASTER LIST DJ VIDEO (kind Music, left by relinking Moon Ray) with Keep File: it shares the real DJ ÖZGÜR file [library] <!-- gtd-task: 00239d2a-640f-4c12-af24-7bdd03c0bebd -->

- [ ] Add a repeatable DJ coverage audit to the repo: iTunesLibrary dump counting missing year, genre, BPM and mixer-readable key, leaving out "Mixed in Keys Exlusions" [library] <!-- gtd-task: 5f2677b5-d730-4933-b8c5-b816f534d96d -->

- [ ] Run library-management/compilation_check on "100 most streamed edm songs.mp4": add its layout (rank top left; artist above "TITLE (YEAR)" bottom left), then pick what to download [library] <!-- gtd-task: 4ad17b43-d171-4973-aeb1-c37e6ab8235b -->

## Later

- [ ] Select the mixer input playlist per run instead of the hardcoded "Mixer input" name [mixer] <!-- gtd-task: 52eff23e-87f7-4640-badf-2ad02cb3996f -->

- [ ] Remove dead interactive_tagger.py and decide cleanup.py's XML-export dependency [infra] <!-- gtd-task: a853beaa-e632-4c39-9bdd-2d648c387224 -->

- [ ] Decide treatment for the remaining pillarbox candidates: 103 letterbox-in-4x3 not near 16:9, 82 pillarbox-other, 21 soft-sides, and the 4:3 native-narrow files (see pillarbox/data/report.html) [pillarbox] <!-- gtd-task: efab578d-7681-4d88-ab34-d56a96c92c81 -->

- [ ] Fill in the artist on the 247 tracks that have none [library] <!-- gtd-task: 3a0bc72c-f53b-4a1d-aa62-46e41f69b3ac -->

- [ ] Legacy Party Tyme and Sing King workflows: retire them, or fix their known problems: a temp file left in ~/Documents, no -y on the last Party Tyme step, duration cut to whole seconds, hardcoded 1920x1080, an ffmpeg check that does not stop the run, and audio re-encoded instead of copied [karaoke] <!-- gtd-task: 95d62b6e-e66d-4708-b1c5-17410041b12b -->

- [ ] GUI build.sh: move the old app bundle to the Trash instead of rm -rf, and make the install step work when /Applications already has the app [karaoke] <!-- gtd-task: bdc59d55-06ca-4459-b8f4-6454b5962731 -->

- [ ] Rewrite downloads/README.md and downloads/CLAUDE.md for the current flow (yt-dlp mp4 config, /ydj-dl, rename_youtube.py, still pictures to .m4a); both still describe the old MKV/Opus pipeline. Check mixer/CLAUDE.md against mixer/README.md at the same time [downloads] <!-- gtd-task: 66a79287-67dd-4c24-a14c-2000003dccb2 -->

## Done

_(empty — checked-off items live here briefly until the next session close drains them into `SESSION-LOG.md`)_
