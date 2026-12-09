#!/usr/bin/env python3
"""Rename YouTube-downloaded .mp4 files to a consistent format.

Uses the Apple Music library artist list to disambiguate artist vs. title
when YouTube titles are inconsistently ordered ("Title - Artist" is swapped),
and gives an exactly matched artist the library's spelling ("ERASURE" -> "Erasure")
when the library spells that artist only one way.

Output format:
    Artist - Title (Video).mp4          # for music videos
    Artist - Title (Lyrics Video).mp4   # for lyrics videos
    Artist - Title (Visualizer Video).mp4  # for visualizers ("Official Visual")
    Artist - Title (Live Video).mp4     # for live performances ("(LIVE)")
    Artist - Title [Karaoke].mp4        # for karaoke tracks (square brackets)
    Artist ft. Guest - Title (Remix).mp4  # featuring + remix preserved

A file whose name gives no type ("(Video)", "(Live Video)", "[Karaoke]"...) is
looked at: a moving picture gets " (Video)"; a still picture (a cover over the
audio) has its audio copied to "Artist - Title.m4a" without re-encoding and the
.mp4 moved to the Trash. A name with no artist ("Hey Jude (Remastered 2015)",
from a "- Topic" channel) gets the artist YouTube credits, read from the
sources file /ydj-dl writes while downloading.

Usage:
    python rename_youtube.py                     # dry-run (shows proposed renames)
    python rename_youtube.py --apply             # actually rename files
    python rename_youtube.py --dir /some/path    # use a different folder
    python rename_youtube.py --no-probe          # names only: don't look at the picture
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata

# ---------------------------------------------------------------------------
# Add project root so we can import common modules
# ---------------------------------------------------------------------------
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from common.apple_music import get_all_artists_from_app

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
DEFAULT_DIR = os.path.expanduser("~/Movies/YouTube Downloads")
# Written by /ydj-dl (yt-dlp --print-to-file): one JSON line per download
SOURCES_FILE = os.path.expanduser("~/.config/yt-dlp/ydj-dl-sources.jsonl")
TRASH_DIR = os.path.expanduser("~/.Trash")
# Mean pixel difference (0-1) between sampled frames below which the picture is still
STILL_THRESHOLD = 0.02

# "Official", plus the misspellings uploaders use: "Offical", "Oficial"
OFFICIAL = r'Of{1,2}ici?al'

# Picture-quality words: "Official 4K Video", "Official HD Video", "[Audio HQ]"
QUALITY = r'(?:4K|HD|HQ|UHD|\d{3,4}p)'

# Words that mark a music video: "Official Music Video", "Official 4K Video",
# "Official Video Remastered 4K", "MV" (K-pop), "Performance Clip", "Clip Officiel"
VIDEO_WORDS = (
    rf'(?:(?:{OFFICIAL}\s+)?(?:{QUALITY}\s+)?(?:Music\s+)?(?:Video|MV)'
    rf'(?:\s+Remastered)?(?:\s+{QUALITY})?'
    rf'|(?:{OFFICIAL}\s+)?Performance\s+(?:Clip|Video)'
    r'|Clip\s+Officiel)'
)

# Patterns considered "video" tags — removed from title, replaced with (Video)
VIDEO_TAGS = re.compile(
    r'\s*[\(\[]\s*'
    + VIDEO_WORDS +
    r'\s*[\)\]]',
    re.IGNORECASE,
)

# The same tags without brackets at the end of the title:
# "| Music Video", "... Official MV", "... MV" (bare MV only in capitals)
TRAILING_VIDEO_RE = re.compile(
    rf'(?:\s*\|\s*(?:{OFFICIAL}\s+)?(?:Music\s+)?(?:Video|MV)'
    rf'|\s+{OFFICIAL}\s+(?:Music\s+)?(?:Video|MV)'
    r'|\s+(?-i:MV))\s*$',
    re.IGNORECASE,
)

# Lyrics video patterns — detected before stripping noise tags
LYRICS_WORDS = rf'(?:Lyrics?|(?:{OFFICIAL}\s+)?Lyrics?\s+Video|Paroles)'
LYRICS_VIDEO_TAGS = re.compile(
    r'\s*[\(\[]\s*' + LYRICS_WORDS + r'\s*[\)\]]',
    re.IGNORECASE,
)

# A whole " | "-separated segment that is only a tag ("｜ Official Music Video ｜")
PIPE_VIDEO_SEGMENT = re.compile(VIDEO_WORDS, re.IGNORECASE)
PIPE_LYRICS_SEGMENT = re.compile(LYRICS_WORDS, re.IGNORECASE)
PIPE_NOISE_SEGMENT = re.compile(rf'(?:{OFFICIAL}\s+)?Audio|{QUALITY}', re.IGNORECASE)

# A fan upscale of a music video: "[4K AI Remastered]", "(AI Upscaled 4K)". Only with
# "AI" or a quality word: a bare "(Remastered)" is about the audio and is kept.
UPSCALE_TAGS = re.compile(
    r'\s*[\(\[]\s*(?:'
    rf'(?:{QUALITY}\s+)?AI\s+(?:Remaster(?:ed)?|Upscaled?)(?:\s+{QUALITY})?'
    rf'|{QUALITY}\s+(?:Remaster(?:ed)?|Upscaled?)'
    rf'|(?:Remaster(?:ed)?|Upscaled?)\s+(?:in\s+)?{QUALITY}'
    r')\s*[\)\]]',
    re.IGNORECASE,
)

# Live performances become "(Live Video)", the library's label: "(LIVE)", "(Live Performance)".
# A place or date ("Live at Wembley") is kept as part of the title.
LIVE_TAGS = re.compile(
    rf'\s*[\(\[]\s*(?:{OFFICIAL}\s+)?Live(?:\s+(?:Video|Performance))?\s*[\)\]]',
    re.IGNORECASE,
)

# Record-label credits in square brackets: "[Ultra Records]", "[Ultra Music]", "[Spinnin' Records]"
LABEL_TAGS = re.compile(r"\s*\[(?:[\w'’&.!]+\s+){1,3}(?:Records|Recordings|Music)\]", re.IGNORECASE)

# Visualizers become "(Visualizer Video)", the library's label for them:
# "(Official Visual)", "(Visualizer)", "(Official Visualiser)", "(Visualization Video)"
VISUALIZER_WORDS = rf'(?:{OFFICIAL}\s+)?Visual(?:i[sz](?:er|ation))?(?:\s+Video)?'
VISUALIZER_TAGS = re.compile(r'\s*[\(\[]\s*' + VISUALIZER_WORDS + r'\s*[\)\]]', re.IGNORECASE)
PIPE_VISUALIZER_SEGMENT = re.compile(VISUALIZER_WORDS, re.IGNORECASE)

# Non-Latin name in brackets after a Latin one: "KATSEYE (캣츠아이)"
# (Hangul, kana, CJK ideographs)
CJK_BRACKETS_RE = re.compile(
    r'\s*[\(\[][\sᄀ-ᇿ぀-ヿ㄰-㆏㐀-䶿一-鿿가-힯]+[\)\]]'
)

# Title in double quotes with no " - " separator: KATSEYE "Animal"
QUOTED_TITLE_RE = re.compile(r'^(.+?)\s+"([^"]+)"\s*(.*)$')
# Also catch bare "Lyrics" or "Paroles" as a standalone word (not in parens)
LYRICS_BARE_RE = re.compile(
    r'(?:^|\s)[\-–—]\s*(?:Lyrics|Paroles)(?:\s|$)',
    re.IGNORECASE,
)

# Karaoke indicators anywhere in the filename
KARAOKE_RE = re.compile(r'karaok[eé]', re.IGNORECASE)

# Featuring patterns — both inline and parenthesized
FEAT_PAREN_RE = re.compile(
    r'\s*[\(\[]\s*(?:feat\.?|ft\.?|featuring)\s+(.+?)\s*[\)\]]',
    re.IGNORECASE,
)
# Inline feat runs to the next " - " separator or bracket, not to the end of the
# name: "Alle Farben feat. Graham Candy - She Moves" keeps its title.
FEAT_INLINE_RE = re.compile(
    r'\s+(?:feat\.?|ft\.?|featuring)\s+(.+?)(?=\s+[-–—]{1,2}\s+|\s*[\(\[]|$)',
    re.IGNORECASE,
)

# What may follow a known artist at the start of a credit: "Erasure & X",
# "Erasure x X", "Erasure feat. X". Not "and", "with", "," or "+": titles use them
# too ("Love and Hate", "Hello, Goodbye", "Relax + The Wild Boys").
COLLAB_JOINER_RE = re.compile(
    r'\s*[&×]|\s+(?:x|vs\.?|feat\.?|ft\.?|featuring)\s',
    re.IGNORECASE,
)

# Common "noise" parenthetical tags to strip
NOISE_TAGS = re.compile(
    r'\s*[\(\[]\s*(?:'
    rf'(?:{OFFICIAL}\s+)?(?:{QUALITY}\s+)?Audio(?:\s+{QUALITY})?'
    rf'|{QUALITY}'
    r'|Karaoke\s+Version'
    r'|Karaoke\s+Songs?\s+With\s+Lyrics[^)\]]*'
    r'|Karaoke\s+Instrumental[^)\]]*'
    r'|Karaoke'
    r'|Karaoké'
    r'|from\s+[^)\]]+?'
    r'|album\s+out\s+now'
    r'|Paroles[^)\]]*'
    r'|Création[^)\]]*'
    r')\s*[\)\]]',
    re.IGNORECASE,
)

# Fullwidth unicode characters YouTube uses in filenames
FULLWIDTH_MAP = {
    '\uff1a': ' -',  # ： → " -" (often used as separator)
    '\uff5c': '|',   # ｜
    '\uff02': '"',    # ＂ → '"': can mark the title (QUOTED_TITLE_RE), stripped at the end
    '\u2013': '-',    # –
    '\u2014': '-',    # —
    '\u3010': '[',   # 【 → [
    '\u3011': ']',   # 】 → ]
    '\u29f8': ' + ', # ⧸ (yt-dlp's stand-in for "/") → " + "; no slashes in the library
}

# Known karaoke channel/brand names — also stripped when KARAOKE_RE matched.
# These don't contain the word "karaoke" but are clearly karaoke-source noise.
KARAOKE_BRANDS = r'(?:KaraFun|Zoom Karaoke|Sing King|Musisi|Party Tyme)'

# Aggressive karaoke noise patterns — applied only when KARAOKE_RE matched.
# Strips bracketed/parenthesized groups containing "karaoke" anywhere inside,
# plus trailing/embedded karaoke labels separated by dashes or pipes.
KARAOKE_NOISE_PATTERNS = [
    re.compile(r'\s*\([^)]*karaok[eé][^)]*\)', re.IGNORECASE),
    re.compile(r'\s*\[[^\]]*karaok[eé][^\]]*\]', re.IGNORECASE),
    re.compile(r'\s+[-–—|]\s*[^-–—|]*karaok[eé][^-–—|]*$', re.IGNORECASE),
    re.compile(r'\s+[-–—|]\s*[^-–—|]*karaok[eé][^-–—|]*(?=\s+[-–—|])', re.IGNORECASE),
    # "karaoke" and the words after it, but only up to a " - " / " | " separator:
    # in "Black Celebration karaoke - Depeche mode" the artist follows the dash
    re.compile(r'\s+karaok[eé](?:\s+(?![-–—|]\s)\S+)*(?=\s+[-–—|]\s|$)', re.IGNORECASE),
    re.compile(r'\s+[-–—|]\s*' + KARAOKE_BRANDS + r'\b[^-–—|]*$', re.IGNORECASE),
    re.compile(r'\s+[-–—|]\s*' + KARAOKE_BRANDS + r'\b[^-–—|]*(?=\s+[-–—|])', re.IGNORECASE),
]

# Separator between artist and title: " - ", " -- ", " – ", " — "
DASH_SEP_RE = re.compile(r'\s+[-–—]{1,2}\s+')

# Multiple spaces
MULTI_SPACE_RE = re.compile(r'\s{2,}')

# Characters not allowed in macOS filenames (or that cause trouble).
# Note: square brackets are kept — we use them for the [Karaoke] suffix.
BAD_CHARS_RE = re.compile(r'[/:"|]')

# Common English words that happen to be short artist names — skip for substring matching
# (they're fine for exact whole-string matching)
AMBIGUOUS_SHORT_ARTISTS = {
    'all', 'air', 'boy', 'red', 'yes', 'lit', 'jet', 'era', 'x', 'm',
}


def normalize_for_matching(text):
    """Lowercase, strip accents, collapse whitespace — for fuzzy matching only."""
    text = unicodedata.normalize('NFKD', text)
    text = ''.join(c for c in text if not unicodedata.combining(c))
    text = text.lower().strip()
    text = MULTI_SPACE_RE.sub(' ', text)
    return text


def build_artist_set():
    """Load all known artist names live from Apple Music via AppleScript."""
    artists = {a.strip() for a in get_all_artists_from_app() if a and a.strip()}
    # Build a lookup: normalized -> library spelling, or None when the library spells
    # the name several ways ("A-ha" / "a-Ha"): picking one would be a guess
    lookup = {}
    for a in artists:
        key = normalize_for_matching(a)
        lookup[key] = a if key not in lookup else None
    return lookup


def unslash_known_artists(text, artist_lookup):
    """"AC⧸DC" -> "AC DC": a slash inside a library artist's name is part of the name,
    not two mashed-up songs, so it must not become " + ". Filenames can't hold "/"."""
    def fix(m):
        word = m.group(0)
        return word.replace('⧸', ' ') if normalize_for_matching(word.replace('⧸', '/')) in artist_lookup else word
    return re.sub(r'[^\s⧸]+⧸[^\s⧸]+', fix, text)


