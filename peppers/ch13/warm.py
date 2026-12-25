"""Keeps a 12 V heat mat at soil temperature. Runs on an ESP32."""
import time
from machine import Pin, WDT
import ds18x20
import onewire

TARGET, BAND = 28.0, 0.5         # degrees C
TOO_HOT = 35.0                   # seeds die above this for long
heater = Pin(26, Pin.OUT, value=0)
bus = ds18x20.DS18X20(onewire.OneWire(Pin(27)))


def soil():
    """One reading, or None if the probe is missing or talks nonsense."""
    try:
        probes = bus.scan()
        bus.convert_temp()
        time.sleep_ms(750)
        t = bus.read_temp(probes[0])
    except Exception:
        return None
    return t if -10 < t < 60 and t != 85.0 else None


def decide(t, on):
    if t is None or t > TOO_HOT:
        return False             # no knowledge, no heat
    if t < TARGET - BAND:
        return True
    if t > TARGET + BAND:
        return False
    return on                    # inside the band: leave it alone


def run():
    on = False
    dog = WDT(timeout=60_000)    # restarts the board if the program hangs
    try:
        while True:
            dog.feed()
            t = soil()
            on = decide(t, on)
            heater.value(on)
            print(t, "heating" if on else "off")
            time.sleep(20)
    finally:
        heater.value(0)          # also when you stop it or it breaks
