"""Lists of downloads, kept on disk so they also show without an internet connection."""

import logging
import tempfile
from collections.abc import Callable
from pathlib import Path

from reflektortts.downloads.source import DownloadError, details

logger = logging.getLogger(__name__)


def cached(path: Path, fetch: Callable[[], bytes], *, refresh: bool) -> bytes:
    """The file at path, fetched again first if refresh or if there is none yet. If fetching
    fails, the saved copy is used; without one, the error is raised."""
    if path.is_file() and not refresh:
        return path.read_bytes()
    try:
        data = fetch()
    except DownloadError as error:
        if not path.is_file():
            raise
        logger.warning("%s Showing the list saved earlier.", details(error))
        return path.read_bytes()
    save(path, data)
    return data


def save(path: Path, data: bytes) -> None:
    """Writes through a temporary file of its own, so a crash never leaves a half-written list and
    two writers never write into one file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    # Deleted on leaving, unless it has replaced the list by then.
    with tempfile.NamedTemporaryFile(
        dir=path.parent, prefix=f"{path.stem}.", suffix=".tmp", delete_on_close=False
    ) as file:
        file.write(data)
        file.close()
        Path(file.name).replace(path)