def replace_fullwidth(text):
    """Replace fullwidth Unicode chars with ASCII equivalents."""
    # "M/V" reaches us as "M⧸V": keep it one word, not "M + V"
    text = re.sub(r'\bM⧸V\b', 'MV', text, flags=re.IGNORECASE)
    for fw, ascii_char in FULLWIDTH_MAP.items():
        text = text.replace(fw, ascii_char)
    return text


def _is_emoji(c):
    """Emoji and other pictographs ("🔥❄️"), plus the joiners and modifiers that build them."""
    return (unicodedata.category(c) == 'So'
            or c in '\ufe0f\u200d'
            or '\U0001f3fb' <= c <= '\U0001f3ff')


def strip_emoji(text):
    return ''.join(c for c in text if not _is_emoji(c))


def split_pipe_segments(name):
    """Drop " | "-separated segments that are only a tag, and note what they said.

    Returns (name, tags, title_first), tags a set of 'video' / 'lyrics' /
    'visualizer'. When a tag segment was dropped and two segments without a
    " - " are left ("Valhalla Calling | Official Music Video | Ragal Ironbull"),
    they are joined with " - " and title_first is True: in that layout the
    artist or channel name comes last. A name with no tag segment is returned
    unchanged. When the first segment is already "Artist - Title", only it is kept.
    """
    segments = [s.strip() for s in re.split(r'\s*\|\s*', name)]
    if len(segments) < 2:
        return name, set(), False
    tags = set()
    kept = []
    for seg in segments:
        if PIPE_VIDEO_SEGMENT.fullmatch(seg):
            tags.add('video')
        elif PIPE_LYRICS_SEGMENT.fullmatch(seg):
            tags.add('lyrics')
        elif PIPE_VISUALIZER_SEGMENT.fullmatch(seg):
            tags.add('visualizer')
        elif seg and not PIPE_NOISE_SEGMENT.fullmatch(seg):
            kept.append(seg)
    # "DARA - Bangaranga | Bulgaria | Grand Final | #Eurovision2026": once the first
    # segment holds the artist and the title, the others are country, show, hashtags
    if kept and kept[0] == segments[0] and DASH_SEP_RE.search(kept[0]):
        return kept[0], tags, False
    if len(kept) == len(segments):
        return name, set(), False
    if len(kept) == 2 and not any(DASH_SEP_RE.search(s) for s in kept):
        return f"{kept[0]} - {kept[1]}", tags, True
    return ' | '.join(kept), tags, False


