#!/usr/bin/env python3
"""Put the original audio back on a VirtualDJ video-mix export.

The owner plays an extended or remix audio track on one VirtualDJ deck, untouched,
and cue-jumps or loops a shorter music video on the other, then exports the mix as
an mp4. The export's picture is what we keep. Its audio is a re-encode of the
track with VirtualDJ's gain applied, so it is replaced by the original track.

Alignment. VirtualDJ starts recording at the first sound (recordWaitForSound), so
the export begins a little way into the track. The offset is measured by
cross-correlating the export's audio with the source in 10 s windows across the
whole export, and must be the same everywhere. A drifting offset (tempo or pitch
changed) or a jumping one (loop, jump, scratch) stops the run: the original audio
cannot line up with that picture. Every cue jump and loop on the video deck is
already baked into the export's picture, so a lip-synced mix stays exactly as
synced as it was in VirtualDJ.

Output timeline. The picture is delayed by whole frames (the first frame held) or
its first frames are dropped. The sub-frame remainder is trimmed from (or padded
onto) the audio when the audio is re-encoded; an AAC source is copied untouched,
so the remainder stays as a sync error of at most half a frame (17 ms at 30 fps).

Audio. An AAC source (.m4a: Matched, Purchased, AAC) is stream-copied: no
re-encode. Anything else (MP3, ALAC, WAV...) becomes AAC 256k from Apple's
encoder: Apple plays an MP3 track inside .mp4 silent, and Mixed In Key won't open
.mov, so the result is always .mp4 with AAC. Loud masters decode above full scale,
so the level is lowered until the peak sits at -1 dBFS before the 16-bit
conversion the encoder needs.

Ending. The output ends where the source ends, holding the export's last frame,
when the source only fades out past the export; if the source is still playing
when the export stops, the output ends with the export (--end overrides).

Video is re-encoded with libx264 -preset slow -crf 23 at the export's resolution.
Title, artist, genre and year are written as tags; Music reads them on import.

Usage:
    venv/bin/python3 vdj-video/vdj_swap.py EXPORT --track-id ID --analyse   # report + plan only
    venv/bin/python3 vdj-video/vdj_swap.py EXPORT --track-id ID             # build + verify
    venv/bin/python3 vdj-video/vdj_swap.py EXPORT --source FILE --title "Song (Remix) (Video)"
Options: --title/--artist/--genre/--year override the tags, --end auto|export|source,
--crf N, --encode-audio (re-encode an AAC source anyway), -o DIR (default: the
export's folder).
"""

import argparse
import json
import re
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
AVCHECK = HERE / "avcheck.swift"

SR = 8000              # analysis sample rate (Hz), mono
WIN = 10.0             # analysis window (s)
STEP = 15.0            # window spacing (s)
SEARCH = 0.25          # each window searched within +-SEARCH of the global offset (s)
SILENT_DB = -45.0      # windows quieter than this (RMS dBFS) are not used
MIN_CORR = 0.85        # below this a window holds effects or other audio
OFFSET_TOL = 0.002     # all window offsets must agree within this (s)
GAIN_SPREAD_DB = 1.5   # a wider spread means the level moved during the mix
MAX_HOLD = 0.5         # hold the first frame at most this long (s); trim the source beyond it
QUIET_TAIL_DB = 20.0   # a tail this far under the track's median level is a fade-out
PEAK_TARGET_DB = -1.0  # re-encoded audio peaks here at most
AAC_BITRATE = "256k"
CRF = 23


class Refused(Exception):
    """The export cannot take the original audio; the message says why."""


# ---------------------------------------------------------------- media helpers

def run(cmd, **kw):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, **kw)


def probe(path):
    out = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format",
               "-show_streams", str(path)]).stdout
    return json.loads(out)


def stream(info, kind):
    for s in info["streams"]:
        if s.get("codec_type") == kind and not s.get("disposition", {}).get("attached_pic"):
            return s
    return None


