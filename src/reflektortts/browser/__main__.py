"""Entry point of the browser: reflektortts-browser --endpoint FILE, which ReflektorTTS starts it
with (arguments.py)."""

import logging
import os
import sys
from pathlib import Path

import wx

from reflektortts.browser.arguments import OPEN_FROM_APP, ArgumentError, parse_arguments
from reflektortts.browser.captions import Captions
from reflektortts.browser.link import Endpoint, LinkError, read_endpoint, write_endpoint
from reflektortts.browser.running import show_running
from reflektortts.browser.server import CaptionServer
from reflektortts.browser.window import Window
from reflektortts.identity import app_name
from reflektortts.logs import log_to_file
from reflektortts.user_dirs import data_dir, log_dir

LOG_FILE = "browser.log"
BROWSER_DATA = "browser"
"""The browser's folder in the data folder: its cookies and history stay between runs, apart from
any other browser's."""

logger = logging.getLogger(__name__)


USAGE_EXIT_CODE = 2


def main() -> int:
    log_to_file(log_dir() / LOG_FILE)
    try:
        arguments = parse_arguments(sys.argv[1:])
    except ArgumentError as error:
        logger.warning("Not started by ReflektorTTS: %s", error)
        _tell(OPEN_FROM_APP)
        return USAGE_EXIT_CODE
    if sys.platform == "win32":
        # WebView2 would otherwise keep its data next to python.exe. wxPython does not offer
        # wxWebViewConfiguration's data path, so this tells WebView2 itself.
        os.environ["WEBVIEW2_USER_DATA_FOLDER"] = str(data_dir() / BROWSER_DATA)
    path = arguments.endpoint
    if show_running(path):
        logger.info("Brought the browser that runs already to the front")
        return 0
    app = wx.App(redirect=False)  # type: ignore[no-untyped-call]  # Untyped in wxPython's stubs.
    captions = Captions()
    window = Window(app_name(), captions)
    server = CaptionServer(captions, on_show=lambda: wx.CallAfter(window.come_forward))
    endpoint = server.start()
    write_endpoint(endpoint, path)
    logger.info("Serving captions on port %d", endpoint.port)
    try:
        window.Show()
        logger.info("Started with %s", wx.version())  # type: ignore[no-untyped-call]  # Untyped in wxPython's stubs.
        app.MainLoop()  # type: ignore[no-untyped-call]  # Untyped in wxPython's stubs.
    finally:
        server.stop()
        _remove_endpoint(endpoint, path)
    return 0


def _tell(message: str) -> None:
    """Shows the message in a message box, as the browser has no window yet."""
    app = wx.App(redirect=False)  # type: ignore[no-untyped-call]  # Untyped in wxPython's stubs.
    wx.MessageBox(message, f"{app_name()} browser", wx.OK | wx.ICON_INFORMATION)
    app.Destroy()


def _remove_endpoint(endpoint: Endpoint, path: Path) -> None:
    """Removes the endpoint file if it is still this browser's: a browser started later has its own."""
    try:
        if read_endpoint(path) == endpoint:
            path.unlink()
    except (OSError, LinkError) as error:
        logger.warning("Could not remove %s: %s", path, error)


if __name__ == "__main__":
    raise SystemExit(main())
