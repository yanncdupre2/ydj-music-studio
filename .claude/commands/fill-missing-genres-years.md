Fill in missing genre and year metadata for tracks in the Apple Music library.

## Workflow

You are working in the `ydj-music-studio` project. The library management scripts live in `library-management/`.

### Step 1: Research automated sources (ONE command)
Run `research_tracks.py` reading directly from the smart playlist "Genre or Year Blank":
```bash
cd /Users/fydupre/Projects/ydj-music-studio/library-management && ../venv/bin/python3 research_tracks.py --playlist "Genre or Year Blank" --output /tmp/recommendations.json
```
This queries Source A (duplicates in Apple Music) and Source D (MusicBrainz) for every track.

### Step 2: Fill in Source B + Source C
Read `/tmp/recommendations.json`. For each track where source_b and source_c are empty:
- **Source B (LLM knowledge):** Use your own knowledge to fill in `source_b.year` and `source_b.genre` (use a genre string like "pop", "rock", "french pop", "edm", etc.)
- **Source C (Web search):** Do a web search for "{artist} {title} genre year" and fill in `source_c.year` and `source_c.genre`

After filling in all sources, recompute the `consensus` field for each track using `determine_consensus()` logic:
- Year: most common year across sources
- Genre: map all source genres through `map_genre_to_ydj()`, pick the most common as primary, second-most as alternate
- Confidence: high (3+ agree), medium (2 agree), low (1 or none)

Write the updated JSON back to `/tmp/recommendations.json`.

### Step 3: Interactive tagging (requires real terminal)
The tagger needs interactive keypress input, so open it in a **new Terminal window**:
```bash
osascript -e 'tell application "Terminal"
    activate
    do script "cd /Users/fydupre/Projects/ydj-music-studio && ./run-tagger.sh"
end tell'
```
Tell the user: a Terminal window has opened. Press 1 (primary genre), 2 (alternate genre), or S (skip) for each track. No additional confirmations needed.

## Important notes
- The 31 valid YDJ genres are in `common/genres.json` — always map to one of those
- Strip "(Video)" / "(Lyric Video)" from titles before web searching
- MusicBrainz rate limit is 1 req/sec (already handled in the script)
- "Genre or Year Blank" does not cover the whole library: on 2026-12-31 it was empty while 1,727 library tracks had no genre, and 16 tracks imported that day were not in it. After an import, write the new tracks to a JSON list of `{"track_id": "<database ID>", "artist": …, "name": …}` and run Step 1 with `--input that.json` in place of `--playlist "Genre or Year Blank"`
- If the playlist is empty and nothing was just imported, inform the user that every track it covers already has genre and year set
