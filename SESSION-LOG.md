# Session Log

## Recent Sessions

### 2026-12-27 — Session close

<!-- gtd-session: 603f14df-016f-4362-846c-c918973d87d8 -->

**Outcomes:**
- New DJ video Alok & VIZE ft. Alida - Love Again (DawidDJ Remix) (Video), built from a VirtualDJ mix export: the export's picture re-encoded at CRF 23 (187 MB to 59 MB) and the original remix's audio as AAC 256k from Apple's encoder, in place of VirtualDJ's re-encode (which carried its -4 dB gain). Sync checked against the export: exact under ffmpeg, 3 ms under AVFoundation.
- Owner imported it, tagged it with Mixed In Key (12A, 128 BPM, Energy 6) and added it to MASTER LIST DJ VIDEO and MASTER MIXED IN KEY PROCESSED (once each). Year 2021 and genre EDM, House, Techno came from the file's tags; coverage_audit shows no gap for it.
- PROJECT-LOCAL-CONTEXT.md, Media Processing (ffmpeg): recipe and constraints for putting the original audio back on a VirtualDJ video-mix export.

**Decisions:**
- VirtualDJ-export audio swaps end as .mp4 with AAC 256k (aac_at, constrained VBR). Apple plays an MP3 stream-copied into .mp4 silent; .mov keeps the MP3 untouched but Mixed In Key won't open it and the library holds none; ALAC added 24 MB for a YouTube-sourced MP3. Video at CRF 23 (VMAF 93.3 against the export).

**Unresolved:**
- Mixed In Key rated the new video Energy 6 and the MP3 Energy 7 for the same music (the video's audio is 4 dB quieter); left as rated unless the owner aligns them by hand.

**Possible next-session objectives:**
- Check We Are the World 25's start and end keys and write its comment start first (c5eac2b7) (recommended)
- If VirtualDJ-export audio swaps recur, script the recipe (offset detection, frame shift, AAC encode, checks)