def sanitize_filename(name):
    """Remove characters that are problematic in filenames."""
    name = BAD_CHARS_RE.sub('', name)
    name = MULTI_SPACE_RE.sub(' ', name)
    return name.strip()


def extract_feat(text):
    """Extract featuring artist(s) from text, return (cleaned_text, feat_artists_str or None)."""
    feats = []

    # Parenthesized feat
    for m in FEAT_PAREN_RE.finditer(text):
        feats.append(m.group(1).strip())
    text = FEAT_PAREN_RE.sub('', text)

    # Inline feat (up to a " - " separator, a bracket or the end)
    m = FEAT_INLINE_RE.search(text)
    if m:
        feats.append(m.group(1).strip())
        text = text[:m.start()] + text[m.end():]

    feat_str = ', '.join(feats) if feats else None
    return text.strip(), feat_str


def try_exact_artist_match(text, artist_lookup):
    """If the entire text is a known artist (normalized), return its library spelling,
    or the text as written when the library spells it several ways. Otherwise None."""
    norm = normalize_for_matching(text)
    if norm not in artist_lookup:
        # "Queen and David Bowie" when the library credits "Queen & David Bowie"
        amp = re.sub(r'\s+and\s+', ' & ', norm)
        if amp != norm and artist_lookup.get(amp):
            return artist_lookup[amp]
        return None
    return artist_lookup[norm] or text.strip()


