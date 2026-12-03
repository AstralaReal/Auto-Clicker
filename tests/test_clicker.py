import time

from autoclicker.clicker import Clicker


class Recorder:
    def __init__(self):
        self.clicks = []

    def __call__(self, button):
        self.clicks.append(button)


def wait_until_stopped(c, timeout=5):
    end = time.time() + timeout
    while c.running and time.time() < end:
        time.sleep(0.01)


def test_rate_is_close_to_target():
    rec = Recorder()
    c = Clicker(rec)
    c.cps = 50
    c.start()
    time.sleep(1.0)
    c.stop()
    assert 40 <= len(rec.clicks) <= 56
    assert not c.running


def test_limit_stops_the_run():
    rec = Recorder()
    c = Clicker(rec)
    c.cps = 100
    c.limit = 25
    c.button = "right"
    c.start()
    wait_until_stopped(c)
    assert len(rec.clicks) == 25
    assert set(rec.clicks) == {"right"}
    assert c.finished_by_limit


def test_live_cps_and_restart_resets_count():
    rec = Recorder()
    c = Clicker(rec)
    c.cps = 20
    c.start()
    time.sleep(1.1)
    assert 15 <= c.live_cps() <= 22
    c.stop()
    first = c.clicks
    assert first > 0
    c.start()
    assert c.start() is False  # already running
    c.stop()
    assert c.clicks < first


def test_failed_click_stops_instead_of_crashing():
    def boom(_):
        raise RuntimeError("no permission")

    c = Clicker(boom)
    c.start()
    wait_until_stopped(c)
    assert not c.running
