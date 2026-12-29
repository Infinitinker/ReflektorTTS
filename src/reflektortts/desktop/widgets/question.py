"""The question the app asks before an action: a small modal dialog whose buttons name what they do, the
action and Cancel, which Tkinter's own message boxes cannot. Closing it in any way is Cancel."""

import tkinter as tk
from tkinter import simpledialog, ttk

from reflektortts.desktop.widgets.tables import button_width

CANCEL = "Cancel"
TEXT_WIDTH = 360
"""Pixels the question wraps at."""


class QuestionDialog(simpledialog.Dialog):
    """Shown until it is answered; confirmed then says whether the action was chosen."""

    def __init__(self, parent: tk.Misc, question: str, action: str) -> None:
        self.confirmed = False
        self._question = question
        self._action = action
        self._owner = parent.winfo_toplevel()
        # Tk hides a transient window with its owner but never shows it again, while it keeps the
        # grab: so it closes when the owner is hidden or minimized. Unmaps of the owner's widgets
        # reach this binding too, and are ignored.
        self._unmap_binding = self._owner.bind(
            "<Unmap>", lambda event: self.cancel() if event.widget is self._owner else None, add="+"
        )
        super().__init__(parent, "ReflektorTTS")

    def body(self, master: tk.Frame) -> None:
        self.resizable(width=False, height=False)
        ttk.Label(master, text=self._question, justify="left", wraplength=TEXT_WIDTH).pack(padx=10, pady=(10, 6))

    def buttonbox(self) -> None:
        """The action, then Cancel, which has the focus at first, so that Enter alone changes nothing."""
        box = ttk.Frame(self)
        width = button_width((self._action, CANCEL))
        action = ttk.Button(box, text=self._action, width=width, command=self.ok)
        cancel = ttk.Button(box, text=CANCEL, width=width, command=self.cancel)
        for button in (action, cancel):
            button.pack(side="left", padx=(8, 0))
        box.pack(anchor="e", padx=15, pady=(4, 12))
        self.bind("<Return>", self._press)
        self.bind("<Escape>", self.cancel)
        self.initial_focus = cancel

    def _press(self, event: "tk.Event[tk.Misc]") -> None:
        """Enter presses the button that has the focus, as Space does."""
        if isinstance(event.widget, ttk.Button):
            event.widget.invoke()

    def apply(self) -> None:
        self.confirmed = True

    def destroy(self) -> None:
        self._owner.unbind("<Unmap>", self._unmap_binding)
        super().destroy()


def confirm(parent: tk.Misc, question: str, action: str) -> bool:
    """Asks the question and waits for the answer: whether the user chose the button named action."""
    return QuestionDialog(parent, question, action).confirmed
