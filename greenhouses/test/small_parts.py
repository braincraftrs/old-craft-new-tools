"""The small parts of chapters 21, 24, 31 and 33 that no other test uses,
each against an answer that is known beforehand."""

import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

sys.path[:0] = ["ch21", "ch24", "ch31", "ch33"]
import cv2
import numpy as np
import capture
import deadman
import quality
from clean import Plausible, Stuck, middle
from pot import drink, night_share

rng = np.random.default_rng(7)

# chapter 21: a crazy reading, a jump, a dead sensor
assert middle([21.4, 21.5, 85.0, 21.6, 21.5]) == 21.5
air = Plausible(-30, 60, 2)
marks = [air.check(v) for v in (21, 22, 85, 22.5, 30)]
assert marks == ["ok", "ok", "impossible", "ok", "jump"], marks
sensor = Stuck()
marks = [sensor.check(99.9) for _ in range(31)]
assert marks.index("stuck") == 30 and sensor.check(99.8) == "ok"

# chapter 24: 100 days of a pot that drinks 5 g an hour at night and 120 g
# by day. It gets 200 g eight times a day. Some of these waterings are
# still running when the scale is read, the scale wobbles by 1 g, and once
# a day somebody leans on the pot.
per_hour = [5 if h < 6 or h >= 21 else 120 for h in range(24)]
share = 7 * 5 / sum(per_hour)              # seven dark hours
misses = []
for day in range(100):
    weight, late, grams = 9000.0, 0.0, []
    for step in range(24 * 6 + 1):
        weight, late = weight + late, 0.0
        if step in range(44, 116, 9):
            now = rng.uniform(0, 1) if rng.random() < 0.4 else 1.0
            weight, late = weight + 200 * now, 200 * (1 - now)
        grams.append(weight + rng.normal(0, 1))
        weight -= per_hour[step // 6 % 24] / 6
    grams[rng.integers(20, 120)] += rng.choice([90, 3000])
    watered, used, hourly = drink(grams)
    misses.append(abs(used / sum(per_hour) - 1))
    assert abs(watered / 1600 - 1) < 0.15, watered
    assert abs(night_share(hourly) - share) < 0.02, night_share(hourly)
assert sorted(misses)[94] < 0.07, sorted(misses)[94]    # 19 days of 20


# chapter 31: "still here" against a real address, then against silence
class Listener(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()

    def log_message(self, *args):
        pass


server = HTTPServer(("127.0.0.1", 0), Listener)
threading.Thread(target=server.serve_forever, daemon=True).start()
address = f"http://127.0.0.1:{server.server_port}/"
assert deadman.alive(address)
server.shutdown()
server.server_close()
pauses = []
deadman.time.sleep = pauses.append         # the test needn't wait
assert not deadman.alive(address) and pauses[:2] == [5, 10], pauses
said = []
watcher = deadman.Watcher(said.append)
start = watcher.last
for seconds in (899, 901, 2000):
    watcher.look(start + seconds)
assert said == ["greenhouse silent for 15 minutes"], said
watcher.check_in(start + 3000)
watcher.look(start + 3899)
assert len(said) == 1
watcher.look(start + 3901)
assert len(said) == 2


# chapter 33: good, dark, burnt out, blurred, moved, and three exposures
def scene(seed):
    r = np.random.default_rng(seed)
    p = np.full((1200, 1600, 3), (60, 80, 105), np.uint8)
    for _ in range(90):
        centre = tuple(int(v) for v in r.integers(0, (1600, 1200)))
        size = tuple(int(v) for v in r.integers(25, 110, 2))
        green = tuple(int(v) for v in r.integers((30, 90, 30), (70, 190, 90)))
        cv2.ellipse(p, centre, size, int(r.integers(180)), 0, 360, green, -1)
    grain = r.normal(0, 10, p.shape)       # leaves and soil aren't smooth
    return np.clip(p + grain, 0, 255).astype(np.uint8)


good = scene(1)
sunny = good.copy()
sunny[:, :500] = 255
assert quality.check(good) == [], quality.check(good)
assert "too dark" in quality.check((good * 0.25).astype(np.uint8))
assert "burnt out by the sun" in quality.check(sunny)
assert quality.check(cv2.GaussianBlur(good, (0, 0), 12)) == [
    "blurred, or water on the lens"]
assert quality.same_scene(np.roll(good, 12, 1), good)     # a small shake
assert not quality.same_scene(scene(2), good)
assert not quality.same_scene(np.roll(good, 300, 1), good)
dark, burnt = (good * 0.1).astype(np.uint8), cv2.add(good, (170,) * 4)
assert capture.best([dark, good, burnt]) is good
print("small parts OK")
