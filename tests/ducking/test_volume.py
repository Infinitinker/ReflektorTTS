"""Finding the processes whose sound is the app's."""

import os
import subprocess
import sys

from reflektortts.ducking.volume import process_tree


def test_the_tree_holds_the_process_and_those_it_started() -> None:
    child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
    try:
        assert {os.getpid(), child.pid} <= process_tree(os.getpid())
    finally:
        child.kill()
        child.wait()


def test_a_process_that_is_gone_is_its_own_tree() -> None:
    child = subprocess.Popen([sys.executable, "-c", "pass"])
    child.wait()

    assert process_tree(child.pid) == {child.pid}
