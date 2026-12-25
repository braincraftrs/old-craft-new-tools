"""Reads temperature and damp where the hens sleep. Runs on an ESP32."""
import time
from math import log
from machine import I2C, Pin

HOT, DANGER = 29, 35             # degrees C
DAMP = 80                        # per cent
i2c = I2C(0, scl=Pin(22), sda=Pin(21), freq=50000)   # slow: a long cable


def check(two):
    """The check number that belongs to two bytes from the sensor."""
    c = 0xFF
    for byte in two:
        c ^= byte
        for _ in range(8):
            c = (c << 1 ^ 0x31 if c & 0x80 else c << 1) & 0xFF
    return c


def read():
    """Degrees C and per cent of damp, or (None, None) without a sensor."""
    try:
        i2c.writeto(0x44, b"\x24\x00")       # SHT31: measure once
        time.sleep_ms(20)
        d = i2c.readfrom(0x44, 6)
    except OSError:
        return None, None
    if check(d[0:2]) != d[2] or check(d[3:5]) != d[5]:
        return None, None                    # garbled on the way
    t = -45 + 175 * (d[0] * 256 + d[1]) / 65535
    rh = 100 * (d[3] * 256 + d[4]) / 65535
    return t, rh


def dew_point(t, rh):
    """The temperature at which this air starts to wet the walls."""
    a = log(max(rh, 1) / 100) + 17.62 * t / (243.12 + t)
    return 243.12 * a / (17.62 - a)


def advice(t, rh):
    if t is None:
        return "SENSOR: no reading, check the cable"
    if t >= DANGER:
        return "DANGER: heat. Shade, water, moving air"
    if t >= HOT:
        return "HOT: open everything, fresh water"
    if t <= 0 and rh >= DAMP:
        return "COLD AND DAMP: frostbite weather, more air"
    if rh >= DAMP:
        return "DAMP: open the vents, find the wet litter"
    return "fine"


def run(every=600, tell=print):
    while True:
        t, rh = read()
        if t is None:
            tell(advice(t, rh))
        else:
            tell("%.1f C  %.0f%%  dew point %.1f C  %s"
                 % (t, rh, dew_point(t, rh), advice(t, rh)))
        time.sleep(every)