def find_artist_in_text(text, artist_lookup):
    """Try to find a known artist name as a substring of the given text.

    Returns (artist_as_it_appears_in_text, remaining_text) or (None, text).
    Tries longest matches first. Skips ambiguous short names.
    """
    text_norm = normalize_for_matching(text)

    # Sort candidates by length descending so longer matches win
    candidates = sorted(artist_lookup.items(), key=lambda kv: len(kv[0]), reverse=True)

    for norm_artist, original_artist in candidates:
        # Skip very short names and ambiguous common words for substring matching
        if len(norm_artist) < 3:
            continue
        if norm_artist in AMBIGUOUS_SHORT_ARTISTS:
            continue

        idx = text_norm.find(norm_artist)
        if idx == -1:
            continue

        # Word boundary check
        before = text_norm[idx - 1] if idx > 0 else ' '
        after_idx = idx + len(norm_artist)
        after = text_norm[after_idx] if after_idx < len(text_norm) else ' '
        if before.isalnum() or after.isalnum():
            continue

        # Use the text as it appeared in the filename (preserve original case)
        artist_as_in_file = text[idx:idx + len(norm_artist)].strip()
        remaining = text[:idx] + text[idx + len(norm_artist):]
        # Clean up leftover separators
        remaining = re.sub(r'^[\s\-–—:,]+', '', remaining)
        remaining = re.sub(r'[\s\-–—:,]+$', '', remaining)
        remaining = MULTI_SPACE_RE.sub(' ', remaining).strip()
        return artist_as_in_file, remaining

    return None, text


def leads_with_artist(text, artist_lookup):
    """True if text starts with a known artist followed by a collaborator
    ("Erasure & Someone", "Erasure ft. Someone").

    A known artist merely somewhere inside the text proves nothing: the title
    "Way Too Self Aware" contains the library artist "Self".
    """
    text_norm = normalize_for_matching(text)
    for norm_artist in artist_lookup:
        if len(norm_artist) < 3 or norm_artist in AMBIGUOUS_SHORT_ARTISTS:
            continue
        if (text_norm.startswith(norm_artist)
                and COLLAB_JOINER_RE.match(text_norm, len(norm_artist))):
            return True
    return False


def unshout(title):
    """"L'AMOUR TOUJOURS" -> "L'Amour Toujours": an all-capitals title of two words or more.

    Called only when the whole upload title is in capitals ("GIGI D'AGOSTINO -
    L'AMOUR TOUJOURS ( OFFICIAL VIDEO )"): capitals in the title alone are often the
    official styling ("Lil Nas X - STAR WALKIN'", "Måneskin - ZITTI E BUONI").
    One word stays as written too: "TSUNAMI", "HUMBLE.".
    """
    letters = [c for c in title if c.isalpha()]
    if len(title.split()) < 2 or not letters or any(c.islower() for c in letters):
        return title

    def word(w):
        w = w.lower()
        w = re.sub(r'[a-zà-ÿ]', lambda m: m.group(0).upper(), w, count=1)
        # French elision: "l'amour" -> "L'Amour", but "don't" stays "Don't"
        return re.sub(r"^(\W*[A-Za-zÀ-ÿ]['’])([a-zà-ÿ])", lambda m: m.group(1) + m.group(2).upper(), w)

    return ' '.join(word(w) for w in title.split())


def strip_at_handle(text):
    """Remove @Handle prefix (e.g., '@VIZEofficial  x ') before artist name."""
    return re.sub(r'^@\S+\s+(?:x\s+)?', '', text).strip()


