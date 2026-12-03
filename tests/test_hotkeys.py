import enum
from types import SimpleNamespace

from autoclicker.hotkeys import HotkeyLogic, key_name, pretty


class FakeKey(enum.Enum):
    f6 = 1
    ctrl_l = 2


class Clock:
    def __init__(self):
        self.t = 100.0

    def __call__(self):
        return self.t


def make(mode="toggle", clock=None):
    log = []
    logic = HotkeyLogic(
        start=lambda: log.append("start"),
        stop=lambda: log.append("stop"),
        toggle=lambda: log.append("toggle"),
        hotkey="f6",
        mode=mode,
        clock=clock or Clock(),
    )
    return logic, log


def test_key_names():
    assert key_name(FakeKey.f6) == "f6"
    assert key_name(SimpleNamespace(char="\x01", vk=0x41)) == "a"  # Ctrl+A
    assert key_name(SimpleNamespace(char="X", vk=None)) == "x"
    assert key_name(SimpleNamespace(char=None, vk=200)) == "vk200"
    assert key_name(None) is None


def test_pretty():
    assert pretty("f6") == "F6"
    assert pretty("a") == "A"
    assert pretty("ctrl_l") == "Left Ctrl"
    assert pretty("page_up") == "Page Up"


def test_toggle_ignores_auto_repeat_and_bounce():
    clock = Clock()
    logic, log = make(clock=clock)
    logic.press("f6")
    logic.press("f6")  # held key repeating
    logic.release("f6")
    clock.t += 0.05
    logic.press("f6")  # bounce / duplicate event: ignored
    logic.release("f6")
    clock.t += 0.5
    logic.press("f6")
    assert log == ["toggle", "toggle"]


def test_hold_mode():
    logic, log = make("hold")
    logic.press("f6")
    logic.press("f6")
    logic.release("f6")
    assert log == ["start", "stop"]


def test_other_keys_ignored_and_esc_stops():
    logic, log = make()
    logic.press("a")
    logic.press("esc")
    assert log == ["stop"]


def test_capture_new_hotkey():
    logic, log = make()
    got = []
    logic.begin_capture(got.append)
    assert logic.capturing
    logic.press("f9")
    assert got == ["f9"] and logic.hotkey == "f9" and not logic.capturing
    logic.release("f9")
    assert log == []  # capturing does not start clicking
    logic._clock.t += 1
    logic.press("f9")
    assert log == ["toggle"]


def test_capture_cancel_with_esc():
    logic, log = make()
    got = []
    logic.begin_capture(got.append)
    logic.press("esc")
    assert got == [None] and logic.hotkey == "f6" and log == []
