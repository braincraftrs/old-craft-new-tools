"""A slow dawn before sunrise, so that the hens' day stays long. ESP32."""
import time
from machine import Pin, PWM
import sun

TARGET = 14.0        # hours of light, from lamp-on to sunset
FADE = 20            # minutes from dark to full
FULL = 1023          # the brightest the lamp may get, 1023 at most
lamp = PWM(Pin(26), freq=1000, duty=0)


def plan(day):
    """(on, off) as hours of the clock, or None if the day is long enough.
    The lamp only ever lights the morning. The evening is left to dusk."""
    up, down = sun.sun(day)
    if up is None or down - up >= TARGET:
        return None                  # no sun at all, or plenty of it
    return down - TARGET, up + 0.5


def level(day, hour):
    """How bright the lamp should be now, from 0 to FULL."""
    p = plan(day)
    if p is None or not p[0] <= hour < p[1]:
        return 0
    part = min(1.0, (hour - p[0]) * 60 / FADE)
    return int(FULL * part)


def run(tell=print):
    told = False
    try:
        while True:
            when = sun.now()
            if when:
                lamp.duty(level(*when))
            else:
                lamp.duty(0)             # no clock, no light
                if not told:
                    told = tell("LAMP: the clock isn't set, so no light"
                                ) is not False
            time.sleep(30)
    finally:
        lamp.duty(0)
