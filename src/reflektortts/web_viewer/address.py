"""The address the address bar opens for what the user types into it."""

from urllib.parse import urlsplit


def address_for(typed: str) -> str | None:
    """The address to open for typed text: as typed when it names its scheme, otherwise with
    https:// put in front ("youtube.com" opens https://youtube.com). None for blank text."""
    typed = typed.strip()
    if not typed:
        return None
    if "://" in typed and urlsplit(typed).scheme:
        return typed
    return f"https://{typed}"
