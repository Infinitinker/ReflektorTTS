"""The errors the browser source reports."""


class BrowserError(Exception):
    """The video's captions cannot be read now; the message says why and what to do, for the user."""


class NotAnsweringError(BrowserError):
    """The ReflektorTTS browser does not answer: it is starting, or it has closed."""