# Tags that are our own output format — not "raw" YouTube tags.
# Karaoke uses square brackets; Video/Lyrics Video use parentheses.
# Also matches a trailing " (N)" duplicate-index suffix.
OUR_OUTPUT_TAGS = re.compile(
    r'(?:\s*\((?:Video|Lyrics Video|Visualizer Video|Live Video)\)|\s*\[Karaoke\]|\s*\(\d+\))+$'
)


def _has_raw_tags(stem):
    """Check if a filename contains unprocessed YouTube tags that need normalization.

    Our own output tags like (Video), (Karaoke), (Lyrics Video) don't count.
    """
    # Strip our own output tags before checking
    cleaned = OUR_OUTPUT_TAGS.sub('', stem).strip()
    return bool(
        VIDEO_TAGS.search(cleaned)
        or TRAILING_VIDEO_RE.search(cleaned)
        or KARAOKE_RE.search(cleaned)
        or LYRICS_VIDEO_TAGS.search(cleaned)
        or LYRICS_BARE_RE.search(cleaned)
        or NOISE_TAGS.search(cleaned)
        or VISUALIZER_TAGS.search(cleaned)
        or any(fw in cleaned for fw in FULLWIDTH_MAP)
        or '|' in cleaned
        or CJK_BRACKETS_RE.search(cleaned)
        or any(_is_emoji(c) for c in cleaned)
        or _feat_in_title(cleaned)
        or UPSCALE_TAGS.search(cleaned)
        or LIVE_TAGS.search(cleaned)
        or LABEL_TAGS.search(cleaned)
        or '⧸' in cleaned
        or '  ' in cleaned
        or _feat_not_ft(cleaned)
    )


def _feat_not_ft(stem):
    """"feat.", "featuring" or a bare "ft" in the credit before the " - ": the library writes "ft."."""
    credit = DASH_SEP_RE.split(stem, maxsplit=1)[0]
    return bool(re.search(r'\s(?:feat\.?|featuring|ft)\s', credit, re.IGNORECASE))


def _feat_in_title(stem):
    """A featured artist after the " - " belongs before it: "Artist ft. Guest - Title".

    An "ft." inside a credit such as "(Pomplamoose ft. KO Mashup Video)" doesn't count.
    """
    parts = DASH_SEP_RE.split(stem, maxsplit=1)
    if len(parts) < 2:
        return False
    title = parts[1]
    if FEAT_PAREN_RE.search(title):
        return True
    return bool(FEAT_INLINE_RE.search(re.sub(r'[\(\[][^)\]]*[\)\]]', '', title)))


def already_well_formed(stem):
    """Check if a filename already matches our output format.

    Matches: Artist - Title, Artist ft. X - Title, with optional trailing
    (Tag) or [Tag] suffixes.
    """
    return bool(re.match(
        r'^.+?(?:\s+ft\.\s+.+?)?\s+-\s+.+?'
        r'(?:\s+(?:\([^)]+\)|\[[^\]]+\]))*$',
        stem,
    ))


