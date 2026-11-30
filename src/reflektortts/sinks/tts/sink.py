"""Sink that speaks text through the TTS process."""

from typing import Protocol

from reflektortts.events import LineEvent


class SinkNarrator(Protocol):
    """The part of the Narrator the sink uses."""

    def say(self, text: str) -> None: ...

    def close(self) -> None: ...


class TtsSink:
    """Speaks each line through the narrator, which decides whether it cuts off the one being spoken."""

    name = "tts"

    def __init__(self, narrator: SinkNarrator) -> None:
        self._narrator = narrator

    def deliver(self, event: LineEvent) -> None:
        self._narrator.say(event.text)

    def close(self) -> None:
        self._narrator.close()
