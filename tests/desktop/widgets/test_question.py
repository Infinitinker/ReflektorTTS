"""The question the app asks before an action: only its own button confirms it."""

import tkinter as tk
from collections.abc import Callable, Iterator
from tkinter import ttk

import pytest

from reflektortts.desktop.widgets.question import QuestionDialog, confirm


def start_tk() -> tk.Tk:
    try:
        return tk.Tk()
    except tk.TclError as error:
        pytest.skip(f"Tk did not start: {str(error).splitlines()[0]}")


@pytest.fixture(scope="module")
def root() -> Iterator[tk.Tk]:
    """One window for all the tests: Tcl on Windows now and then cannot read its own files when many
    are made in a row."""
    root = start_tk()
    yield root
    root.destroy()


def open_dialog(root: tk.Tk) -> QuestionDialog:
    [dialog] = [child for child in root.winfo_children() if isinstance(child, QuestionDialog)]
    return dialog


def buttons(widget: tk.Misc) -> dict[str, ttk.Button]:
    found: dict[str, ttk.Button] = {}
    for child in widget.winfo_children():
        if isinstance(child, ttk.Button):
            found[str(child.cget("text"))] = child
        found |= buttons(child)
    return found


def answer(root: tk.Tk, act: Callable[[QuestionDialog], object]) -> bool:
    """Asks over the shown window, and acts on the dialog once it is open."""
    root.deiconify()
    root.update()
    root.after(50, lambda: act(open_dialog(root)))
    return confirm(root, "Remove my-game.json? The file is deleted.", "Remove")


def press(key: str, button: str) -> Callable[[QuestionDialog], object]:
    def act(dialog: QuestionDialog) -> None:
        target = buttons(dialog)[button]
        target.focus_force()
        dialog.update()
        target.event_generate(key)

    return act


def test_the_buttons_name_the_action_and_cancel(root: tk.Tk) -> None:
    labels: list[str] = []

    def look(dialog: QuestionDialog) -> None:
        labels.extend(buttons(dialog))
        dialog.cancel()

    answer(root, look)

    assert labels == ["Remove", "Cancel"]


def test_the_action_s_button_confirms(root: tk.Tk) -> None:
    assert answer(root, lambda dialog: buttons(dialog)["Remove"].invoke())


@pytest.mark.parametrize(
    "act",
    [
        lambda dialog: buttons(dialog)["Cancel"].invoke(),
        press("<Escape>", "Remove"),
        lambda dialog: dialog.tk.call(*dialog.tk.splitlist(dialog.protocol("WM_DELETE_WINDOW"))),
        lambda dialog: dialog.master.withdraw(),
    ],
    ids=["Cancel", "Esc", "closed", "its owner is hidden"],
)
def test_backing_out_does_not_confirm(root: tk.Tk, act: Callable[[QuestionDialog], object]) -> None:
    assert not answer(root, act)


def test_enter_presses_the_button_with_the_focus(root: tk.Tk) -> None:
    assert answer(root, press("<Return>", "Remove"))
    assert not answer(root, press("<Return>", "Cancel"))


def test_enter_alone_backs_out(root: tk.Tk) -> None:
    focused: list[bool] = []

    def look(dialog: QuestionDialog) -> None:
        focused.append(dialog.focus_lastfor() is buttons(dialog)["Cancel"])
        dialog.cancel()

    answer(root, look)

    assert focused == [True]


def test_quitting_while_it_is_open_does_not_confirm() -> None:
    root = start_tk()

    assert not answer(root, lambda _dialog: root.destroy())
