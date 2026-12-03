from autoclicker.settings import Settings, load, save


def test_round_trip(tmp_path):
    path = tmp_path / "s.json"
    save(Settings(cps=55, button="right", mode="hold", hotkey="f8", stop_after=100, theme="light"), path)
    assert load(path) == Settings(cps=55, button="right", mode="hold", hotkey="f8", stop_after=100, theme="light")


def test_missing_or_broken_file_gives_defaults(tmp_path):
    assert load(tmp_path / "nope.json") == Settings()
    bad = tmp_path / "bad.json"
    bad.write_text("{not json")
    assert load(bad) == Settings()


def test_bad_values_are_fixed(tmp_path):
    path = tmp_path / "s.json"
    path.write_text('{"cps": 9999, "button": "side", "mode": "x", "hotkey": "esc", "stop_after": -5, "extra": 1}')
    s = load(path)
    assert s.cps == 100
    assert s.button == "left"
    assert s.mode == "toggle"
    assert s.hotkey == "f6"  # Esc is reserved for emergency stop
    assert s.stop_after == 0
