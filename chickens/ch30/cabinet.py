"""Airs the sprouting cabinet and warns of mould weather. ESP32."""
import time
from machine import Pin
fan = Pin(25, Pin.OUT, value=1)      # a fan does no harm, so it starts on
from climate import read             # the sensor, as in Chapter 21

WARM = 22            # degrees C: above this the fan runs
WET = 80             # per cent: above this the fan runs
AIRING = 5           # minutes of fan in every hour, whatever happens
RISKY = (24, 85)     # degrees, per cent: mould weather
TOO_LONG = 12        # hours of mould weather before it says so


def fan_on(t, rh, minute):
    if t is None:
        return True                  # no sensor: keep the air moving
    return minute < AIRING or t > WARM or rh > WET


class Watch:
    """Adds up the hours in which mould grows fast."""
    def __init__(self):
        self.risky = 0.0

    def note(self, t, rh, hours):
        if t is None:
            return "SENSOR: no reading, the fan stays on"
        if t > RISKY[0] or rh > RISKY[1]:
            self.risky += hours
        else:                        # good air makes up for it slowly
            self.risky = max(0.0, self.risky - hours / 2)
        if self.risky >= TOO_LONG:
            return ("MOULD WEATHER for %d hours or more: look at every "
                    "tray, and smell it" % TOO_LONG)
        if t < 15:
            return "COLD: sprouting will take longer"
        return "fine"


def run(tell=print):
    watch, told = Watch(), "fine"
    try:
        while True:
            t, rh = read()
            minute = time.localtime()[4]
            fan.value(fan_on(t, rh, minute))
            said = watch.note(t, rh, 1 / 60)
            if minute == 0 and said != told and tell(said) is not False:
                told = said          # only what's new, on the full hour
            time.sleep(60)
    finally:
        fan.on()                     # whatever went wrong: air
