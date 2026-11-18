"""Entry point of the browser: reflektortts-browser, or python -m reflektortts.browser."""

import logging
import os
import sys

import wx

from reflektortts.browser.window import Window
from reflektortts.identity import app_name
from reflektortts.logs import log_to_file
from reflektortts.user_dirs import data_dir, log_dir

LOG_FILE = "browser.log"
BROWSER_DATA = "browser"
"""The browser's folder in the data folder: its cookies and history stay between runs, apart from
any other browser's."""

logger = logging.getLogger(__name__)


def main() -> int:
    log_to_file(log_dir() / LOG_FILE)
    if sys.platform == "win32":
        # WebView2 would otherwise keep its data next to python.exe. wxPython does not offer
        # wxWebViewConfiguration's data path, so this tells WebView2 itself.
        os.environ["WEBVIEW2_USER_DATA_FOLDER"] = str(data_dir() / BROWSER_DATA)
    app = wx.App(redirect=False)  # type: ignore[no-untyped-call]  # Untyped in wxPython's stubs.
    window = Window(app_name())
    window.Show()
    logger.info("Started with %s", wx.version())  # type: ignore[no-untyped-call]  # Untyped in wxPython's stubs.
    app.MainLoop()  # type: ignore[no-untyped-call]  # Untyped in wxPython's stubs.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