def decode(path, rate=SR, channels=1):
    """Whole first audio stream as float32 (gapless trims applied by ffmpeg)."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(path), "-map", "0:a:0",
                          "-ac", str(channels), "-ar", str(rate), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.float32)
    return x.reshape(-1, channels) if channels > 1 else x


def peak_db(path):
    err = run(["ffmpeg", "-hide_banner", "-nostdin", "-i", str(path), "-map", "0:a:0", "-af",
               "astats=measure_perchannel=none:measure_overall=Peak_level", "-f", "null", "-"]).stderr
    found = re.findall(r"Peak level dB:\s*(-?[\d.]+|-inf)", err)
    return float(found[-1]) if found and found[-1] != "-inf" else -120.0


def db(x):
    return 20 * np.log10(max(float(x), 1e-10))


def rms(x):
    return float(np.sqrt(np.mean(np.square(x, dtype=np.float64)))) if len(x) else 0.0


def clock(t):
    sign = "-" if t < 0 else ""
    t = abs(t)
    return f"{sign}{int(t // 60)}:{t % 60:04.1f}"


def nextpow2(n):
    return 1 << int(np.ceil(np.log2(max(n, 2))))


def parabolic(c, i):
    """Sub-sample position of the peak at index i."""
    if 0 < i < len(c) - 1:
        den = c[i - 1] - 2 * c[i] + c[i + 1]
        if den != 0:
            return i + 0.5 * (c[i - 1] - c[i + 1]) / den
    return float(i)


# ------------------------------------------------------------------- alignment

def global_offset(src, ex):
    """Source time (s) at export t=0, from the whole-signal cross-correlation."""
    n = nextpow2(len(src) + len(ex))
    c = np.fft.irfft(np.fft.rfft(src, n) * np.conj(np.fft.rfft(ex, n)), n)
    lags = np.concatenate([np.arange(0, len(src)), np.arange(-(len(ex) - 1), 0)])
    vals = np.concatenate([c[:len(src)], c[n - (len(ex) - 1):]])
    return lags[int(np.argmax(vals))] / SR


def window_offset(src, ex, t, guess):
    """Offset, correlation and gain of the export window starting at t (s)."""
    w = ex[int(t * SR):int((t + WIN) * SR)]
    s0 = int(round((t + guess - SEARCH) * SR))
    seg_len = len(w) + int(2 * SEARCH * SR)
    if s0 < 0 or s0 + seg_len > len(src):
        return None                              # window reaches outside the source
    seg = src[s0:s0 + seg_len]
    n = nextpow2(len(seg) + len(w))
    c = np.fft.irfft(np.fft.rfft(seg, n) * np.conj(np.fft.rfft(w, n)), n)[:seg_len - len(w) + 1]
    energy = np.cumsum(np.concatenate([[0.0], np.square(seg, dtype=np.float64)]))
    local = np.sqrt(energy[len(w):] - energy[:-len(w)])[:len(c)]
    norm = c / (local * np.linalg.norm(w) + 1e-12)
    i = int(np.argmax(norm))
    lag = parabolic(c, i)
    start = int(round(lag))
    gain = db(rms(w)) - db(rms(seg[start:start + len(w)]))
    return {"t": t, "offset": (s0 + lag) / SR - t, "corr": float(norm[i]), "gain": gain}


def window_anywhere(src, ex, t, src_fft, n):
    """Best match of the export window at t anywhere in the source: (offset, corr)."""
    w = ex[int(t * SR):int((t + WIN) * SR)]
    c = np.fft.irfft(src_fft * np.conj(np.fft.rfft(w, n)), n)[:len(src) - len(w) + 1]
    energy = np.cumsum(np.concatenate([[0.0], np.square(src, dtype=np.float64)]))
    local = np.sqrt(np.maximum(energy[len(w):] - energy[:-len(w)], 0))[:len(c)]
    norm = c / (local * np.linalg.norm(w) + 1e-12)
    i = int(np.argmax(norm))
    return i / SR - t, float(norm[i])


def analyse(export, source, ex_info, src_info):
    ex_a, src_a = decode(export), decode(source)
    if len(ex_a) < 3 * WIN * SR:
        raise Refused("the export is shorter than 30 s")
    guess = global_offset(src_a, ex_a)
    dur = len(ex_a) / SR
    starts = list(np.arange(0.0, dur - WIN, STEP))
    if dur - WIN - starts[-1] > WIN / 2:
        starts.append(dur - WIN)
    windows = []
    for t in starts:
        if db(rms(ex_a[int(t * SR):int((t + WIN) * SR)])) < SILENT_DB:
            continue
        w = window_offset(src_a, ex_a, t, guess)
        if w:
            windows.append(w)
    good = [w for w in windows if w["corr"] >= MIN_CORR]
    if len(good) < max(3, len(windows) / 2):
        raise Refused(f"the export's audio does not line up with this source ({len(good)} of "
                      f"{len(windows)} windows match): wrong track or another version, or the "
                      f"audio deck's tempo or pitch was changed")

    offsets = np.array([w["offset"] for w in good])
    times = np.array([w["t"] for w in good])
    offset = float(np.median(offsets))
    if offsets.max() - offsets.min() > OFFSET_TOL:
        slope, icept = np.polyfit(times, offsets, 1)
        resid = np.abs(offsets - (slope * times + icept)).max()
        if resid <= OFFSET_TOL:
            raise Refused(f"the offset drifts from {offsets[0] * 1000:+.0f} ms to "
                          f"{offsets[-1] * 1000:+.0f} ms: the audio deck's tempo or pitch was "
                          f"changed ({slope * 100:+.3f}% speed); the original audio cannot line up")
        steps = [f"{clock(w['t'])} {w['offset'] * 1000:+.0f} ms" for w in good]
        raise Refused("the offset changes during the export (loop, jump or scratch on the audio "
                      "deck): " + ", ".join(steps))

    # a window that misses here but matches elsewhere in the source means a jump or loop
    bad = [w for w in windows if w["corr"] < MIN_CORR]
    if bad:
        n = nextpow2(len(src_a) + int(WIN * SR))
        src_fft = np.fft.rfft(src_a, n)
        moved = []
        for w in bad:
            off, corr = window_anywhere(src_a, ex_a, w["t"], src_fft, n)
            if corr >= MIN_CORR:
                moved.append(f"{clock(w['t'])} at source {clock(w['t'] + off)} ({off - offset:+.2f} s)")
        if moved:
            raise Refused("the offset changes during the export (loop, jump or scratch on the audio "
                          f"deck): most of it is at {offset:+.3f} s, but " + ", ".join(moved))
    gains = np.array([w["gain"] for w in good])
    warnings = []
    if bad:
        warnings.append("effects or other audio in the export at " + ", ".join(
            f"{clock(w['t'])}-{clock(w['t'] + WIN)} (match {w['corr']:.2f})" for w in bad)
            + ": the original audio replaces them")
    if gains.max() - gains.min() > GAIN_SPREAD_DB:
        warnings.append(f"the level moved during the mix ({gains.min():+.1f} to {gains.max():+.1f} dB:"
                        " fader or EQ); the original plays at its own level")

    # source loudness, second by second, for the head and the tail
    sec = np.array([db(rms(src_a[i:i + SR])) for i in range(0, len(src_a), SR)])
    track_level = float(np.median(sec[sec > SILENT_DB])) if (sec > SILENT_DB).any() else -60.0
    src_dur = len(src_a) / SR

    def level(a, b):                              # loudest second of the source in [a, b)
        part = sec[max(0, int(a)):max(0, int(np.ceil(b)))]
        return float(part.max()) if len(part) else -120.0

    return {
        "offset": offset, "spread": float(offsets.max() - offsets.min()),
        "windows": len(windows), "good": len(good),
        "corr_min": float(min(w["corr"] for w in good)), "corr_max": float(max(w["corr"] for w in good)),
        "gain": float(np.median(gains)), "warnings": warnings,
        "export_dur": dur, "source_dur": src_dur, "track_level": track_level, "level": level,
    }


# ------------------------------------------------------------------------ plan

def music_track(track_id):
    script = f'''
tell application "Music"
    set t to (first track of library playlist 1 whose database ID is {int(track_id)})
    set loc to location of t
    set vals to {{name of t, artist of t, genre of t, year of t, kind of t}}
end tell
set AppleScript's text item delimiters to tab
return ((vals as text) & tab & (POSIX path of loc))
'''
    try:
        out = run(["osascript", "-e", script]).stdout.rstrip("\n")
    except subprocess.CalledProcessError as e:
        raise Refused(f"track {track_id} not found in Music, or it has no local file "
                      f"(subscription tracks can't be used): {e.stderr.strip()}")
    name, artist, genre, year, kind, path = out.split("\t")
    return {"title": name, "artist": artist, "genre": genre,
            "year": year if year not in ("0", "") else "", "kind": kind, "path": path}


def file_tags(info):
    tags = {k.lower(): v for k, v in info["format"].get("tags", {}).items()}
    return {"title": tags.get("title", ""), "artist": tags.get("artist", ""),
            "genre": tags.get("genre", ""), "year": (tags.get("date", "") or "")[:4]}


def make_plan(a, ex_info, src_info, args, tags, out_dir):
    v = stream(ex_info, "video")
    fps = Fraction(v["r_frame_rate"])
    fd = float(1 / fps)
    nb = int(v.get("nb_frames") or round(float(v["duration"]) * fps))
    s = stream(src_info, "audio")
    copy = s["codec_name"] == "aac" and not args.encode_audio
    off = a["offset"]
    notes = []

    if off > MAX_HOLD:
        k = 0                                    # export starts well into the track: trim the source
        if copy:
            copy = False
            notes.append(f"the export starts {off:.2f} s into the track, more than an AAC copy "
                         f"can skip: re-encoding the audio")
        head = a["level"](0, off)
        notes.append(f"the source's first {off:.2f} s are not in the output (loudest second "
                     f"{head:.0f} dBFS)")
    else:
        k = round(off / fd)                      # hold (k>0) or drop (k<0) whole frames
    rest = off - k * fd                          # remainder: audio trim (>0) or pad (<0)

    video_end = (nb + k) * fd
    audio_end = a["source_dur"] - (0.0 if copy else rest)
    tail = audio_end - video_end
    src_at_export_end = a["export_dur"] + off
    tail_level = a["level"](src_at_export_end, a["source_dur"])
    quiet = tail_level <= a["track_level"] - QUIET_TAIL_DB
    if args.end == "export" or (args.end == "auto" and tail > fd and not quiet):
        end, ending = min(video_end, audio_end), "export"
    else:
        end, ending = audio_end, "source"
    if tail > fd:
        how = "a quiet fade-out" if quiet else "still playing"
        if ending == "source":
            ending_note = (f"the source runs {tail:.2f} s past the export, {how} (loudest second "
                           f"{tail_level:.0f} dBFS, track {a['track_level']:.0f}): kept, last frame held")
        else:
            ending_note = (f"the source runs {tail:.2f} s past the export, {how} (loudest second "
                           f"{tail_level:.0f} dBFS): the output ends with the export")
    elif tail < -fd:
        ending_note = f"the export runs {-tail:.2f} s past the source: the picture is cut at the audio's end"
    else:
        ending_note = "the export and the source end together"
    hold_end = max(0, int(np.ceil((end - video_end) / fd - 1e-6)))

    gain = 0.0
    if not copy:
        p = peak_db(args.source_path)
        gain = min(0.0, round(PEAK_TARGET_DB - p, 1))
        a["source_peak"] = p

    title = args.title or (tags["title"] + " (Video)")
    artist = args.artist or tags["artist"]
    if not title or not artist:
        raise Refused("no title or artist: pass --title and --artist")
    name = f"{artist} - {title}.mp4".replace("/", " ").replace(":", " ")
    return {
        "fps": fps, "fd": fd, "frames": nb, "k": k, "rest": rest, "copy": copy, "gain": gain,
        "end": end, "ending": ending, "ending_note": ending_note, "hold_end": hold_end,
        "cut_audio": end < audio_end - 1e-3, "sample_rate": int(s["sample_rate"]),
        "title": title, "artist": artist, "genre": args.genre or tags["genre"],
        "year": args.year or tags["year"], "out": out_dir / name, "notes": notes,
        "width": v["width"], "height": v["height"],
    }


def describe(export, source, ex_info, src_info, a, p):
    v, ea, s = stream(ex_info, "video"), stream(ex_info, "audio"), stream(src_info, "audio")
    kbps = lambda st: f"{int(st['bit_rate']) // 1000} kb/s " if st.get("bit_rate") else ""
    print(f"Export   {export.name}: {v['width']}x{v['height']} {float(p['fps']):g} fps "
          f"{v['codec_name']}, {a['export_dur']:.2f} s; audio {ea['codec_name']} {kbps(ea)}")
    print(f"Source   {source.name}: {s['codec_name']} {kbps(s)}{int(s['sample_rate']) / 1000:g} kHz, "
          f"{a['source_dur']:.2f} s" + (f", peak {a['source_peak']:+.2f} dBFS" if "source_peak" in a else ""))
    print(f"\nAligned  export 0:00 = source {a['offset']:+.4f} s, the same in all {a['good']} "
          f"windows (spread {a['spread'] * 1000:.1f} ms)")
    print(f"Match    correlation {a['corr_min']:.2f}-{a['corr_max']:.2f}; VirtualDJ gain "
          f"{a['gain']:+.1f} dB")
    for w in a["warnings"]:
        print(f"WARNING  {w}")
    print(f"Ending   {p['ending_note']}")
    for n in p["notes"]:
        print(f"Note     {n}")
    k, fd = p["k"], p["fd"]
    vid = []
    if k > 0:
        vid.append(f"hold the first frame {k} frames ({k * fd * 1000:.0f} ms)")
    elif k < 0:
        vid.append(f"drop the first {-k} frames ({-k * fd * 1000:.0f} ms)")
    if p["hold_end"]:
        vid.append(f"hold the last frame {p['hold_end']} frames")
    vid.append(f"x264 CRF {p['crf']}, {p['width']}x{p['height']}")
    print("\nPlan     video: " + "; ".join(vid))
    if p["copy"]:
        aud = (f"audio: AAC copied untouched; sync error {p['rest'] * 1000:+.1f} ms "
               f"(under half a frame)")
    else:
        aud = f"audio: {s['codec_name']} -> AAC {AAC_BITRATE} (Apple encoder)"
        if abs(p["rest"]) * p["sample_rate"] >= 1:
            amount = abs(p["rest"])
            amount = f"{amount:.2f} s" if amount >= 1 else f"{amount * 1000:.1f} ms"
            aud += f", trim {amount}" if p["rest"] > 0 else f", pad {amount} of silence"
        aud += f", gain {p['gain']:+.1f} dB" if p["gain"] < 0 else ", no gain change"
    print(f"         {aud}")
    print(f"         length {clock(p['end'])} (ends with the {p['ending']})")
    print(f"Tags     {p['artist']} - {p['title']} | {p['genre'] or '(no genre)'} | {p['year'] or '(no year)'}")
    print(f"Output   {p['out']}")


# ----------------------------------------------------------------------- build

def build(export, source, p, crf):
    vf = []
    if p["k"] > 0 or p["hold_end"]:
        parts = []
        if p["k"] > 0:
            parts.append(f"start={p['k']}:start_mode=clone")
        if p["hold_end"]:
            parts.append(f"stop={p['hold_end']}:stop_mode=clone")
        vf.append("tpad=" + ":".join(parts))
    if p["k"] < 0:
        vf.insert(0, f"trim=start_frame={-p['k']},setpts=PTS-STARTPTS")
    cmd = ["ffmpeg", "-hide_banner", "-v", "error", "-stats", "-nostdin", "-n",
           "-i", str(export), "-i", str(source), "-map", "0:v:0", "-map", "1:a:0"]
    if vf:
        cmd += ["-vf", ",".join(vf)]
    cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", str(crf), "-pix_fmt", "yuv420p"]
    if p["copy"]:
        cmd += ["-c:a", "copy"]
    else:
        af = []
        shift = int(round(p["rest"] * p["sample_rate"]))
        if shift > 0:
            af.append(f"atrim=start_sample={shift}")
        elif shift < 0:
            af.append(f"adelay=delays={-shift}S:all=1")
        af.append("asetpts=PTS-STARTPTS")
        if p["gain"] < 0:
            af.append(f"volume={p['gain']}dB")
        if p["cut_audio"]:
            af.append(f"afade=t=out:st={p['end'] - 0.05:.3f}:d=0.05")
        af.append("aresample=out_sample_fmt=s16:dither_method=triangular")
        cmd += ["-af", ",".join(af), "-c:a", "aac_at", "-aac_at_mode", "cvbr", "-b:a", AAC_BITRATE]
    cmd += ["-t", f"{p['end']:.4f}", "-map_metadata", "-1",
            "-metadata", f"title={p['title']}", "-metadata", f"artist={p['artist']}"]
    if p["genre"]:
        cmd += ["-metadata", f"genre={p['genre']}"]
    if p["year"]:
        cmd += ["-metadata", f"date={p['year']}"]
    partial = p["out"].with_name(p["out"].stem + " (partial).mp4")
    cmd += ["-movflags", "+faststart", str(partial)]
    subprocess.run(cmd, check=True)
    partial.rename(p["out"])


# ---------------------------------------------------------------------- verify

def packet_hashes(path):
    out = run(["ffmpeg", "-v", "error", "-nostdin", "-ignore_editlist", "1", "-i", str(path),
               "-map", "0:a:0", "-c", "copy", "-f", "framemd5", "-"]).stdout
    # columns: stream, dts, pts, duration, size, hash[, side data]
    return [line.split(",")[5].strip() for line in out.splitlines() if line and not line.startswith("#")]


def video_psnr(out, export, shift, start, n=300):
    graph = (f"[0:v]trim=start_frame={start + shift}:end_frame={start + shift + n},setpts=PTS-STARTPTS[a];"
             f"[1:v]trim=start_frame={start}:end_frame={start + n},setpts=PTS-STARTPTS[b];[a][b]psnr")
    err = run(["ffmpeg", "-hide_banner", "-nostdin", "-i", str(out), "-i", str(export),
               "-lavfi", graph, "-f", "null", "-"]).stderr
    m = re.findall(r"average:([\d.]+|inf)", err)
    return float(m[-1]) if m and m[-1] != "inf" else 99.0


def verify(export, source, p, a):
    out = p["out"]
    problems, lines = [], []
    info = probe(out)
    v, s = stream(info, "video"), stream(info, "audio")
    if not v or v["codec_name"] != "h264" or not s or s["codec_name"] != "aac":
        problems.append("expected H.264 video and AAC audio")

    # audio content
    if p["copy"]:
        src_h, out_h = packet_hashes(source), packet_hashes(out)
        whole = p["cut_audio"] or len(out_h) >= len(src_h) - 1
        if out_h and out_h == src_h[:len(out_h)] and whole:
            lines.append(f"audio    {len(out_h)} of {len(src_h)} AAC packets, bit-identical to the source")
        else:
            problems.append("audio packets differ from the source's")
    else:
        rate = p["sample_rate"]
        ref = decode(source, rate, 2) * np.float32(10 ** (p["gain"] / 20))
        got = decode(out, rate, 2)
        shift = int(round(p["rest"] * rate))
        ref = ref[shift:] if shift >= 0 else np.concatenate([np.zeros((-shift, 2), np.float32), ref])
        n = min(len(ref), len(got)) - int(0.06 * rate)   # leave out the final click guard
        r64, g64 = ref[:n].ravel().astype(np.float64), got[:n].ravel().astype(np.float64)
        c = float(np.dot(r64, g64) / np.sqrt(np.dot(r64, r64) * np.dot(g64, g64)))
        pk = db(np.abs(got).max())
        lines.append(f"audio    matches the source sample for sample (correlation {c:.5f}); peak {pk:+.2f} dBFS")
        if c < 0.999:
            problems.append(f"re-encoded audio doesn't match the source (correlation {c:.4f})")
        if pk > 0:
            problems.append("re-encoded audio clips")

    # sync: the output's audio against the export's, and the picture against the export's
    ex_a, out_a = decode(export), decode(out)
    offs = [w for w in (window_offset(out_a, ex_a, t, p["k"] * p["fd"] + (p["rest"] if p["copy"] else 0))
                        for t in np.arange(0.0, a["export_dur"] - WIN, 3 * STEP)) if w and w["corr"] >= MIN_CORR]
    if offs:
        lag = float(np.median([w["offset"] for w in offs]))
        err = (lag - p["k"] * p["fd"]) * 1000
        lines.append(f"sync     audio vs picture {err:+.1f} ms (ffmpeg's decoders)")
        if abs(err) > p["fd"] * 500 + 1:
            problems.append(f"sync off by {err:.1f} ms")
    else:
        problems.append("could not measure sync")
    mid = p["frames"] // 2
    scores = {d: video_psnr(out, export, p["k"] + d, mid) for d in (-1, 0, 1)}
    lines.append(f"picture  matches the export shifted {p['k']} frames (PSNR {scores[0]:.1f} dB; "
                 f"{scores[-1]:.1f} / {scores[1]:.1f} one frame either side)")
    if scores[0] < 30 or scores[0] < max(scores[-1], scores[1]) - 0.5:
        problems.append("picture isn't where the plan put it")

    # Apple's stack: Music, QuickTime
    try:
        r = json.loads(run(["swift", str(AVCHECK), str(out)], timeout=300).stdout)
        kinds = {t["type"]: t for t in r.get("tracks", [])}
        ok = (r.get("playable") and "vide" in kinds and "soun" in kinds
              and all(t["playable"] for t in kinds.values()) and r.get("audio_decode_ok")
              and abs(r.get("audio_decoded_seconds", 0) - kinds["soun"]["duration"]) < 0.1)
        lines.append(f"macOS    {'plays both tracks; audio decodes in full' if ok else 'PROBLEM: ' + json.dumps(r)}"
                     f" ({r.get('audio_decoded_seconds', 0):.2f} s)")
        if not ok:
            problems.append("AVFoundation can't play it in full")
    except (subprocess.SubprocessError, json.JSONDecodeError, KeyError) as e:
        problems.append(f"AVFoundation check failed: {e}")

    size = out.stat().st_size / 1e6
    lines.append(f"length   {float(info['format']['duration']):.2f} s, {size:.1f} MB "
                 f"(export {export.stat().st_size / 1e6:.1f} MB)")
    return lines, problems


# ------------------------------------------------------------------------ main

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("export", type=Path, help="the VirtualDJ export (.mp4)")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--track-id", type=int, help="the source track's Music database ID (file + tags)")
    src.add_argument("--source", type=Path, help="the source audio file (tags read from it)")
    ap.add_argument("--analyse", action="store_true", help="report and plan only; write nothing")
    ap.add_argument("--title")
    ap.add_argument("--artist")
    ap.add_argument("--genre")
    ap.add_argument("--year")
    ap.add_argument("--end", choices=["auto", "export", "source"], default="auto")
    ap.add_argument("--crf", type=int, default=CRF)
    ap.add_argument("--encode-audio", action="store_true", help="re-encode an AAC source anyway")
    ap.add_argument("-o", "--out-dir", type=Path)
    args = ap.parse_args()

    export = args.export.expanduser().resolve()
    try:
        if args.track_id:
            tags = music_track(args.track_id)
            if "video" in tags["kind"].lower():
                raise Refused(f"track {args.track_id} is a video ({tags['kind']}); pick the audio track")
            source = Path(tags["path"])
        else:
            source = args.source.expanduser().resolve()
            tags = None
        if source.suffix.lower() == ".m4p":
            raise Refused("protected (.m4p) tracks can't be used")
        args.source_path = source
        ex_info, src_info = probe(export), probe(source)
        if not stream(ex_info, "video") or not stream(ex_info, "audio"):
            raise Refused("the export needs a video and an audio stream")
        if not stream(src_info, "audio"):
            raise Refused("the source has no audio stream")
        tags = tags or file_tags(src_info)
        out_dir = (args.out_dir or export.parent).expanduser().resolve()
        a = analyse(export, source, ex_info, src_info)
        p = make_plan(a, ex_info, src_info, args, tags, out_dir)
        p["crf"] = args.crf
        describe(export, source, ex_info, src_info, a, p)
        if p["out"].exists():
            raise Refused(f"{p['out']} already exists")
    except Refused as e:
        print(f"\nREFUSED  {e}")
        return 2
    if args.analyse:
        return 0

    print("\nBuilding...")
    build(export, source, p, args.crf)
    lines, problems = verify(export, source, p, a)
    print("\nChecks")
    for line in lines:
        print(f"  {line}")
    if problems:
        print("\nPROBLEMS\n  " + "\n  ".join(problems))
        return 1
    print(f"\nDone     {p['out']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
