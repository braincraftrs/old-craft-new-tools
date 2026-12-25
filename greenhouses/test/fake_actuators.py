import sys

sys.path[:0] = ["ch28"]


class M:
    pass


t = M()
clock = [10**6]
# as on the real board: the clock starts again from zero after 12.4 days,
# and a difference is only right up to 6.2 days
WRAP = 1 << 30
t.ticks_ms = lambda: clock[0] % WRAP
t.ticks_diff = lambda a, b: (a - b + WRAP // 2) % WRAP - WRAP // 2
sys.modules["time"] = t
from actuators import Relay, Vent


class pin:
    def __init__(s):
        s.log = []

    def __call__(s, v):
        s.log.append(v)


p = pin()
r = Relay(p, 60, 120, max_on=600)
assert r.want(True)
clock[0] += 10000
assert r.want(False)  # too early
clock[0] += 51000
assert not r.want(False)
clock[0] += 60000
assert not r.want(True)  # min_off
clock[0] += 61000
assert r.want(True)
clock[0] += 601000
assert not r.want(True) and r.tripped
clock[0] += 900000
assert not r.want(True)  # stays off
for days in range(1, 30):  # off for days on end, then a frost
    heater = Relay(pin(), 60, 120)
    for _ in range(days * 24):
        clock[0] += 3600000
        assert not heater.want(False)
    assert heater.want(True), days
    for _ in range(days * 24):  # and as long on without a break
        clock[0] += 3600000
        assert heater.want(True)
    assert not heater.want(False), days
heater.off()
assert not heater.want(True)  # even now it has to rest first
clock[0] += 121000
assert heater.want(True)
u, d = pin(), pin()
v = Vent(u, d, travel=90)
both = 0
real = 0.7
state = [0, 0]


def go(target, seconds):
    global real, both
    for _ in range(int(seconds * 10)):
        clock[0] += 100
        a = u.log[-1] if u.log else 0
        b = d.log[-1] if d.log else 0
        both += a and b
        real = min(1, max(0, real + (a - b) * 0.1 / 90))
        w = v.tick(target)
    return w


go(0, 130)
assert real == 0 and d.log[-1] == 0
w = go(0.4, 60)
assert abs(real - 0.4) < 0.02 and abs(w - 0.4) < 0.02
n = len(u.log)
go(0.43, 20)
assert abs(real - 0.4) < 0.02  # too small to bother
go(1, 100)
assert real == 1
go(1, 100)
assert u.log[-1] == 0 and both == 0
print("relay and vent OK, vent position", round(real, 2))
