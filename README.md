# Auto Clicker

A small, lightweight desktop auto clicker written in Python. Pick a speed, pick a mouse button, press a hotkey, and it clicks for you, in any app or game, even while the window is in the background.

![Screenshot of the Auto Clicker window](docs/screenshot.png)

---

## Features

- **Adjustable speed**: 1 to 100 clicks per second with a slider
- **Any mouse button**: left, right or middle
- **Global hotkey**: works even when the app isn't focused (default `F6`)
- **Two hotkey modes**
  - *Toggle*: press once to start, press again to stop
  - *Hold*: clicks only while you hold the key down
- **Rebindable hotkey**: click the hotkey box, then press any key
- **Click limit**: stop automatically after a set number of clicks (`0` = never stop)
- **Live stats**: total clicks, actual clicks per second, and current status
- **Light and dark theme**: switch with the button in the top-right corner
- **Remembers your settings** between launches

---

## Getting started

### Option 1: Download the app (Windows, no Python needed)

**[⬇ Download AutoClicker.exe](https://github.com/AstralaReal/Auto-Clicker/releases/latest/download/AutoClicker.exe)**

Double-click the downloaded file to open it. There's nothing to install. Your settings are saved in `%APPDATA%\AutoClicker`.

> **"Windows protected your PC"?** The app isn't code-signed (signing certificates cost money), so SmartScreen
> warns about it. Click **More info → Run anyway**. Older versions are on the [Releases](https://github.com/AstralaReal/Auto-Clicker/releases) page.

### Option 2: Run from source (Windows, macOS, Linux)

Requires **Python 3.10 or newer**.

```bash
git clone https://github.com/AstralaReal/Auto-Clicker.git
cd Auto-Clicker
python -m venv .venv
```

Activate the virtual environment (`.venv\Scripts\activate` on Windows, `source .venv/bin/activate` on macOS/Linux), then:

```bash
pip install -r requirements.txt
python -m autoclicker
```

---

## How to use

1. Set **Clicks per second** with the slider.
2. Choose the **Mouse button** to click.
3. Choose a **Hotkey mode** (Toggle or Hold).
4. Optionally set **Stop after** to a number of clicks.
5. Move your mouse where you want to click, then press your hotkey.

The clicker always clicks wherever your mouse cursor currently is.

If you use the **Start** button instead of the hotkey, there's a 3-second countdown so you have time to move
your mouse off the app. Click the button again to cancel.

> **macOS:** the first time you start clicking, macOS asks for **Accessibility** permission. Allow it in
> *System Settings → Privacy & Security → Accessibility*, then restart the app.

**Emergency stop:** pressing `Esc` will always stop clicking, no matter which hotkey you've set.

---

## Building the app yourself

To turn the source code into a single double-clickable file:

```bash
pip install -r requirements-dev.txt
python build.py
```

The finished app appears in the `dist/` folder. Each system has to be built on that system (a Windows `.exe` must be built on Windows, and so on).

You usually don't need to do this yourself. GitHub builds and tests the `.exe` automatically on every push. When a
new [release](https://github.com/AstralaReal/Auto-Clicker/releases/new) is published, the `.exe` is attached to it,
and the download link above always points to the newest one.

---

## Project layout

```
Auto-Clicker/
├── autoclicker/
│   ├── __main__.py     # Starts the app
│   ├── app.py          # The window and its controls
│   ├── clicker.py      # The clicking engine (runs in the background)
│   ├── hotkeys.py      # Global hotkey listener
│   └── settings.py     # Saves and loads your settings
├── assets/             # App icon
├── tests/              # Automated tests
├── tools/make_icon.py  # Redraws the icon
├── build.py            # Packages the app with PyInstaller
├── .github/workflows/  # Builds the Windows .exe on GitHub
├── requirements.txt
└── README.md
```

### Built with

| Library | What it does here |
|---------|-------------------|
| [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) | Modern-looking window, sliders and buttons with light/dark themes |
| [pynput](https://github.com/moses-palmer/pynput) | Sends mouse clicks and listens for the global hotkey |
| [PyInstaller](https://pyinstaller.org/) | Bundles everything into a single app file |

---

## Known limitations

- **Linux:** global hotkeys and clicking require an **X11** session. Most **Wayland** desktops block apps from controlling the mouse, so the clicker won't work there. On Ubuntu, choose "Ubuntu on Xorg" at the login screen.
- **Very high speeds:** above roughly 50 clicks per second, the real speed depends on your system and the app you're clicking in. The *Live CPS* counter shows the true rate.
- **Games with anti-cheat:** some online games detect and ban auto clickers. Check the game's rules before using it.

---

## License

MIT. Free to use, change and share.
