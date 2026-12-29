# VDJ video: put the original audio back on a VirtualDJ video-mix export

A music video often exists only for the radio edit, while the track worth
playing is the extended version or a remix, available as audio only. The video
is made in VirtualDJ: the audio track plays on one deck, **untouched** (no loop,
jump, scratch, tempo or pitch change), and the music video plays on the other,
cue-jumped or looped to follow the longer track. VirtualDJ then exports the mix
as an mp4.

That export's picture is fine, but its audio is a second-generation re-encode
of the track with VirtualDJ's gain applied (AAC 256k, -4 dB on the first one).
`vdj_swap.py` keeps the export's picture and puts the original track's audio
back, lined up to the sample.

```bash
venv/bin/python3 vdj-video/vdj_swap.py ~/Desktop/Untitled.mp4 --track-id 59422 --analyse  # report + plan
venv/bin/python3 vdj-video/vdj_swap.py ~/Desktop/Untitled.mp4 --track-id 59422            # build + check
venv/bin/python3 vdj-video/vdj_swap.py EXPORT --source FILE --title "Song (Remix) (Video)" --artist "…"
```

`--track-id` is the audio track's Music database ID: the file and the tags
(title, artist, genre, year) come from Music, and the title gets " (Video)"
appended. `/vdj-swap` walks through the whole job, from finding the track to
moving the export to the Trash. Other options: `--title` / `--artist` /
`--genre` / `--year` override the tags, `--end auto|export|source`, `--crf N`
(default 23), `--encode-audio` (re-encode an AAC source anyway), `-o DIR`
(default: the export's folder). The output is `Artist - Title.mp4`; an existing
file is never overwritten.

## How it works

**Alignment.** The export's audio is cross-correlated with the source, first as
a whole, then in 10 s windows every 15 s across the export. Every window must
give the same offset (they agreed to 0.0 ms on every test). VirtualDJ starts
recording at the first sound (`recordWaitForSound`), so the export begins a
little way into the track: +73 ms on the first one.

Because every cue jump and loop on the video deck is baked into the export's
picture, the picture's relation to the music is whatever it was in VirtualDJ.
The swap moves the picture as a whole and never inside, so a lip-synced mix
stays exactly as synced.

**What stops a run** (exit code 2, nothing written):

| On the audio deck | What the windows show | Message |
|---|---|---|
| Tempo or pitch changed | No window lines up | "does not line up ... tempo or pitch was changed" (also: wrong track) |
| Loop, jump or scratch | Some windows line up elsewhere in the track | "the offset changes during the export", with times |
| Nothing (wrong source) | No window lines up | "does not line up with this source" |

**What only warns:** windows that match nowhere while the rest line up mean
effects (EQ, filter, echo) or the video deck's own sound in the mix; the
original audio replaces them. A level that moved by more than 1.5 dB means the
fader or EQ was used; the original plays at its own level.

**Timeline.** The picture is delayed by whole frames, holding the first frame
(at most 0.5 s), or its first frames are dropped when the export started before
the music. When the audio is re-encoded, the sub-frame remainder is trimmed
from or padded onto it, so sync is exact. An export that starts more than 0.5 s
into the track is not held: the source's start is trimmed instead, and the
report gives that part's level.

**Audio.**
- **AAC source** (`.m4a`: Matched, Purchased, AAC): stream-copied, no
  re-encode. The verification checks the packets are bit-identical. The
  sub-frame remainder stays as a sync error of at most half a frame (17 ms at
  30 fps), below what anyone perceives.
- **Anything else** (MP3, ALAC, WAV): AAC 256k from Apple's encoder (`aac_at`,
  constrained VBR). Loud masters decode above full scale (+3.16 dBFS on the
  first one), and `aac_at` takes 16-bit input only, so the level is lowered
  until the peak sits at -1 dBFS, then dithered to 16 bits.
- Why always `.mp4` with AAC: Apple (AVFoundation: Music, QuickTime) ignores an
  MP3 track stream-copied into `.mp4`, so it plays silent. A `.mov` holds the
  MP3 untouched and VirtualDJ plays it, but Mixed In Key won't open `.mov` and
  the library holds none. ALAC in `.mp4` works but added 24 MB for a
  YouTube-sourced MP3.

**Ending.** By default the output ends where the source ends, holding the
export's last frame, when the source only fades out past the export: its
loudest second is at least 20 dB under the track's median level. If the source
is still playing when the export stops, the output ends with the export, with
a 50 ms fade when the audio is re-encoded. An export that runs past the source
is cut at the audio's end. `--end export` or `--end source` overrides.

**Video.** libx264 `-preset slow -crf 23`, at the export's resolution and frame
rate. CRF 23 came from a trial against the first export (VMAF against the
export: 95.3 / 94.1 / 93.3 / 92.4 at CRF 20 / 22 / 23 / 24); 187 MB became
59 MB.

**Checks after the build** (exit code 1 if any fails):
- audio: AAC packets identical to the source's, or the re-encode matches the
  source sample for sample (correlation >= 0.999) without clipping
- sync: the output's audio against the export's, less the picture shift, within
  half a frame (exact when re-encoded)
- picture: the output's frames match the export's at the planned shift, better
  than one frame either side
- macOS: `avcheck.swift` (AVFoundation) sees both tracks as playable and
  decodes the whole audio track

## VirtualDJ settings

Recording settings live in VirtualDJ's Settings, Options tab, under "record"
(change them there; no script edits VirtualDJ's files). As found on
2026-12-27: `recordVideoResolution` 1280x720 (the default; 1920x1080 is
possible), `recordVideoFps` 30, `recordFormat` mp4, `recordQuality` high,
`recordWaitForSound` yes, recording to `~/Desktop/Untitled.mp4`.

## Validated (2026-12-27)

- Alok & VIZE ft. Alida "Love Again (DawidDJ Remix)": real export, MP3 160k
  source. +73 ms (2 frames held, 6.3 ms trimmed), quiet 5.4 s tail kept, gain
  -4.2 dB; 59 MB; sync 0.0 ms; macOS plays it.
- Synthetic exports from an AAC track (Adele "Rolling In The Deep") over a
  looped music video: +120 ms and cut mid-song (copy, 4 frames held, ends with
  the export, 13 ms sync error); -400 ms (copy, 12 frames dropped); another
  song mixed in for 20 s (warned, built); +2 s (re-encoded, 2 s trimmed).
  Refused as designed: tempo +0.3%, a 10 s jump at 1:00, the wrong source.

## Files

- `vdj_swap.py` - analysis, plan, build, checks
- `avcheck.swift` - AVFoundation playability check (run with `swift`)
- `../.claude/commands/vdj-swap.md` - the `/vdj-swap` procedure
