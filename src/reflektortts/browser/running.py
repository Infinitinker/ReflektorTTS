"""Finds a ReflektorTTS browser that already runs, through the endpoint file it wrote, and asks it to
bring its window to the front: a second browser would replace the first's endpoint, and the core
would then read the second's video only."""

import logging
import urllib.request
from pathlib import Path

from reflektortts.browser.link import SHOW_PATH, LinkError, read_endpoint

TIMEOUT = 2.0
"""Seconds to wait for the running browser; it answers at once unless it hangs."""

logger = logging.getLogger(__name__)

_local = urllib.request.build_opener(urllib.request.ProxyHandler({}))
"""Never through a proxy: the system's proxy settings must not apply to 127.0.0.1."""


def show_running(endpoint_file: Path) -> bool:
    """Asks the browser the file names to come to the front; returns whether one did. False where
    there is no file, or what it names does not answer, as after the browser was killed."""
    try:
        endpoint = read_endpoint(endpoint_file)
    except (OSError, LinkError):
        return False
    request = urllib.request.Request(
        f"http://127.0.0.1:{endpoint.port}{SHOW_PATH}",
        method="POST",
        headers={"Authorization": f"Bearer {endpoint.token}"},
    )
    try:
        with _local.open(request, timeout=TIMEOUT):
            return True
    except OSError as error:
        # URLError and HTTPError are OSErrors: a server of another browser that has since closed.
        logger.info("No other browser answers: %s", error)
        return False
