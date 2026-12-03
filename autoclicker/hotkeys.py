"""Global hotkey handling.

Keys are stored as short names such as "f6", "a" or "ctrl_l". The pynput
listener runs on its own thread and only forwards key names; all decisions
happen in HotkeyLogic, which the window calls from its own thread.
"""

from __future__ import annotations

import enum
import time
from typing import Callable

STOP_KEY = "esc"

# Ignore a second toggle this soon after the last one (key bounce or duplicate events).
TOGGLE_DEBOUNCE = 0.15

_PRETTY = {
    "esc": "Esc",
    "space": "Space",
    "enter": "Enter",
    "tab": "Tab",
    "backspace": "Backspace",
    "delete": "Delete",
    "insert": "Insert",
    "home": "Home",
    "end": "End",
    "page_up": "Page Up",
    "page_down": "Page Down",
    "caps_lock": "Caps Lock",
    "num_lock": "Num Lock",
    "scroll_lock": "Scroll Lock",
    "print_screen": "Print Screen",
    "pause": "Pause",
    "menu": "Menu",
    "up": "Up",
    "down": "Down",
    "left": "Left",
    "right": "Right",
    "shift": "Shift",
    "shift_l": "Left Shift",
    "shift_r": "Right Shift",
    "ctrl": "Ctrl",
    "ctrl_l": "Left Ctrl",
    "ctrl_r": "Right Ctrl",
    "alt": "Alt",
    "alt_l": "Left Alt",
    "alt_r": "Right Alt",
    "alt_gr": "AltGr",
    "cmd": "Win",
    "cmd_l": "Left Win",
    "cmd_r": "Right Win",
}


def key_name(key) -> str | None:
    """Turn a pynput key object into a stable short name."""
    if key is None:
        return None
    if isinstance(key, enum.Enum):  # special keys: Key.f6, Key.space, ...
        return key.name
    vk = getattr(key, "vk", None)
    # Letters and digits: use the virtual key code when possible, because the
    # character changes when Shift or Ctrl is held (e.g. Ctrl+A gives "\x01").
    if vk is not None and (0x41 <= vk <= 0x5A or 0x30 <= vk <= 0x39):
        return chr(vk).lower()
    char = getattr(key, "char", None)
    if char and char.isprintable():
        return char.lower()
    if vk is not None:
        return f"vk{vk}"
    return None


def pretty(name: str) -> str:
    """Human-friendly label for a key name."""
    if name in _PRETTY:
        return _PRETTY[name]
    if name.startswith("f") and name[1:].isdigit():
        return name.upper()
    if name.startswith("media_"):
        return name[6:].replace("_", " ").title()
    if name.startswith("vk"):
        return f"Key {name[2:]}"
    return name.upper() if len(name) == 1 else name.replace("_", " ").title()


class HotkeyLogic:
    """Turns raw key presses into start/stop/toggle actions."""

    def __init__(
        self,
        start: Callable[[], None],
        stop: Callable[[], None],
        toggle: Callable[[], None],
        hotkey: str = "f6",
        mode: str = "toggle",
        clock: Callable[[], float] = time.monotonic,
    ):
        self.start = start
        self.stop = stop
        self.toggle = toggle
        self.hotkey = hotkey
        self.mode = mode
        self._down: set[str] = set()
        self._clock = clock
        self._last_toggle = float("-inf")
        self._capture: Callable[[str | None], None] | None = None

    @property
    def capturing(self) -> bool:
        return self._capture is not None

    def begin_capture(self, done: Callable[[str | None], None]) -> None:
        """The next key pressed becomes the new hotkey. Esc cancels (done gets None)."""
        self._capture = done

    def cancel_capture(self) -> None:
        done, self._capture = self._capture, None
        if done:
            done(None)

    def press(self, name: str | None) -> None:
        if name is None:
            return
        repeat = name in self._down
        self._down.add(name)
        if self._capture is not None:
            if repeat:
                return
            done, self._capture = self._capture, None
            if name == STOP_KEY:
                done(None)
            else:
                self.hotkey = name
                done(name)
            return
        if name == STOP_KEY:
            self.stop()
            return
        if repeat or name != self.hotkey:
            return  # ignore keyboard auto-repeat and other keys
        if self.mode == "hold":
            self.start()
            return
        now = self._clock()
        if now - self._last_toggle < TOGGLE_DEBOUNCE:
            return
        self._last_toggle = now
        self.toggle()

    def release(self, name: str | None) -> None:
        if name is None:
            return
        self._down.discard(name)
        if self.mode == "hold" and name == self.hotkey and self._capture is None:
            self.stop()


def start_listener(on_press: Callable[[str | None], None], on_release: Callable[[str | None], None]):
    """Start a system-wide keyboard listener. Returns it so it can be stopped later."""
    from pynput import keyboard

    listener = keyboard.Listener(
        on_press=lambda key: on_press(key_name(key)),
        on_release=lambda key: on_release(key_name(key)),
    )
    listener.daemon = True
    listener.start()
    return listener
