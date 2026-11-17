"""The TTS sink: text delivered to it is spoken, and closing it stops the narrator."""

from reflektortts.events import LineEvent
from reflektortts.sinks.tts.sink import TtsSink


class RecordingNarrator:
    def __init__(self) -> None:
        self.said: list[str] = []
        self.closed = False

    def say(self, text: str) -> None:
        self.said.append(text)

    def close(self) -> None:
        self.closed = True


def test_delivered_text_is_spoken_and_close_stops_the_narrator() -> None:
    narrator = RecordingNarrator()
    sink = TtsSink(narrator)

    sink.deliver(LineEvent("memory", "Hello", 0.0))
    sink.close()

    assert narrator.said == ["Hello"]
    assert narrator.closed
