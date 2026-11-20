"""Grouping caption tracks into the phrases read: whole sentences, or without punctuation the speech
between pauses, kept short."""

from reflektortts.browser.timed_text import CaptionLine, Word
from reflektortts.sources.browser.phrases import (
    LINGER_MS,
    MAX_SENTENCE_WORDS,
    MAX_WORDS,
    PUNCTUATED_WORDS,
    Phrase,
    group_phrases,
    phrase_at,
)


def written(*lines: tuple[int, int, str]) -> tuple[CaptionLine, ...]:
    return tuple(CaptionLine(start, end, text, (Word(start, text),)) for start, end, text in lines)


def generated(start: int, *words: str, step: int = 300) -> CaptionLine:
    """A generated line: its words step ms apart, each but the first with its space before it."""
    return CaptionLine(
        start,
        start + 4000,
        "".join(words).strip(),
        tuple(Word(start + index * step, word) for index, word in enumerate(words)),
    )


def texts(phrases: list[Phrase]) -> list[str]:
    return [phrase.text for phrase in phrases]


def test_written_lines_are_joined_into_sentences() -> None:
    lines = written(
        (0, 3000, "So I went to the shop"), (3000, 6000, "and bought some bread."), (6000, 8000, "Then I left.")
    )

    assert group_phrases(lines, generated=False) == [
        Phrase(0, 6000, "So I went to the shop and bought some bread."),
        Phrase(6000, 8000, "Then I left."),
    ]


def test_a_pause_ends_a_phrase_in_a_track_without_punctuation() -> None:
    lines = written((0, 2000, "so I went"), (2000, 4000, "to the shop"), (5000, 7000, "it was closed"))

    assert texts(group_phrases(lines, generated=False)) == ["so I went to the shop", "it was closed"]


def test_a_sentence_ending_inside_a_line_ends_the_phrase_there() -> None:
    lines = written((0, 2000, "Yes, I did. Then I went"), (2000, 4000, "home."))

    assert texts(group_phrases(lines, generated=False)) == ["Yes, I did.", "Then I went home."]


def test_sounds_are_left_out_and_end_a_phrase() -> None:
    lines = written((0, 2000, "and then"), (2000, 3000, "(Laughter)"), (3000, 5000, "we left."))

    assert texts(group_phrases(lines, generated=False)) == ["and then", "we left."]


def test_generated_words_are_joined_with_their_own_spaces_across_lines() -> None:
    lines = (generated(0, "we", " didn", "'t", " know"), generated(1200, "what", " to", " do."))

    assert texts(group_phrases(lines, generated=True)) == ["we didn't know what to do."]


def test_generated_words_with_their_space_after_them_are_kept_apart() -> None:
    lines = (generated(0, "we ", "didn't ", "know"), generated(1200, "what ", "to ", "do."))

    assert texts(group_phrases(lines, generated=True)) == ["we didn't know what to do."]


def test_generated_words_follow_their_times_where_lines_overlap() -> None:
    lines = (generated(0, "one", " two"), generated(600, "three", " four."))

    [phrase] = group_phrases(lines, generated=True)

    assert (phrase.start_ms, phrase.end_ms, phrase.text) == (0, 1200, "one two three four.")


def test_a_silence_between_generated_words_ends_a_phrase_in_a_track_without_punctuation() -> None:
    lines = (generated(0, "so", " we", " went"), generated(1600, "it", " rained"))

    assert texts(group_phrases(lines, generated=True)) == ["so we went", "it rained"]


def test_a_sentence_is_read_whole_across_a_silence_in_its_middle() -> None:
    lines = (
        generated(0, "Of", " course", " you", " can", " help", " if", " you", " are"),
        generated(5000, "willing", " to."),
        generated(6000, ">>", " Sure."),
    )

    assert texts(group_phrases(lines, generated=True)) == ["Of course you can help if you are willing to.", "Sure."]


def test_a_stray_full_stop_does_not_make_a_track_punctuated() -> None:
    lines = (
        generated(0, "so", " it", " went."),
        generated(2000, "and", *[" word"] * PUNCTUATED_WORDS),
        generated(20000, "it", " rained"),
    )

    assert texts(group_phrases(lines, generated=True))[-1] == "it rained"


def test_a_generated_stretch_of_speech_is_split_into_its_sentences_and_speakers() -> None:
    lines = (
        CaptionLine(
            0, 4000, "", (Word(0, "these are pine trees, right?\n>> Yeah, those are pine. There's something"),)
        ),
        CaptionLine(3000, 6000, "", (Word(3000, "that's just a little bit there."),)),
    )

    phrases = group_phrases(lines, generated=True)

    assert texts(phrases) == [
        "these are pine trees, right?",
        "Yeah, those are pine.",
        "There's something that's just a little bit there.",
    ]
    assert 0 < phrases[1].start_ms < phrases[2].start_ms < 3000


def test_a_new_speaker_starts_a_phrase_and_the_mark_is_not_read() -> None:
    lines = (generated(0, "thank", " you", " >>", " sure", " thing"),)

    assert texts(group_phrases(lines, generated=True)) == ["thank you", "sure thing"]


def test_a_long_phrase_is_split_after_its_last_comma() -> None:
    words = ["first", " part,", *[" word"] * MAX_WORDS]
    lines = (generated(0, *words),)

    phrases = texts(group_phrases(lines, generated=True))

    assert phrases[0] == "first part,"
    assert all(len(phrase.split()) <= MAX_WORDS for phrase in phrases)


def test_a_long_sentence_is_split_after_its_last_comma() -> None:
    words = ["One.", " Two.", " first", " part,", *[" word"] * MAX_SENTENCE_WORDS, " end."]
    lines = (generated(0, *words),)

    phrases = texts(group_phrases(lines, generated=True))

    assert phrases[:3] == ["One.", "Two.", "first part,"]
    assert [len(phrase.split()) for phrase in phrases[3:]] == [MAX_SENTENCE_WORDS, 1]


def test_a_long_phrase_without_a_comma_is_split_where_it_runs_out() -> None:
    lines = (generated(0, *["word"] + [" word"] * (MAX_WORDS + 4)),)

    assert [len(phrase.split()) for phrase in texts(group_phrases(lines, generated=True))] == [MAX_WORDS, 5]


def test_spaces_before_punctuation_are_dropped() -> None:
    assert texts(group_phrases(written((0, 1000, "Really ?")), generated=False)) == ["Really?"]


def test_the_phrase_read_is_the_last_started_until_a_moment_after_its_end() -> None:
    phrases = [Phrase(1000, 3000, "one"), Phrase(10000, 12000, "two")]

    assert phrase_at(phrases, 999) is None
    assert phrase_at(phrases, 1000) == phrases[0]
    assert phrase_at(phrases, 3000 + LINGER_MS - 1) == phrases[0]
    assert phrase_at(phrases, 3000 + LINGER_MS) is None
    assert phrase_at(phrases, 10500) == phrases[1]
