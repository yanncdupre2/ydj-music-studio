# Compilation check

Which songs of a YouTube "Top 100" compilation are already in the Music library,
as a music video, as audio only, or not at all. The compilation's overlays
(rank, title, artist, year) are read with macOS Vision OCR, then matched against
a dump of the library. Output is a CSV to filter in Numbers or Excel.

First used 2026-12-06 on "top 100 edm songs" and "TOP 100 MOST POPULAR SONGS OF
ALL TIME" (200 songs). All read-only: nothing here writes to the library.

## Steps

Use a scratch work folder outside the repo (frames take a few hundred MB):

```bash
cd library-management/compilation_check
WORK=$TMPDIR/compilation-check/edm-streamed

# 1. Frames at 1/s and OCR of each frame (~1 min per 10 min of video)
./ocr_video.sh ~/Movies/YouTube\ Downloads/"100 most streamed edm songs.mp4" "$WORK"

# 2. See where this video puts its overlays, then write a layout for it
python3 show_ocr.py < "$WORK/ocr.jsonl" | less
#    add a layout_<name>() function to parse_ocr.py (copy the closest existing one)
python3 parse_ocr.py "$WORK/ocr.jsonl" <name> "$WORK/parsed.json"

# 3. Fix the list by hand -> "$WORK/songs.json"
#    [{"rank": 1, "artist": "...", "title": "...", "year": "2013", "note": ""}, ...]
#    For ranks the vote got wrong or missed, read the frames on a contact sheet
#    (frame numbers: parse_ocr.py prints each rank's first frame):
python3 contact_sheet.py "$WORK/frames" "$WORK/sheets/check.jpg" 95 137 346
#    Write artists as the library spells them (the video may misspell them) and
#    put the video's spelling in "note".

# 4. Library dump, then the CSV
swiftc -O library_dump.swift -o "$WORK/library_dump" && "$WORK/library_dump" > "$WORK/library.tsv"
python3 match_library.py --library "$WORK/library.tsv" --songs edm="$WORK/songs.json" \
    --out ~/Movies/YouTube\ Downloads/edm-streamed-library-check.csv
```

Read the CSV's "Matched as" column for any match that looks doubtful, and add
hand-checked corrections with `--overrides` (format in `match_library.py`).

## What to expect

- OCR is exact on clean, static overlays. Long or faded titles come out cut or
  garbled; on the EDM video 11 of 100 titles had to be read off contact sheets.
- Videos have their own errors: the popular one showed "65" for two songs and
  misspelled artists ("Bob Sinclair", "Krookers"). Fix those in `songs.json`.
- Mashups, covers and remakes in the library don't count as having the song;
  live, lyrics, visualizer and karaoke videos are reported as such, not as "Yes".
- Artists match loosely (shared credited artist, a spelling slip, one name
  inside the other), titles by exact key, then close or prefix match. A
  different version with the same title (an instrumental, a remix) can still
  count as a match: that is what "Matched as" is for.
