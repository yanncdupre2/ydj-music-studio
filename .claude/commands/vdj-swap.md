Put the original audio track back on a VirtualDJ video-mix export: keep the export's picture, replace its re-encoded audio.

## Workflow

You are working in the `ydj-music-studio` project. Background, rules and limits:
`vdj-video/README.md`. The owner plays the extended or remix audio track on one
VirtualDJ deck, untouched, and cue-jumps or loops the music video on the other,
then exports the mix. `vdj-video/vdj_swap.py` measures the offset, refuses if
the audio deck was looped, jumped or retimed, builds `Artist - Title.mp4` next
to the export, and checks it.

Never edit VirtualDJ's files (`~/Library/Application Support/VirtualDJ/`);
reading them is fine. Never `rm`: files go to `~/.Trash`.

### Step 1: The export and the audio track
- **Export:** the file the user names, else VirtualDJ's record file, the newest
  `~/Desktop/Untitled*.mp4`. Confirm it if there are several.
- **Audio track:** find the one the user names in Music and show the
  candidates:
  ```bash
  osascript -e 'tell application "Music" to get {database ID, name, artist, kind, bit rate, duration} of (every track of library playlist 1 whose name contains "PART OF NAME")'
  ```
  Use an audio track (not a "video file" kind) whose duration is at least the
  export's. A subscription track (`Apple Music AAC audio file`, `.m4p`) can't be
  used: say so. When unsure between copies, the analysis settles it (only the
  right one lines up).

### Step 2: Name
The default title is the track's name plus " (Video)", the library's form when
the name already holds a parenthesis ("Cold Heart (PNAU Remix) (Video)"); tags
come from the track. Propose it and check that no library track already has
that artist and name. A different title goes in with `--title`. No "/" in a
name.

### Step 3: Analyse
```bash
cd /Users/fydupre/Projects/ydj-music-studio && venv/bin/python3 vdj-video/vdj_swap.py "EXPORT" --track-id ID --analyse
```
Show the report and explain it in plain words: the offset, whether the audio is
copied untouched (AAC source) or re-encoded (with any gain change), how the
output ends, and every WARNING. On REFUSED, explain the cause; don't work
around it (the original audio cannot line up with that picture). If the ending
looks wrong for this mix (for example, a still-loud tail the user wants
kept), ask, then pass `--end source` or `--end export`.

### Step 4: Build
Run the same command without `--analyse` (about a minute for 4 minutes of
video). Report the checks and the file's size. Exit code 1 means a check
failed: show it and stop.

### Step 5: The owner's part
Tell the user to:
1. Play it in VirtualDJ.
2. Import it into Music (Music reads its title, artist, genre and year).
3. Tag it with Mixed In Key.
4. Add it to `MASTER LIST DJ VIDEO` and `MASTER MIXED IN KEY PROCESSED` with
   right-click → Add to Playlist, not by dragging several tracks (Music repeats
   each dragged track).

Don't import it yourself unless asked.

### Step 6: Clean up
Once the user says it's imported, check the new track in Music (its file is in
the Music folder, not on the Desktop; it appears once in each playlist). Then
offer to move the export and the built file on the Desktop to the Trash (Music
made its own copy): `mv FILE ~/.Trash/`, after checking that no file of the
same name is already there.
