"""The clicking engine. It runs on its own thread so the window never freezes."""

from __future__ import annotations

import threading
import time
from collections import deque
from typing import Callable

ClickFn = Callable[[str], None]

# If the clicker falls this far behind schedule (the PC was busy), it gives up on
# catching up instead of firing a burst of clicks all at once.
_MAX_LAG = 0.25


class Clicker:
    def __init__(self, click: ClickFn):
        self._click = click
        self.cps = 20
        self.button = "left"
        self.limit = 0  # 0 means no limit
        self.clicks = 0  # clicks in the current (or most recent) run
        self.finished_by_limit = False
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self._recent: deque[float] = deque()
        self._lock = threading.Lock()

    @property
    def running(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def start(self) -> bool:
        if self.running:
            return False
        self._stop.clear()
        self.clicks = 0
        self.finished_by_limit = False
        with self._lock:
            self._recent.clear()
        self._thread = threading.Thread(target=self._run, name="clicker", daemon=True)
        self._thread.start()
        return True

    def stop(self) -> None:
        self._stop.set()
        thread = self._thread
        if thread is not None and thread is not threading.current_thread():
            thread.join(timeout=1.0)

    def live_cps(self) -> int:
        """Clicks made during the last second."""
        cutoff = time.perf_counter() - 1.0
        with self._lock:
            while self._recent and self._recent[0] < cutoff:
                self._recent.popleft()
            return len(self._recent)

    def _sleep_until(self, deadline: float) -> None:
        # Sleep in short slices so a stop request is noticed quickly.
        while not self._stop.is_set():
            remaining = deadline - time.perf_counter()
            if remaining <= 0:
                return
            time.sleep(min(remaining, 0.05))

    def _run(self) -> None:
        next_click = time.perf_counter()
        while not self._stop.is_set():
            self._sleep_until(next_click)
            if self._stop.is_set():
                break
            try:
                self._click(self.button)
            except Exception:
                # A failed click (e.g. missing OS permission) should stop the run, not crash the app.
                break
            now = time.perf_counter()
            self.clicks += 1
            with self._lock:
                self._recent.append(now)
            if self.limit and self.clicks >= self.limit:
                self.finished_by_limit = True
                break
            next_click += 1.0 / max(1, self.cps)
            if now - next_click > _MAX_LAG:
                next_click = now


def mouse_click_fn() -> ClickFn:
    """Build a click function that presses real mouse buttons."""
    from pynput.mouse import Button, Controller

    mouse = Controller()
    buttons = {"left": Button.left, "right": Button.right, "middle": Button.middle}

    def click(button: str) -> None:
        mouse.click(buttons[button])

    return click
