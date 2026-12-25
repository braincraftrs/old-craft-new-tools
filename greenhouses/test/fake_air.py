"""Runs the climate node against simulated chips (MicroPython)."""

import sys
import json

sys.path[:0] = ["ch22"]
from sensirion import crc8


class M:
    pass


def mod(name, **k):
    m = M()
    for a, b in k.items():
        setattr(m, a, b)
    sys.modules[name] = m


def pack(*w):
    o = b""
    for x in w:
        b = bytes([x >> 8, x & 255])
        o += b + bytes([crc8(b)])
    return o


class I2C:
    dead = set()
    log = []
    rh = 60

    def __init__(s, *a, **k):
        s.last = {}

    def writeto(s, a, d):
        if a in I2C.dead:
            raise OSError("ENODEV")
        s.last[a] = d
        I2C.log.append((a, d))

    def readfrom(s, a, n):
        if a == 0x44:
            return pack(
                round((21.5 + 45) / 175 * 65535),
                round((I2C.rh + 6) / 125 * 65535),
            )
        c = s.last[0x62]
        if c[:2] == b"\x36\x2f":
            return pack(0x8000 - 37)
        if c == b"\xec\x05":
            return pack(612, round((22 + 45) / 175 * 65535), 40000)
        return pack(6)

    def readfrom_mem(s, a, r, n):
        from mlx90614 import pec

        v = round((20.25 + 273.15) / 0.02)
        b = bytes([v & 255, v >> 8])
        return b + bytes([pec(bytes([a << 1, r, a << 1 | 1]) + b)])


class Pin:
    OUT = 1

    def __init__(s, *a, **k):
        pass


mod("machine", I2C=I2C, Pin=Pin, WDT=None)
net = {"up": False}
sent = []
fail = {"on": False, "how": OSError("gone"), "slow": 0}


class WLAN:
    def __init__(s, i):
        pass

    def active(s, x):
        pass

    def connect(s, a, b):
        net["asked"] = True

    def isconnected(s):
        return net["up"]


mod("network", WLAN=WLAN, STA_IF=0)


class Sock:
    def settimeout(s, seconds):
        assert 0 < seconds <= 10  # well under the 30 s of the watchdog


class MQTT:
    def __init__(s, *a, **k):
        s.sock = Sock()

    def set_last_will(s, *a, **k):
        pass

    def connect(s):
        pass

    def publish(s, t, m, qos=0, retain=False):
        clock["ms"] += fail["slow"]
        if fail["on"]:
            raise fail["how"]
        sent.append((t, m))


mod("umqtt")
mod("umqtt.simple", MQTTClient=MQTT)
# like the board's clock: from zero again after 12.4 days
WRAP = 1 << 30
clock = {"ms": WRAP - 90000}
mod(
    "time",
    sleep_ms=lambda ms: None,
    ticks_ms=lambda: clock["ms"] % WRAP,
    ticks_diff=lambda a, b: (a - b + WRAP // 2) % WRAP - WRAP // 2,
)
import main

assert crc8(b"\xbe\xef") == 0x92
n = main.Node()
assert [d for a, d in I2C.log if a == 0x62] == [
    b"\x3f\x86",
    b"\x24\x16\x00\x00" + bytes([crc8(b"\x00\x00")]),
    b"\x21\xb1",
]
assert n.co2.fresh_air() == -37
n.tick()
assert not sent and net["asked"] and len(n.queue) == 1
net["up"] = True
fail["on"] = True
n.tick()
assert len(n.queue) == 2 and n.mqtt is None
fail["on"] = False
n.tick()
assert not n.queue
rows = [json.loads(m) for t, m in sent if t.endswith("air")]
assert (
    len(rows) == 3
    and abs(rows[0]["t"] - 21.5) < 0.01
    and rows[0]["co2"] == 612
    and abs(rows[0]["leaf"] - 20.25) < 0.02
)
# the network is gone for three minutes, while the clock wraps
net["up"] = False
for _ in range(3):
    n.tick()
    clock["ms"] += 60000
net["up"] = True
sent.clear()
n.tick()
ages = [json.loads(m)["age"] for t, m in sent if t.endswith("air")]
assert ages == [180, 120, 60, 0], ages
# a refused password must not stop the program
fail["on"], fail["how"] = True, ValueError("MQTTException(5,)")
n.tick()
assert len(n.queue) == 1 and n.mqtt is None
fail["on"] = False
# a long queue on a slow network: the watchdog has to be fed in between
net["up"] = False
for _ in range(500):
    n.tick()
    I2C.log.clear()
net["up"], fail["slow"] = True, 900
sent.clear()
before = clock["ms"]
n.tick()
assert len(n.queue) > 480 and clock["ms"] - before < 12000
fail["slow"] = 20
n.tick()
assert not n.queue and len(sent) == 502
fail["slow"] = 0
I2C.dead = {0x62}
n.tick()
r = json.loads(sent[-1][1])
assert "co2" not in r and r["errors"] and "t" in r
I2C.dead = set()
I2C.rh = 99
I2C.log.clear()
n.tick()
assert (0x44, b"\x39") in I2C.log
print("climate node OK, last message:", sent[-1][1])
