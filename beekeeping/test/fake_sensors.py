# run with: micropython test/fake_sensors.py   (simulated chips)
import sys, os, time, json, struct
class M: pass
def mod(n, **k):
    m = M()
    for a in k: setattr(m, a, k[a])
    sys.modules[n] = m
pins = {}
class Pin:
    OUT = 1; IN = 0; PULL_UP = 2; presses = 0
    def __init__(s, n, mode=None, pull=None, value=None): s.n = n; pins.setdefault(n, []); value is not None and pins[n].append(value)
    def __call__(s, v=None):
        if v is None: Pin.presses += 1; return Pin.presses < 4
        pins[s.n].append(v)
class I2C:
    def __init__(s, *a, **k): pass
    def scan(s): return [0x44, 0x23]
TEMP = {b"\x28\xaa\x01": 34.8, b"\x28\xaa\x02": 85.0, b"\x28\xaa\x03": 12.31}
class DS:
    def __init__(s, o): pass
    def scan(s): return list(TEMP)
    def convert_temp(s): pass
    def read_temp(s, r):
        if TEMP[r] is None: raise Exception("crc")
        return TEMP[r]
slept = []; fed = []
class WDT:
    def __init__(s, timeout): pass
    def feed(s):
        fed.append(1)
        if len(fed) > 4: raise KeyboardInterrupt
class I2S:
    RX = 0; MONO = 0
    def __init__(s, *a, **k): s.n = 0; I2S.open = True
    def readinto(s, b):
        for i in range(len(b) // 4): struct.pack_into("<i", b, 4 * i, ((s.n % 200) - 100) << 16); s.n += 1
        return len(b)
    def deinit(s): I2S.open = False
mod("machine", Pin=Pin, I2C=I2C, I2S=I2S, WDT=WDT, deepsleep=slept.append)
mod("onewire", OneWire=lambda p: p); mod("ds18x20", DS18X20=DS)
sys.path[:0] = ["ch21", "ch22", "ch24", "ch29", "ch25", "ch26"]
import scan
import temps
assert temps.read_all() == {"nest": 34.8, "outside": 12.31}
TEMP[b"\x28\xaa\x03"] = None; assert temps.read_all() == {"nest": 34.8}
temps.run(); assert slept == [900000]; assert "nest" in open("temps.jsonl").read(); os.remove("temps.jsonl")
import record
record.record("/tmp/x.raw", 1); d = open("/tmp/x.raw", "rb").read()
v = struct.unpack("<%dh" % (len(d) // 2), d); assert 8000 <= len(v) < 9100 and min(v) == -100 and max(v) == 99 and v[1] - v[0] == 1 and not I2S.open, (len(v), min(v), max(v))
import warm
TEMP.clear(); TEMP[b"a"] = 20.0; TEMP[b"b"] = 21.0
try: warm.main()
except KeyboardInterrupt: pass
assert pins[23][0] == 0 and pins[23][-1] == 1 and Pin.presses == 4, pins[23]
del TEMP[b"b"]; assert warm.warmest() is None
import gate, tilt, pack
g = gate.Gate(); [g.update(*x) for x in [(1,0),(1,1),(0,1),(0,0)]]; assert g.take() == (1, 0, 0)
assert pack.unpack(pack.pack({"t": 1, "raw": -5, "battery": 3700, "temp": -1.5}))["temp"] == -1.5
print("simulated chips OK")
