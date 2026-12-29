# Session Log

## Recent Sessions

### 2026-12-28 — Session close

<!-- gtd-session: 60ed8182-6651-4b96-9a88-6efe886736ec -->

**Outcomes:**
- New area VDJ video: `vdj-video/vdj_swap.py` (alignment, plan, build, checks), `vdj-video/avcheck.swift` (AVFoundation playability check) and the `/vdj-swap` command, documented in `vdj-video/README.md`. It keeps a VirtualDJ mix export's picture and puts the original audio track back.
- Validated on the Love Again (DawidDJ Remix) export (same result as the hand-made file: +73 ms, 59 MB, sync 0.0 ms, macOS plays it) and on synthetic exports from an AAC track: copy with held frames, dropped frames, 2 s trim, another song leaking in (warned). Tempo +0.3%, a 10 s jump and the wrong source were refused.
- Testing caught and fixed two bugs: a jump on the audio deck was accepted as 'effects', and the copy-mode packet check misread ffmpeg's framemd5 lines.
- PLANNING.md gains the VDJ video area; PROJECT-LOCAL-CONTEXT.md's long recipe from the previous close became a pointer to the README; README.md lists the sixth workflow.

**Decisions:**
- The audio deck stays untouched in these mixes (no loop, jump, scratch, tempo or pitch change), so the script refuses rather than rebuilds when the offset is not constant. No rebuilding of looped audio in v1.
- AAC sources are stream-copied and the picture shifted by whole frames (sync error at most half a frame); MP3 and other formats become AAC 256k (aac_at), aligned exactly, with gain lowered to a -1 dBFS peak when the master would clip. Output is always .mp4 with AAC.
- The output ends with the export unless the source continues only as a quiet fade, which is kept over the held last frame; --end overrides. Video is libx264 CRF 23 at the export's resolution.
- The tool stops at a checked file; the owner plays it in VirtualDJ, imports it, tags it in Mixed In Key and adds it to the playlists.

**Unresolved:**
- VirtualDJ records at 1280x720 (recordVideoResolution default); 1920x1080 is available in Settings → Options if the owner wants full-HD exports. Not changed: VirtualDJ's files are never edited by scripts.

**Possible next-session objectives:**
- Check We Are the World 25's start and end keys on the keyboard and write its comment (the Now task) (recommended)
- Use /vdj-swap on the next VirtualDJ video-mix export
