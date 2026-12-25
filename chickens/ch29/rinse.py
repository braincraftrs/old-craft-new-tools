"""Rinses the sprout trays, and stops if the water doesn't drain. ESP32."""
import time
from machine import Pin

pump = Pin(26, Pin.OUT, value=0)
puddle = Pin(27, Pin.IN, Pin.PULL_UP)    # float switch: 0 = water stands
EVERY = 6            # hours between rinses
SECONDS = 40         # how long the pump runs each time
DRAIN = 20           # minutes the trays get to drain
MAX_A_DAY = 6        # rinses, whatever else happens


def rinse():
    try:
        pump.on()
        time.sleep(SECONDS)
    finally:
        pump.off()                   # also when something goes wrong


class Rinser:
    def __init__(self):
        self.last = None             # hour of the last rinse
        self.today = 0
        self.fault = None

    def step(self, hour):
        """Call it every minute or so. Returns True if it rinsed."""
        if hour < 0.05:
            self.today = 0                       # a new day
        since = None if self.last is None else (hour - self.last) % 24
        if puddle.value() == 0 and (since is None or since * 60 > DRAIN):
            self.fault = "water stands in the tray: drain blocked"
        if self.fault:
            return False                         # a person must look
        if since is not None and since < EVERY:
            return False
        if self.today >= MAX_A_DAY:
            return False
        rinse()
        self.last, self.today = hour, self.today + 1
        return True


def run(tell=print):
    rinser = Rinser()
    while not rinser.fault:
        t = time.localtime()
        rinser.step(t[3] + t[4] / 60)
        time.sleep(60)
    while tell("RINSING STOPPED: " + rinser.fault) is False:
        time.sleep(60)               # until it gets through
