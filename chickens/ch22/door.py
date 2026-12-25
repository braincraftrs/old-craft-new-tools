"""Opens the coop door after sunrise and lowers it at dusk. ESP32."""
import time
from machine import Pin
import sun

UP = Pin(25, Pin.OUT, value=0)       # motor winds the cord in
DOWN = Pin(26, Pin.OUT, value=0)     # motor lets the cord out
TOP = Pin(32, Pin.IN, Pin.PULL_UP)       # 0 when the door is fully open
BOTTOM = Pin(33, Pin.IN, Pin.PULL_UP)    # 0 when the door is fully shut
TRAVEL = 20              # seconds: the longest the motor may run
AFTER_SUNRISE = 0.5      # hours: wait until it is properly light
DUSK = -6                # shut when the sun is 6 degrees below the edge
EARLIEST, LATEST = 4.0, 23.0     # never open before or after these hours
TRIES, WAIT = 3, 60      # when something is in the way


def stop():
    UP.off()
    DOWN.off()


def move(motor, switch, longest):
    """Runs the motor until the switch closes. False if it never does."""
    stop()
    waited = 0
    try:
        motor.on()
        while switch.value() and waited < longest:
            time.sleep(0.1)
            waited += 0.1
    finally:
        stop()                       # also when something goes wrong
    return switch.value() == 0


def open_door():
    return move(UP, TOP, TRAVEL)


def shut_door():
    """Lowers the door. If it doesn't arrive, lifts it and tries again."""
    for n in range(TRIES):
        if move(DOWN, BOTTOM, TRAVEL):
            return True
        move(UP, TOP, 2 * TRAVEL)    # wind in the slack, then lift
        time.sleep(WAIT)
    return False


def wanted(day, hour):
    """Should the door be open at this moment?"""
    light, _ = sun.sun(day)
    _, dark = sun.sun(day, dip=DUSK)
    if light is None:                # a day on which the sun never rises
        return False
    return (max(light + AFTER_SUNRISE, EARLIEST) <= hour
            < min(dark, LATEST))


FAULT = {"clock": "DOOR: the clock isn't set. I won't move",
         "open": "DOOR: didn't open. Let the hens out",
         "shut": "DOOR: can't shut. Go and look, now"}


def run(tell=print):
    before = news = None
    while True:
        when = sun.now()
        if when is None:
            want, ok = "clock", False
        else:
            want = "open" if wanted(*when) else "shut"
            ok = (TOP if want == "open" else BOTTOM).value() == 0
            if not ok and before != (want, False):   # not after a failure
                ok = open_door() if want == "open" else shut_door()
        if (want, ok) != before:
            before = want, ok
            news = "DOOR: " + want if ok else FAULT[want]
        if news and tell(news) is not False:
            news = None              # it got through, so say it only once
        time.sleep(60)
