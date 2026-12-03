"""The Auto Clicker window."""

from __future__ import annotations

import queue
import sys
from pathlib import Path

import customtkinter as ctk

from . import __version__, settings as settings_mod
from .clicker import Clicker, mouse_click_fn
from .hotkeys import HotkeyLogic, pretty, start_listener

# (light, dark) colour pairs
BG = ("#eef0f4", "#0f1115")
CARD = ("#ffffff", "#1a1d24")
BORDER = ("#d9dde5", "#2a2e37")
INSET = ("#e6e9ef", "#111318")
TEXT = ("#1b1e24", "#f1f3f7")
MUTED = ("#5d6574", "#a3aab8")
ACCENT = ("#3b6fe0", "#5b8cff")
ACCENT_HOVER = ("#2f5cc0", "#4a7af0")
GREEN = ("#2fb87a", "#3ecf8e")
GREEN_HOVER = ("#27a06a", "#34b97d")
RED = ("#dc4a4a", "#ef5b5b")
RED_HOVER = ("#c23e3e", "#d94e4e")
AMBER = ("#d08a12", "#f0a93b")
AMBER_HOVER = ("#b97a0f", "#d99630")
IDLE_DOT = ("#9aa1ad", "#6b7280")

COUNTDOWN_SECONDS = 3
POLL_MS = 15


def resource_path(relative: str) -> Path:
    """Find bundled files both when run from source and from the packaged .exe."""
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    return base / relative