def classify_and_parse(stem, artist_lookup):
    """Parse a YouTube filename stem into (artist, title, suffix, feat).

    suffix is one of: '[Karaoke]', '(Lyrics Video)', '(Visualizer Video)',
    '(Live Video)', '(Video)', after any preserved tags.
    """
    name = strip_emoji(replace_fullwidth(unslash_known_artists(stem, artist_lookup)))
    name, pipe_tags, title_first = split_pipe_segments(name)

    # Determine type (order matters: karaoke > lyrics > visualizer > live > video)
    is_karaoke = bool(KARAOKE_RE.search(name))
    is_lyrics = ('lyrics' in pipe_tags or bool(LYRICS_VIDEO_TAGS.search(name))
                 or bool(LYRICS_BARE_RE.search(name)))
    is_visualizer = 'visualizer' in pipe_tags or bool(VISUALIZER_TAGS.search(name))
    is_live = bool(LIVE_TAGS.search(name))
    is_video = ('video' in pipe_tags or bool(VIDEO_TAGS.search(name))
                or bool(TRAILING_VIDEO_RE.search(name)) or bool(UPSCALE_TAGS.search(name)))
    name = VISUALIZER_TAGS.sub('', name)
    name = LIVE_TAGS.sub('', name)
    name = UPSCALE_TAGS.sub('', name)
    name = LABEL_TAGS.sub('', name)
    name = re.sub(rf'\s+{QUALITY}(?=\s+Video\s*[\)\]])', '', name, flags=re.IGNORECASE)

    # Strip video tags (both parenthesized and trailing)
    name = VIDEO_TAGS.sub('', name)
    name = TRAILING_VIDEO_RE.sub('', name)

    # Strip lyrics tags
    name = LYRICS_VIDEO_TAGS.sub('', name)
    name = LYRICS_BARE_RE.sub(' ', name)

    # Strip noise tags
    name = NOISE_TAGS.sub('', name)

    # Drop a non-Latin repeat of the artist name: "KATSEYE (캣츠아이)"
    name = CJK_BRACKETS_RE.sub('', name)

    # No " - " separator but a quoted title: KATSEYE "Animal" -> KATSEYE - Animal
    if not DASH_SEP_RE.search(name):
        m = QUOTED_TITLE_RE.match(name.strip())
        if m:
            name = f"{m.group(1)} - {m.group(2)} {m.group(3)}"

    # If this is a karaoke file, aggressively strip any remaining
    # karaoke-related noise (bracketed groups, dash/pipe-separated tails, etc.)
    # We re-add a clean [Karaoke] suffix at the end.
    if is_karaoke:
        # No " - " separator: find the artist first, or the karaoke-tail patterns
        # below take it along ("Sometimes karaoke Erasure")
        if not DASH_SEP_RE.search(name):
            found, remaining = find_artist_in_text(name, artist_lookup)
            if found and remaining:
                name = f"{found} - {remaining}"
        for pat in KARAOKE_NOISE_PATTERNS:
            prev = None
            while prev != name:
                prev = name
                stripped = pat.sub('', name)
                # Never strip the last " - " separator: a karaoke segment that is all
                # that follows it holds the title ("Erasure - Song karaoke version")
                if DASH_SEP_RE.search(name) and not DASH_SEP_RE.search(stripped):
                    break
                name = stripped

    # Strip karaoke-specific leading words like "Karaoké" before artist
    name = re.sub(r'^Karaok[eé]\s+', '', name, flags=re.IGNORECASE)

    # Strip @ handles
    name = strip_at_handle(name)

    # Extract featuring artists
    name, feat = extract_feat(name)

    # Collect preserved parenthetical tags (remix, remaster, etc.)
    preserved_tags = []
    def collect_tag(m):
        preserved_tags.append(m.group(0).strip())
        return ''
    name = re.sub(
        r'\s*[\(\[]([^)\]]*(?:remix|remaster(?:ed)?|mix|edit|re-remix|filtered|instrumental|version|som original)[^)\]]*)[\)\]]',
        collect_tag, name, flags=re.IGNORECASE,
    )

    # Clean up
    name = MULTI_SPACE_RE.sub(' ', name).strip()
    # Strip trailing pipes, dashes, etc.
    name = re.sub(r'[\s|:,\-–—]+$', '', name).strip()

    # Split on the dash separators
    all_parts = DASH_SEP_RE.split(name)
    # "The Beatles - The Beatles - Let It Be": the channel repeated the artist
    while (len(all_parts) > 2
           and normalize_for_matching(all_parts[0]) == normalize_for_matching(all_parts[1])):
        del all_parts[0]

    artist = None
    title = None

    if len(all_parts) >= 2:
        if len(all_parts) == 2:
            left, right = all_parts[0].strip(), all_parts[1].strip()
            artist, title = _resolve_artist_title(left, right, artist_lookup, title_first)
        else:
            # Multiple dash-separated segments — try each split point
            # Prefer the one where the left side matches an artist
            best_artist = None
            best_title = None
            for i in range(1, len(all_parts)):
                left = ' - '.join(all_parts[:i]).strip()
                right = ' - '.join(all_parts[i:]).strip()
                a, t = _resolve_artist_title(left, right, artist_lookup)
                if a and try_exact_artist_match(a, artist_lookup):
                    best_artist, best_title = a, t
                    break
                if a and not best_artist:
                    best_artist, best_title = a, t
            if best_artist:
                artist, title = best_artist, best_title
            else:
                # Default: first part is artist, rest is title
                artist = all_parts[0].strip()
                title = ' - '.join(all_parts[1:]).strip()
    else:
        # No dash separator — try to find an artist in the whole string
        found_artist, remaining = find_artist_in_text(name, artist_lookup)
        if found_artist:
            artist = found_artist
            title = remaining if remaining else name
        else:
            artist = None
            title = name

    # Clean up title
    if title:
        title = re.sub(r'^[\s\-–—:,|]+', '', title)
        title = re.sub(r'[\s\-–—:,|]+$', '', title)
        title = MULTI_SPACE_RE.sub(' ', title).strip()
        # A title wrapped whole in quotes: BLACKPINK - 'Shut Down' -> Shut Down
        title = re.sub(r"""^['‘"](.+)['’"]$""", r'\1', title)
        if not any(c.islower() for c in stem):
            title = unshout(title)

    # Clean up artist
    if artist:
        artist = re.sub(r'[\s\-–—:,|]+$', '', artist).strip()

    # Build suffix
    suffix_parts = []
    if preserved_tags:
        suffix_parts.extend(preserved_tags)
    if is_karaoke:
        suffix_parts.append('[Karaoke]')
    elif is_lyrics:
        suffix_parts.append('(Lyrics Video)')
    elif is_visualizer:
        suffix_parts.append('(Visualizer Video)')
    elif is_live:
        suffix_parts.append('(Live Video)')
    elif is_video:
        suffix_parts.append('(Video)')

    suffix = ' '.join(suffix_parts) if suffix_parts else None

    return artist, title, suffix, feat


def _resolve_artist_title(left, right, artist_lookup, title_first=False):
    """Given two parts split by ' - ', figure out which is artist and which is title.

    An exact artist match is returned with the library's spelling ("Depeche mode"
    -> "Depeche Mode"), so the file name matches the existing tracks, unless the
    library itself spells that artist several ways. title_first: with no artist
    found, take the right part as the artist (pipe-separated uploads).
    """
    # 1. Exact match: left is a known artist
    known = try_exact_artist_match(left, artist_lookup)
    if known:
        return known, right

    # 2. Exact match: right is a known artist (title-first format)
    known = try_exact_artist_match(right, artist_lookup)
    if known:
        return known, left

    # 3./4. One side starts with a known artist plus a collaborator: a
    #       multi-artist credit ("Erasure & Someone")
    if leads_with_artist(left, artist_lookup):
        return left, right
    if leads_with_artist(right, artist_lookup):
        return right, left

    # 5. Default: left is artist, right is title, unless the layout says title first
    return (right, left) if title_first else (left, right)


