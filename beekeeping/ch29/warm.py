"""Main loop of the warming cabinet, MicroPython."""
import time
import ds18x20, onewire
from machine import Pin, WDT
from cabinet import Cabinet

heater = Pin(23, Pin.OUT, value=0)       # off before anything else
button = Pin(22, Pin.IN, Pin.PULL_UP)    # to ground when pressed
bus = ds18x20.DS18X20(onewire.OneWire(Pin(27)))

def warmest():
    """Two probes, and the higher one counts. None if one is missing."""
    try:
        roms = bus.scan()
        bus.convert_temp()
        time.sleep_ms(750)
        values = [bus.read_temp(rom) for rom in roms]
        return max(values) if len(values) == 2 else None
    except Exception:
        return None

def main():
    while button():                      # also after a power cut
        time.sleep_ms(50)
    box = Cabinet(target=38)
    dog = WDT(timeout=5000)              # restarts a program that hangs
    start = time.ticks_ms()
    seconds = 0
    while True:
        dog.feed()
        passed = time.ticks_diff(time.ticks_ms(), start) // 1000
        start = time.ticks_add(start, passed * 1000)
        seconds += passed
        heater(1 if box.step(seconds, warmest()) else 0)
        if box.fault:
            print("stopped:", box.fault)

if __name__ == "__main__":
    main()
