"""Package the app into a single file with PyInstaller.

    pip install -r requirements-dev.txt
    python build.py

The result is written to dist/ (AutoClicker.exe on Windows).
"""

import sys
from pathlib import Path

import PyInstaller.__main__

ROOT = Path(__file__).resolve().parent
SEP = ";" if sys.platform == "win32" else ":"

# pynput picks its backend at runtime, so PyInstaller has to be told which one to include.
BACKEND = {"win32": "_win32", "darwin": "_darwin"}.get(sys.platform, "_xorg")

args = [
    str(ROOT / "autoclicker" / "__main__.py"),
    "--name=AutoClicker",
    "--onefile",
    "--windowed",
    "--noconfirm",
    "--clean",
    f"--paths={ROOT}",
    "--collect-data=customtkinter",
    f"--add-data={ROOT / 'assets'}{SEP}assets",
    f"--hidden-import=pynput.keyboard.{BACKEND}",
    f"--hidden-import=pynput.mouse.{BACKEND}",
    f"--distpath={ROOT / 'dist'}",
    f"--workpath={ROOT / 'build'}",
    f"--specpath={ROOT / 'build'}",
]
if sys.platform != "darwin":
    args.append(f"--icon={ROOT / 'assets' / 'icon.ico'}")

if __name__ == "__main__":
    PyInstaller.__main__.run(args)
