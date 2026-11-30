"""Groups a caption track into the phrases the browser source reads: whole sentences, from their first
word to their full stop, where the track has punctuation; where it has none, the speech broken at its
pauses. Either way a phrase is never longer than a listener can follow.

Captions are written in lines that end where the screen runs out of room, and speakers pause in the
middle of sentences, so read by lines or pauses, a sentence would be cut in two and its end translated
as if it were the next speaker's answer. A line may also hold the end of one sentence and the start
of the next, or a new speaker's (>>). So a track is grouped by its words, which it gives times for
only in part: a track someone wrote, each line's; a generated one, each segment's, a word in most
tracks and a stretch of speech in some. The words of a line or segment are spread evenly over it."""

import bisect
import re
from dataclasses import dataclass

from reflektortts.browser.timed_text import CaptionLine

WORD_MS = 300
"""How long a word of a generated track is taken to last, unless the next segment starts sooner: its
track gives only when each segment starts, and a segment of one word starts about this long after
the one before it."""
PUNCTUATED_WORDS = 40
"""A track with at least one sentence end in this many words has punctuation, and its phrases are its
sentences; generated tracks have one in about 10 words, or none at all."""
PAUSE_MS = 700
"""In a track without punctuation, a silence this long between two lines or words ends a phrase."""
MAX_SENTENCE_WORDS = 60
"""A sentence longer than this is split, after a comma if it has one: speech that runs on without a full
stop."""
MAX_WORDS = 25
"""In a track without punctuation, a phrase longer than this is split, after a comma if it has one:
about two sentences of captions, for lines sung or spoken without pauses."""
LINGER_MS = 1500
"""How long after its end a phrase is still the one read, so a short one is not missed between polls."""

SPEAKER = ">>"
"""Marks a new speaker in a generated track."""
SENTENCE_END = re.compile(r"[.!?…][\"'”»)\]]*$")
CLAUSE_END = re.compile(r"[,;:]$")
SOUND = re.compile(r"\[[^\]]*\]|\([^)]*\)|[♪♫][^♪♫]*[♪♫]?")
"""A note on what is heard, such as [Music] or (Laughter): a piece of only these is not read."""
TOKEN = re.compile(rf"{SOUND.pattern}|\S+")
"""A word, or a note on a sound with the words in it."""
SPACE_BEFORE_PUNCTUATION = re.compile(r"\s+([.,!?;:…])")


@dataclass(frozen=True)
class Phrase:
    start_ms: int
    end_ms: int
    text: str


@dataclass(frozen=True)
class _Piece:
    start_ms: int
    end_ms: int
    text: str
    joined: bool
    """Whether it follows the piece before it without a space, as the end of a word does."""
    line_start: bool
    """Whether it starts a caption line, where a phrase too long may best be split."""


def group_phrases(lines: tuple[CaptionLine, ...], generated: bool) -> list[Phrase]:  # noqa: FBT001 - as the track says
    """The track's phrases, in order of time."""
    phrases: list[Phrase] = []
    current: list[_Piece] = []

    def flush(count: int) -> None:
        if count:
            phrases.append(_phrase(current[:count]))
            del current[:count]

    pieces = _pieces(lines, generated)
    punctuated = _punctuated(pieces)
    max_words = MAX_SENTENCE_WORDS if punctuated else MAX_WORDS
    for piece in pieces:
        text = piece.text.removeprefix(SPEAKER).strip()
        # A new speaker, or a sound, ends a phrase; in a track without punctuation, so does a pause.
        paused = not punctuated and bool(current) and piece.start_ms - current[-1].end_ms >= PAUSE_MS
        if text != piece.text or not _spoken(text) or paused:
            flush(len(current))
        if not _spoken(text):
            continue
        while current and _words(current) + len(text.split()) > max_words:
            flush(_split_at(current))
        current.append(
            _Piece(piece.start_ms, piece.end_ms, text, piece.joined and text == piece.text, piece.line_start)
        )
        if SENTENCE_END.search(text):
            flush(len(current))
    flush(len(current))
    return phrases


def phrase_at(phrases: list[Phrase], ms: int) -> Phrase | None:
    """The phrase being spoken at ms into the video: the last one started, until a moment after its end."""
    index = bisect.bisect_right([phrase.start_ms for phrase in phrases], ms) - 1
    if index < 0 or ms >= phrases[index].end_ms + LINGER_MS:
        return None
    return phrases[index]


def _pieces(lines: tuple[CaptionLine, ...], generated: bool) -> list[_Piece]:  # noqa: FBT001 - as the track says
    """The track's words, and its notes on sounds, in order of time: those of each line or segment
    spread evenly over its time, until the next one starts."""
    segments = _segments(lines, generated)
    pieces = []
    for index, segment in enumerate(segments):
        words = TOKEN.findall(segment.text)
        end = min(segment.end_ms, segments[index + 1].start_ms) if index + 1 < len(segments) else segment.end_ms
        step = max(end - segment.start_ms, 0) / max(len(words), 1)
        for number, word in enumerate(words):
            start = segment.start_ms + round(number * step)
            first = number == 0
            pieces.append(
                _Piece(
                    start,
                    segment.start_ms + round((number + 1) * step),
                    word,
                    segment.joined and first,
                    segment.line_start and first,
                )
            )
    return pieces


def _segments(lines: tuple[CaptionLine, ...], generated: bool) -> list[_Piece]:  # noqa: FBT001 - as the track says
    """What the track gives times for, in order of time: a written track's lines, a generated
    track's segments."""
    if not generated:
        return [_Piece(line.start_ms, line.end_ms, line.text, joined=False, line_start=True) for line in lines]
    segments = []
    for line in lines:
        for index, word in enumerate(line.words):
            # Most tracks put the space before a word, some (YouTube's translations) after it.
            joined = index > 0 and not word.text[:1].isspace() and not line.words[index - 1].text[-1:].isspace()
            end = word.start_ms + WORD_MS * max(len(word.text.split()), 1)
            segments.append(_Piece(word.start_ms, end, word.text, joined, line_start=index == 0))
    segments.sort(key=lambda segment: segment.start_ms)
    return segments


def _punctuated(pieces: list[_Piece]) -> bool:
    """Whether the track marks where its sentences end."""
    ends = sum(1 for piece in pieces if SENTENCE_END.search(piece.text))
    return ends > 0 and ends * PUNCTUATED_WORDS >= _words(pieces)


def _split_at(pieces: list[_Piece]) -> int:
    """How many of the pieces to read as one phrase when the next would make it too long: up to
    the last that ends a clause, else up to the last caption line's start, else all of them."""
    for index in range(len(pieces) - 1, 0, -1):
        if CLAUSE_END.search(pieces[index - 1].text):
            return index
    for index in range(len(pieces) - 1, 0, -1):
        if pieces[index].line_start:
            return index
    return len(pieces)


def _spoken(text: str) -> bool:
    """Whether the text has words to read, besides notes on sounds."""
    return SOUND.sub("", text).strip() != ""


def _words(pieces: list[_Piece]) -> int:
    return sum(len(piece.text.split()) for piece in pieces)


def _phrase(pieces: list[_Piece]) -> Phrase:
    text = "".join(piece.text if piece.joined else " " + piece.text for piece in pieces)
    text = SPACE_BEFORE_PUNCTUATION.sub(r"\1", " ".join(text.split()))
    return Phrase(pieces[0].start_ms, pieces[-1].end_ms, text)
