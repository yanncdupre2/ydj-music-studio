# TODO — YDJ Music Studio

Backlog for the YDJ Music Studio project. Items are tagged by area:
`[mixer]`, `[library]`, `[downloads]`, `[karaoke]`, `[infra]`.
This file is machine-maintained: `gtd-finish-session` regenerates it. Add, move
or edit tasks through the close request's `task_changes`, never by hand.

## Now

- [ ] Check We Are the World 25's start and end keys on the keyboard (sources: starts in E, ends in F) and write the comment start first, likely '12B/7B - Energy 5' [library] <!-- gtd-task: c5eac2b7-4ce6-4e4d-ae30-2169250a0f27; next-action: true; outside-session: true -->

## Next

- [ ] Run library-management/compilation_check on "100 most streamed edm songs.mp4": add its layout (rank top left; artist above "TITLE (YEAR)" bottom left), then pick what to download [library] <!-- gtd-task: 4ad17b43-d171-4973-aeb1-c37e6ab8235b -->

- [ ] Fix Avril Lavigne years: Girlfriend (Video) 2003 -> 2007, Complicated (Avril's Cut Video) 2003 -> 2002, and the purchased Sk8er Boi (Video) 2003 -> 2002 (not in the DJ playlists, so the resolver skips it) [library] <!-- gtd-task: b60e75ac-fb1d-4916-84bb-8a2fd7316b45 -->

## Later

- [ ] Select the mixer input playlist per run instead of the hardcoded "Mixer input" name [mixer] <!-- gtd-task: 52eff23e-87f7-4640-badf-2ad02cb3996f -->

- [ ] Remove dead interactive_tagger.py and decide cleanup.py's XML-export dependency [infra] <!-- gtd-task: a853beaa-e632-4c39-9bdd-2d648c387224 -->

- [ ] Fill in the artist on the 247 tracks that have none [library] <!-- gtd-task: 3a0bc72c-f53b-4a1d-aa62-46e41f69b3ac -->

- [ ] Legacy Party Tyme and Sing King workflows: retire them, or fix their known problems: a temp file left in ~/Documents, no -y on the last Party Tyme step, duration cut to whole seconds, hardcoded 1920x1080, an ffmpeg check that does not stop the run, and audio re-encoded instead of copied [karaoke] <!-- gtd-task: 95d62b6e-e66d-4708-b1c5-17410041b12b -->

- [ ] GUI build.sh: move the old app bundle to the Trash instead of rm -rf, and make the install step work when /Applications already has the app [karaoke] <!-- gtd-task: bdc59d55-06ca-4459-b8f4-6454b5962731 -->

- [ ] Make the mixer use a track's start key into it and end key out of it when Comments hold 'Start/End' ('12B/7B - Energy 5'): parse both in camelot.py, pass start and end key ids to the Rust engine (edge_cost takes one key_ids array) and the Python fallback, and drop or recheck the ascending-BPM flip (mixer.py:845-853 assumes reversing costs nothing). Then have coverage_audit list two-key comments for review, since Mixed In Key's own pairs are not start/end [mixer] <!-- gtd-task: 534679db-7034-47ac-8256-c58e0232bf62 -->

- [ ] Rewrite library-management/CLAUDE.md: it still describes the XML-export data flow and a planned isolated test library (rejected in PLANNING), and omits coverage_audit, the taggers' database-ID writes and Mixed In Key [library] <!-- gtd-task: 5d01a308-5cf7-4de4-92fe-55ef3662e0cc -->

- [ ] Decide treatment for the remaining pillarbox candidates: 104 letterbox-in-4x3 not near 16:9, 84 pillarbox-other, 21 soft-sides, the 4:3 native-narrow files, and 5 new pillarbox-4x3 that apply.py converts without a mode (see pillarbox/data/report.html, rebuilt 2026-12-10) [pillarbox] <!-- gtd-task: efab578d-7681-4d88-ab34-d56a96c92c81 -->

- [ ] /fill-missing-genres-years: count an existing copy's genre as a strong vote only when it is on the 31-genre taxonomy (Apple labels like 'Electronic' are ignored; its year stays one vote, since purchased copies carry reissue years), and end the run with a consistency check on the groups it touched, offering to fix new and old copies together [library] <!-- gtd-task: e4236631-81c3-4bb3-ad8d-60f71884c9ba -->

- [ ] rename_youtube.py: leave files listed under 'No artist detected' untouched on --apply instead of renaming them [downloads] <!-- gtd-task: 2ccd5b8c-fa93-453b-921c-554774526386 -->

- [ ] rename_youtube.py: catch slideshows in the video check. Three frames at 20/50/80% called a 5-6 slide, mostly-text slideshow a moving picture (Gigi D'Agostino - L'Amour Toujours extended, 2026-12-15); sample many frames and count scene changes, and send few-slide files to the still-picture (.m4a) list [downloads] <!-- gtd-task: c1c4c4f9-8dd0-4f5b-bdf7-ec8e084911b5 -->

## Done

_(empty — checked-off items live here briefly until the next session close drains them into `SESSION-LOG.md`)_