class App(ctk.CTk):
    def __init__(self, click_fn=None, listen=True, settings_path=None):
        self.settings_path = settings_path
        self.settings = settings_mod.load(settings_path)
        ctk.set_appearance_mode(self.settings.theme)

        super().__init__(fg_color=BG)
        self.title("Auto Clicker")
        self.resizable(False, False)
        self._set_icon()

        self.clicker = Clicker(click_fn or mouse_click_fn())
        self.clicker.cps = self.settings.cps
        self.clicker.button = self.settings.button

        self.keys = HotkeyLogic(
            start=self.start_clicking,
            stop=self.stop_clicking,
            toggle=self.toggle_clicking,
            hotkey=self.settings.hotkey,
            mode=self.settings.mode,
        )
        self._events: queue.Queue = queue.Queue()
        self._listener = None
        self._countdown_job = None
        self._countdown_left = 0
        self._was_running = False
        self._status = "Idle"
        self._save_job = None

        self._build()
        self._refresh_controls()

        if listen:
            try:
                self._listener = start_listener(
                    lambda name: self._events.put(("press", name)),
                    lambda name: self._events.put(("release", name)),
                )
            except Exception as exc:  # no keyboard access (e.g. Wayland, missing permission)
                self._status = "No hotkey access"
                print(f"Hotkey listener unavailable: {exc}", file=sys.stderr)

        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.after(POLL_MS, self._poll)

    # ------------------------------------------------------------------ layout

    def _set_icon(self) -> None:
        try:
            if sys.platform == "win32":
                self.iconbitmap(str(resource_path("assets/icon.ico")))
            else:
                from tkinter import PhotoImage

                self._icon_img = PhotoImage(file=str(resource_path("assets/icon.png")))
                self.iconphoto(True, self._icon_img)
        except Exception:
            pass

    def _label(self, parent, text, **kw):
        return ctk.CTkLabel(parent, text=text, text_color=kw.pop("text_color", MUTED), anchor="w", **kw)

    def _build(self) -> None:
        f_body = ctk.CTkFont(size=14)
        f_bold = ctk.CTkFont(size=14, weight="bold")

        card = ctk.CTkFrame(self, fg_color=CARD, border_color=BORDER, border_width=1, corner_radius=14)
        card.pack(padx=18, pady=18)

        # Header
        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(fill="x", padx=18, pady=(12, 10))
        self.dot = ctk.CTkLabel(header, text="●", text_color=IDLE_DOT, font=ctk.CTkFont(size=14))
        self.dot.pack(side="left")
        ctk.CTkLabel(header, text="Auto Clicker", text_color=TEXT, font=ctk.CTkFont(size=17, weight="bold")).pack(
            side="left", padx=(6, 0)
        )
        ctk.CTkButton(
            header,
            text="◐",
            width=32,
            height=32,
            corner_radius=8,
            fg_color="transparent",
            hover_color=INSET,
            text_color=MUTED,
            font=ctk.CTkFont(size=18),
            command=self.toggle_theme,
        ).pack(side="right")
        ctk.CTkFrame(card, height=1, fg_color=BORDER, corner_radius=0).pack(fill="x", padx=1)

        body = ctk.CTkFrame(card, fg_color="transparent")
        body.pack(fill="both", padx=22, pady=(14, 16))

        # Clicks per second
        row = ctk.CTkFrame(body, fg_color="transparent")
        row.pack(fill="x")
        self._label(row, "Clicks per second:", font=f_body).pack(side="left")
        self.cps_value = ctk.CTkLabel(row, text="", text_color=TEXT, font=f_bold)
        self.cps_value.pack(side="left", padx=(5, 0))
        self.cps_slider = ctk.CTkSlider(
            body,
            from_=settings_mod.MIN_CPS,
            to=settings_mod.MAX_CPS,
            number_of_steps=settings_mod.MAX_CPS - settings_mod.MIN_CPS,
            width=400,
            progress_color=ACCENT,
            button_color=ACCENT,
            button_hover_color=ACCENT_HOVER,
            fg_color=BORDER,
            command=self.on_cps,
        )
        self.cps_slider.pack(fill="x", pady=(6, 16))

        seg = dict(
            height=40,
            corner_radius=8,
            fg_color=INSET,
            unselected_color=INSET,
            unselected_hover_color=BORDER,
            selected_color=ACCENT,
            selected_hover_color=ACCENT_HOVER,
            text_color=TEXT,
            font=f_body,
            border_width=4,
        )

        # Mouse button
        self._label(body, "Mouse button", font=f_body).pack(fill="x")
        self.button_seg = ctk.CTkSegmentedButton(body, values=["Left", "Right", "Middle"], command=self.on_button, **seg)
        self.button_seg.pack(fill="x", pady=(6, 16))

        # Hotkey mode
        self._label(body, "Hotkey mode", font=f_body).pack(fill="x")
        self.mode_seg = ctk.CTkSegmentedButton(body, values=["Toggle", "Hold"], command=self.on_mode, **seg)
        self.mode_seg.pack(fill="x", pady=(6, 16))

        # Hotkey
        self._label(body, "Hotkey (click to change)", font=f_body).pack(fill="x")
        self.hotkey_btn = ctk.CTkButton(
            body,
            text="",
            height=42,
            corner_radius=8,
            fg_color="transparent",
            hover_color=INSET,
            border_color=BORDER,
            border_width=1,
            text_color=TEXT,
            font=f_body,
            command=self.on_hotkey_click,
        )
        self.hotkey_btn.pack(fill="x", pady=(6, 16))

        # Stop after
        self._label(body, "Stop after (clicks, 0 = ∞)", font=f_body).pack(fill="x")
        stop_row = ctk.CTkFrame(body, fg_color="transparent")
        stop_row.pack(fill="x", pady=(6, 18))
        self.stop_var = ctk.StringVar(value=str(self.settings.stop_after))
        self.stop_var.trace_add("write", lambda *_: self.on_stop_after())
        self.stop_entry = ctk.CTkEntry(
            stop_row,
            textvariable=self.stop_var,
            height=40,
            corner_radius=8,
            fg_color=INSET,
            border_color=BORDER,
            border_width=1,
            text_color=TEXT,
            font=f_body,
        )
        self.stop_entry.pack(side="left", fill="x", expand=True)
        step = dict(width=40, height=40, corner_radius=8, fg_color=INSET, hover_color=BORDER, text_color=TEXT, font=f_bold)
        ctk.CTkButton(stop_row, text="−", command=lambda: self.step_stop_after(-1), **step).pack(side="left", padx=(6, 0))
        ctk.CTkButton(stop_row, text="+", command=lambda: self.step_stop_after(1), **step).pack(side="left", padx=(6, 0))

        # Start / stop
        self.start_btn = ctk.CTkButton(
            body,
            text="",
            height=54,
            corner_radius=10,
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#ffffff",
            command=self.on_start_button,
        )
        self.start_btn.pack(fill="x")

        # Stats
        stats = ctk.CTkFrame(body, fg_color="transparent")
        stats.pack(fill="x", pady=(16, 0))
        stats.grid_columnconfigure((0, 1, 2), weight=1)
        self.clicks_value = self._stat(stats, "Clicks", 0, "w")
        self.live_value = self._stat(stats, "Live CPS", 1, "")
        self.status_value = self._stat(stats, "Status", 2, "e")

    def _stat(self, parent, title, column, sticky):
        cell = ctk.CTkFrame(parent, fg_color="transparent")
        cell.grid(row=0, column=column, sticky=sticky)
        ctk.CTkLabel(cell, text=title, text_color=MUTED, font=ctk.CTkFont(size=13)).pack(side="left")
        value = ctk.CTkLabel(cell, text="0", text_color=TEXT, font=ctk.CTkFont(size=13, weight="bold"))
        value.pack(side="left", padx=(5, 0))
        return value

    # ------------------------------------------------------------- refreshing

    def _refresh_controls(self) -> None:
        s = self.settings
        self.cps_slider.set(s.cps)
        self.cps_value.configure(text=str(s.cps))
        self.button_seg.set(s.button.title())
        self.mode_seg.set(s.mode.title())
        self.hotkey_btn.configure(text=pretty(s.hotkey))
        self._refresh_start_button()

    def _refresh_start_button(self) -> None:
        key = pretty(self.settings.hotkey)
        if self.clicker.running:
            self.start_btn.configure(text=f"Stop ({key})", fg_color=RED, hover_color=RED_HOVER)
            self.dot.configure(text_color=GREEN)
        elif self._countdown_job is not None:
            self.start_btn.configure(
                text=f"Starting in {self._countdown_left}…  (click to cancel)", fg_color=AMBER, hover_color=AMBER_HOVER
            )
            self.dot.configure(text_color=AMBER)
        else:
            self.start_btn.configure(text=f"Start ({key})", fg_color=GREEN, hover_color=GREEN_HOVER)
            self.dot.configure(text_color=IDLE_DOT)

    def _poll(self) -> None:
        while True:
            try:
                kind, name = self._events.get_nowait()
            except queue.Empty:
                break
            if kind == "press":
                self.keys.press(name)
            else:
                self.keys.release(name)

        running = self.clicker.running
        if self._was_running and not running:
            self._status = "Done" if self.clicker.finished_by_limit else "Idle"
            self._refresh_start_button()
        self._was_running = running

        self.clicks_value.configure(text=f"{self.clicker.clicks:,}")
        self.live_value.configure(text=str(self.clicker.live_cps()))
        if self.keys.capturing:
            status = "Press a key"
        elif running:
            status = "Clicking"
        elif self._countdown_job is not None:
            status = "Starting"
        else:
            status = self._status
        self.status_value.configure(text=status)
        self.after(POLL_MS, self._poll)

    # ---------------------------------------------------------------- actions

    def start_clicking(self) -> None:
        self._cancel_countdown()
        if self.keys.capturing:
            return
        self.clicker.limit = self.settings.stop_after
        if self.clicker.start():
            self._was_running = True
        self._refresh_start_button()

    def stop_clicking(self) -> None:
        self._cancel_countdown()
        self.clicker.stop()
        self._status = "Done" if self.clicker.finished_by_limit else "Idle"
        self._was_running = False
        self._refresh_start_button()

    def toggle_clicking(self) -> None:
        if self.clicker.running or self._countdown_job is not None:
            self.stop_clicking()
        else:
            self.start_clicking()

    def on_start_button(self) -> None:
        # The mouse is over this window when the button is pressed, so clicking
        # straight away would just click the app itself. Give the user a few
        # seconds to move the cursor to where the clicks should go.
        if self.clicker.running or self._countdown_job is not None:
            self.stop_clicking()
            return
        self._countdown_left = COUNTDOWN_SECONDS
        self._countdown_job = self.after(1000, self._countdown_tick)
        self._refresh_start_button()

    def _countdown_tick(self) -> None:
        self._countdown_left -= 1
        if self._countdown_left <= 0:
            self._countdown_job = None
            self.start_clicking()
        else:
            self._countdown_job = self.after(1000, self._countdown_tick)
            self._refresh_start_button()

    def _cancel_countdown(self) -> None:
        if self._countdown_job is not None:
            self.after_cancel(self._countdown_job)
            self._countdown_job = None

    # --------------------------------------------------------------- settings

    def on_cps(self, value) -> None:
        cps = int(round(float(value)))
        self.settings.cps = cps
        self.clicker.cps = cps
        self.cps_value.configure(text=str(cps))
        self._schedule_save()

    def on_button(self, value: str) -> None:
        self.settings.button = value.lower()
        self.clicker.button = self.settings.button
        self._schedule_save()

    def on_mode(self, value: str) -> None:
        self.settings.mode = value.lower()
        self.keys.mode = self.settings.mode
        self._schedule_save()

    def on_hotkey_click(self) -> None:
        if self.keys.capturing:
            self.keys.cancel_capture()
            return
        if self._listener is None:
            return
        self.hotkey_btn.configure(text="Press any key…  (Esc to cancel)", border_color=ACCENT)
        self.keys.begin_capture(self._hotkey_captured)

    def _hotkey_captured(self, name: str | None) -> None:
        if name:
            self.settings.hotkey = name
            self._schedule_save()
        self.hotkey_btn.configure(border_color=BORDER)
        self._refresh_controls()

    def on_stop_after(self) -> None:
        raw = self.stop_var.get()
        digits = "".join(ch for ch in raw if ch.isdigit())[:9]
        if digits != raw:
            # Tk ignores changes made from inside a trace, so fix the box a moment later.
            self.after_idle(lambda: self.stop_var.set(digits))
        self.settings.stop_after = int(digits) if digits else 0
        self.clicker.limit = self.settings.stop_after
        self._schedule_save()

    def step_stop_after(self, delta: int) -> None:
        self.stop_var.set(str(max(0, self.settings.stop_after + delta)))

    def toggle_theme(self) -> None:
        self.settings.theme = "light" if self.settings.theme == "dark" else "dark"
        ctk.set_appearance_mode(self.settings.theme)
        self._schedule_save()

    def _schedule_save(self) -> None:
        if self._save_job is not None:
            self.after_cancel(self._save_job)
        self._save_job = self.after(500, self._save)

    def _save(self) -> None:
        self._save_job = None
        settings_mod.save(self.settings, self.settings_path)

    def on_close(self) -> None:
        self._cancel_countdown()
        self.clicker.stop()
        if self._listener is not None:
            self._listener.stop()
        if self._save_job is not None:
            self.after_cancel(self._save_job)
        self._save()
        self.destroy()


def main() -> None:
    if sys.platform == "win32":
        try:
            import ctypes

            ctypes.windll.winmm.timeBeginPeriod(1)  # finer timer for steady click timing
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(f"AutoClicker.{__version__}")
        except Exception:
            pass
    App().mainloop()
