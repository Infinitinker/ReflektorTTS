"""BrowserSource: the phrase of the captions being spoken in the video the ReflektorTTS browser plays,
at the video's time. The browser keeps each video's caption track whole, so a phrase is read from its
start, before its last line is on screen."""

import logging
import time
from collections.abc import Callable

from reflektortts.browser.link import Playback, TrackInfo
from reflektortts.languages import Languages, language_name, primary_language
from reflektortts.sources.browser.client import BrowserClient
from reflektortts.sources.browser.errors import BrowserError, NotAnsweringError
from reflektortts.sources.browser.phrases import Phrase, group_phrases, phrase_at

STARTUP_GRACE = 5.0
"""Seconds after the source starts in which the browser not answering is no error: it is starting."""
RETRY_AFTER = 2.0
"""Seconds before asking again a browser that did not answer: each try may wait out the timeout."""
TRACK_GRACE = 3.0
"""Seconds a video may play without captions before that is an error: the player downloads its
track a moment after the video starts."""

NO_CAPTIONS = "The video has no captions turned on: turn them on with the CC button in the video's player."

logger = logging.getLogger(__name__)


class BrowserSource:
    def __init__(
        self,
        name: str,
        poll_interval: float,
        client: BrowserClient,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.name = name
        self.poll_interval = poll_interval
        self._client = client
        self._clock = clock
        self._started = clock()
        self._retry_at = 0.0
        self._unanswered: NotAnsweringError | None = None
        self._video: tuple[str, float] | None = None
        """The video playing, and when it was first seen without captions."""
        self._phrases: tuple[str, list[Phrase]] | None = None
        """The phrases of the latest track read, by its key."""

    def read(self, languages: Languages) -> str | None:
        playback = self._playback()
        if playback is None or playback.video is None or playback.ad:
            return None
        if playback.track is None:
            self._check_track_comes(playback.video)
            return None
        self._video = None
        _check_language(playback.track, languages)
        phrases = self._phrases_of(playback.track)
        if phrases is None:
            return None
        seconds = playback.seconds if playback.paused else playback.seconds + playback.age
        phrase = phrase_at(phrases, round(seconds * 1000))
        return None if phrase is None else phrase.text

    def close(self) -> None:
        pass

    def _playback(self) -> Playback | None:
        """Where the browser's video is; None while the browser starts. After the browser does not
        answer, it is not asked again for a moment, and the error stands meanwhile."""
        now = self._clock()
        if now < self._retry_at:
            if self._unanswered is not None:
                raise self._unanswered
            return None
        try:
            playback = self._client.playback()
        except NotAnsweringError as error:
            self._retry_at = now + RETRY_AFTER
            if now - self._started < STARTUP_GRACE:
                return None
            self._unanswered = error
            raise
        self._retry_at, self._unanswered = 0.0, None
        return playback

    def _check_track_comes(self, video: str) -> None:
        """Raises BrowserError once the video has played a moment without captions."""
        now = self._clock()
        if self._video is None or self._video[0] != video:
            self._video = (video, now)
        if now - self._video[1] >= TRACK_GRACE:
            raise BrowserError(NO_CAPTIONS)

    def _phrases_of(self, track: TrackInfo) -> list[Phrase] | None:
        """The track's phrases, asked for once per track; None if the browser no longer has it."""
        if self._phrases is None or self._phrases[0] != track.key:
            answer = self._client.track(track.key)
            if answer is None:
                return None
            info, lines = answer
            self._phrases = (track.key, group_phrases(lines, info.generated))
            logger.info(
                "Reading %d phrases from %d caption lines in %s", len(self._phrases[1]), len(lines), track.language
            )
        return self._phrases[1]


def _check_language(track: TrackInfo, languages: Languages) -> None:
    language = primary_language(track.translated_to or track.language)
    if language != languages.input:
        raise BrowserError(
            f"The video's captions are in {language_name(language)}, not {language_name(languages.input)}: "
            f"choose {language_name(languages.input)} captions in the video's player, under Settings."
        )
