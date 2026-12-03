"""Load and save the user's settings as a small JSON file."""

from __future__ import annotations

import json
import os
import sys
from dataclasses import asdict, dataclass, fields
from pathlib import Path

MIN_CPS = 1
MAX_CPS = 100
BUTTONS = ("left", "right", "middle")
MODES = ("toggle", "hold")
THEMES = ("dark", "light")


@dataclass
class Settings:
    cps: int = 20
    button: str = "left"
    mode: str = "toggle"
    hotkey: str = "f6"
    stop_after: int = 0
    theme: str = "dark"

    def clean(self) -> "Settings":
        """Return a copy with every value forced into its allowed range."""
        default = Settings()
        try:
            cps = int(self.cps)
        except (TypeError, ValueError):
            cps = default.cps
        try:
            stop_after = int(self.stop_after)
        except (TypeError, ValueError):
            stop_after = default.stop_after
        hotkey = self.hotkey if isinstance(self.hotkey, str) and self.hotkey and self.hotkey != "esc" else default.hotkey
        return Settings(
            cps=max(MIN_CPS, min(MAX_CPS, cps)),
            button=self.button if self.button in BUTTONS else default.button,
            mode=self.mode if self.mode in MODES else default.mode,
            hotkey=hotkey,
            stop_after=max(0, stop_after),
            theme=self.theme if self.theme in THEMES else default.theme,
        )


def config_path() -> Path:
    """Where the settings file lives on this system."""
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA") or Path.home() / "AppData" / "Roaming")
        return base / "AutoClicker" / "settings.json"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "AutoClicker" / "settings.json"
    base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    return base / "autoclicker" / "settings.json"


def load(path: Path | None = None) -> Settings:
    """Read settings, falling back to defaults if the file is missing or broken."""
    path = path or config_path()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return Settings()
    if not isinstance(data, dict):
        return Settings()
    known = {f.name for f in fields(Settings)}
    return Settings(**{k: v for k, v in data.items() if k in known}).clean()


def save(settings: Settings, path: Path | None = None) -> None:
    """Write settings to disk. Failures are ignored: losing settings is not worth a crash."""
    path = path or config_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(asdict(settings.clean()), indent=2), encoding="utf-8")
    except OSError:
        pass