def build_new_name(artist, title, suffix, feat):
    """Assemble the final filename (without extension)."""
    parts = []
    if artist:
        if feat:
            parts.append(f"{artist} ft. {feat} - {title}")
        else:
            parts.append(f"{artist} - {title}")
    else:
        if feat:
            parts.append(f"{title} ft. {feat}")
        else:
            parts.append(title)

    if suffix:
        parts.append(suffix)

    return sanitize_filename(' '.join(parts))


# ---------------------------------------------------------------------------
# Where each file came from, and whether its picture moves
# ---------------------------------------------------------------------------
CHANNEL_NOISE_RE = re.compile(r'\s*-\s*Topic$|VEVO$|\s+Official$|^Official\s+', re.IGNORECASE)

# Type labels at the end of a name: "(Video)", "(Live Video)", "(Exotic Car Video)", "[Karaoke]"
TYPE_SUFFIX_RE = re.compile(r'(?:Video\)|\[Karaoke\])$')


def load_sources(path):
    """Basename -> {'artists': [...], 'channel': ...}, as /ydj-dl recorded each download."""
    sources = {}
    if not os.path.exists(path):
        return sources
    with open(path, encoding='utf-8') as fh:
        for line in fh:
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            if entry.get('filepath'):
                sources[os.path.basename(entry['filepath'])] = entry
    return sources


def match_artist_loose(text, artist_lookup):
    """A library artist's spelling for text, also ignoring spaces ("johnlennon")."""
    known = try_exact_artist_match(text, artist_lookup)
    if known:
        return known
    squeezed = normalize_for_matching(text).replace(' ', '')
    hits = {v for k, v in artist_lookup.items() if v and k.replace(' ', '') == squeezed}
    return hits.pop() if len(hits) == 1 else None


def artist_from_source(source, artist_lookup):
    """The artist YouTube Music credits for the upload, else its channel when that is a
    library artist ("Deep Purple Official" -> "Deep Purple"). A label or fan channel
    ("Ultra Records", "GoldenMusic") gives nothing."""
    if not source:
        return None
    artists = source.get('artists') or []
    if artists:
        return match_artist_loose(artists[0], artist_lookup) or artists[0]
    channel = CHANNEL_NOISE_RE.sub('', source.get('channel') or '').strip()
    return match_artist_loose(channel, artist_lookup) if channel else None


def media_duration(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                          '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip()
    try:
        return float(out)
    except ValueError:
        return None


def picture_is_still(path):
    """True when frames at 20%, 50% and 80% of the file show (nearly) the same picture:
    a cover or photo over the audio, not a music video. None when it can't be read."""
    duration = media_duration(path)
    if not duration:
        return None
    frames = []
    for frac in (0.2, 0.5, 0.8):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{duration * frac:.2f}', '-i', path,
                              '-frames:v', '1', '-vf', 'scale=64:36,format=gray',
                              '-f', 'rawvideo', '-'], capture_output=True).stdout
        if len(raw) != 64 * 36:
            return None
        frames.append(raw)
    diff = max(sum(abs(a - b) for a, b in zip(x, y)) / len(x) / 255
               for x, y in ((frames[0], frames[1]), (frames[0], frames[2]), (frames[1], frames[2])))
    return diff < STILL_THRESHOLD


def move_to_trash(path):
    """Move a file to the macOS Trash, never over a file already there."""
    stem, ext = os.path.splitext(os.path.basename(path))
    dest = os.path.join(TRASH_DIR, stem + ext)
    n = 2
    while os.path.exists(dest):
        dest = os.path.join(TRASH_DIR, f"{stem} {n}{ext}")
        n += 1
    shutil.move(path, dest)


def extract_audio(src, dst):
    """Copy the AAC audio of src into dst (.m4a) without re-encoding, check its length,
    then move src to the Trash."""
    codec = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a:0', '-show_entries',
                            'stream=codec_name', '-of', 'csv=p=0', src],
                           capture_output=True, text=True).stdout.strip()
    if codec != 'aac':
        raise RuntimeError(f"its audio is {codec or 'missing'}, not AAC: left as is")
    subprocess.run(['ffmpeg', '-v', 'error', '-n', '-i', src, '-map', '0:a:0', '-c:a', 'copy',
                    '-map_metadata', '-1', '-movflags', '+faststart', dst], check=True)
    d_src, d_dst = media_duration(src), media_duration(dst)
    if d_src is None or d_dst is None or abs(d_src - d_dst) > 1.0:
        move_to_trash(dst)
        raise RuntimeError(f"the .m4a came out {d_dst}s long, the .mp4 is {d_src}s: .mp4 kept")
    move_to_trash(src)


