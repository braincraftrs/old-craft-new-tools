"""Modbus master and light node against simulated hardware."""

import sys

sys.path[:0] = ["ch23", "ch24"]


class M:
    pass


t = M()
clock = [0]


def tick(ms):
    clock[0] += ms


t.sleep_ms = tick
t.ticks_ms = lambda: clock[0]
t.ticks_diff = lambda a, b: a - b
t.sleep_us = lambda us: None
sys.modules["time"] = t
import modbus

# the example every Modbus text uses: 01 03 00 00 00 0A -> C5 CD
assert modbus.crc16(bytes([1, 3, 0, 0, 0, 10])) == b"\xc5\xcd"


class Uart:
    def __init__(s, answers):
        s.a, s.buf = answers, b""

    def read(s):
        b, s.buf = s.buf[:4], s.buf[4:]
        return b or None

    def write(s, q):
        body, crc = q[:-2], q[-2:]
        assert modbus.crc16(body) == crc
        if q[0] not in s.a:
            return
        regs = s.a[q[0]]
        r = bytes([q[0], q[1], 2 * len(regs)])
        for v in regs:
            v &= 0xFFFF
            r += bytes([v >> 8, v & 255])
        s.buf = r + modbus.crc16(r)
        if s.bad:
            s.buf = s.buf[:4] + b"\x00" + s.buf[5:]

    bad = False

    def flush(s):
        pass


u = Uart({5: [276, -13, 1210]})
bus = modbus.Modbus(u, lambda v: None)
r = modbus.soil_probe(bus, 5)
assert (
    abs(r["water"] - 27.6) < 0.01
    and abs(r["t"] + 1.3) < 0.01
    and abs(r["ec"] - 1.21) < 0.001
)
for addr, bad, word in [(6, False, "no answer"), (5, True, "garbled")]:
    u.bad = bad
    try:
        modbus.soil_probe(bus, addr)
        assert False
    except OSError as e:
        assert word in str(e)
import par


class I2C:
    def writeto(s, a, d):
        s.cfg = d

    def readfrom_mem(s, a, r, n):
        return bytes([0x3E, 0x80])  # 16000


adc = par.ADS1115(I2C())
v = adc.volts(0)
assert abs(v - 1.0) < 0.001
assert adc.i2c.cfg == bytes([1, 0xC5, 0x83])
s = par.LightSum(1000)
for m in range(0, 3601, 60):
    p, dli = s.add(0.5, m, 1)
assert abs(p - 500) < 0.1 and abs(dli - 1.8) < 0.001
p, dli = s.add(0.5, 3700, 2)
assert dli < 0.1
import hx711


class Chip:  # shifts out bits on each clock
    def __init__(s, values):
        s.v, s.n = values, 0

    def clock(s, x):
        if x:
            s.n += 1

    def data(s):
        if s.n == 25:
            s.n = 0
            s.v.append(s.v.pop(0))
        if s.n == 0:
            return 0
        return (s.v[0] & 0xFFFFFF) >> (24 - s.n) & 1


c = Chip([-12345])
h = hx711.HX711(c.clock, c.data)
assert h.raw() == -12345
c = Chip([8000, 8010, 7990, 500000, 8005, 7995, 8000])
h = hx711.HX711(c.clock, c.data)
h.calibrate(2000, 0, 4000)
assert abs(h.grams() - 4000) < 5
print("soil probe and light sum OK:", r, "after one hour", round(1.8, 2))