def plan_file(fname, directory, artist_lookup, sources, probe):
    """Decide what happens to one .mp4: (new_name, artist, notes). new_name ends in .m4a
    when the picture is still; artist is 'SKIP' for a name already in our format."""
    stem = fname[:-4]
    notes = []
    if already_well_formed(stem) and not _has_raw_tags(stem):
        artist, new_stem = 'SKIP', stem
    else:
        artist, title, suffix, feat = classify_and_parse(stem, artist_lookup)
        # No artist in the name ("Hey Jude (Remastered 2015)" from a "- Topic" channel):
        # take the one YouTube credits, unless the name already holds it
        src_artist = artist_from_source(sources.get(fname), artist_lookup)
        if (src_artist
                and normalize_for_matching(src_artist) not in normalize_for_matching(stem)
                and (artist is None or not DASH_SEP_RE.search(replace_fullwidth(stem)))):
            artist, title, suffix, feat = classify_and_parse(f"{src_artist} - {stem}", artist_lookup)
            notes.append(f"artist from YouTube: {src_artist}")
        new_stem = build_new_name(artist, title, suffix, feat)

    ext = '.mp4'
    if probe and not TYPE_SUFFIX_RE.search(new_stem):
        still = picture_is_still(os.path.join(directory, fname))
        if still:
            ext = '.m4a'
            notes.append("still picture: audio saved as .m4a, .mp4 to the Trash")
        elif still is False:
            new_stem += ' (Video)'
            notes.append("moving picture: (Video) added")
        else:
            notes.append("couldn't read the picture")
    if artist == 'SKIP' and new_stem + ext != fname:
        artist = None if not DASH_SEP_RE.search(new_stem) else new_stem.split(' - ')[0]
    return new_stem, ext, artist, notes


def main():
    parser = argparse.ArgumentParser(description='Rename YouTube downloads to consistent format.')
    parser.add_argument('--dir', default=DEFAULT_DIR, help='Directory with .mp4 files')
    parser.add_argument('--apply', action='store_true', help='Actually rename (default is dry-run)')
    parser.add_argument('--sources', default=SOURCES_FILE,
                        help='Artist and channel of each download, as /ydj-dl records them')
    parser.add_argument('--no-probe', action='store_true',
                        help="Don't look at the picture (no (Video) added, no .m4a)")
    args = parser.parse_args()

    directory = os.path.expanduser(args.dir)
    if not os.path.isdir(directory):
        print(f"Error: {directory} is not a directory")
        sys.exit(1)

    print("Loading Apple Music library (live via AppleScript)...")
    artist_lookup = build_artist_set()
    print(f"Loaded {len(artist_lookup)} unique artist names.\n")
    sources = load_sources(os.path.expanduser(args.sources))

    files = sorted(f for f in os.listdir(directory) if f.lower().endswith('.mp4'))
    if not files:
        print("No .mp4 files found.")
        return

    # First pass: compute desired names and count conflicts
    parsed = []  # (fname, new_stem, ext, artist, notes)
    target_counts = {}
    for fname in files:
        new_stem, ext, artist, notes = plan_file(fname, directory, artist_lookup, sources,
                                                 not args.no_probe)
        key = (new_stem + ext).lower()
        target_counts[key] = target_counts.get(key, 0) + 1
        parsed.append((fname, new_stem, ext, artist, notes))

    # Second pass: assign indexed names where there are conflicts
    renames, to_audio, unmatched, skipped = [], [], [], []
    target_seen = {}
    for fname, new_stem, ext, artist, notes in parsed:
        new_name = new_stem + ext
        key = new_name.lower()
        if target_counts[key] > 1:
            idx = target_seen.get(key, 0) + 1
            target_seen[key] = idx
            if idx > 1:
                new_name = f"{new_stem} ({idx}){ext}"
        elif new_name != fname and os.path.exists(os.path.join(directory, new_name)):
            idx = 2
            while os.path.exists(os.path.join(directory, f"{new_stem} ({idx}){ext}")):
                idx += 1
            new_name = f"{new_stem} ({idx}){ext}"

        entry = (fname, new_name, notes)
        if artist is None:
            # Listed for review even when the name stays the same
            unmatched.append(entry)
        elif new_name == fname:
            skipped.append(fname)
        elif ext == '.m4a':
            to_audio.append(entry)
        else:
            renames.append(entry)

    def show(title, entries):
        if not entries:
            return
        print(f"=== {title} ({len(entries)}) ===\n")
        for old, new, notes in entries:
            print(f"  {old}")
            print(f"    -> {new}" + (f"   [{'; '.join(notes)}]" if notes else "") + "\n")

    show("Proposed renames", renames)
    show("Still picture: audio to .m4a, .mp4 to the Trash", to_audio)
    show("No artist detected — please review", unmatched)
    if skipped:
        print(f"=== Already correct ({len(skipped)}) ===\n")
        for s in skipped:
            print(f"  {s}")
        print()

    work = [e for e in renames + to_audio + unmatched if e[0] != e[1]]
    if args.apply and work:
        print(f"Processing {len(work)} file(s)...")
        errors = 0
        for old, new, _ in work:
            old_path, new_path = os.path.join(directory, old), os.path.join(directory, new)
            try:
                if new.endswith('.m4a'):
                    extract_audio(old_path, new_path)
                else:
                    os.rename(old_path, new_path)
                print(f"  OK: {new}")
            except (OSError, RuntimeError, subprocess.CalledProcessError) as e:
                print(f"  ERROR: {old} -> {new}: {e}")
                errors += 1
        print(f"\nDone! ({len(work) - errors} done, {errors} errors)")
    elif not args.apply and work:
        print("Dry run — use --apply to rename files.")


if __name__ == '__main__':
    main()
