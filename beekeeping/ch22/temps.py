"""Three temperature probes in one hive, MicroPython."""
import json, time
import ds18x20, machine, onewire
from machine import Pin

# Run scan.py from Chapter 21, warm one probe at a time in your hand,
# and write down which address is which.
NAMES = {
    "28aa01": "nest",       # between the two middle frames
    "28aa02": "edge",       # beside the outermost frame
    "28aa03": "outside",    # in the shade, under the floor
}
OFFSET = {"nest": 0.0, "edge": 0.0, "outside": 0.0}   # from the ice bath
# The ESP32 counts its seconds from 2000, computers from 1970.
SHIFT = 946_684_800 if time.gmtime(0)[0] == 2000 else 0

def read_all(pin=27):
    bus = ds18x20.DS18X20(onewire.OneWire(Pin(pin)))
    roms = bus.scan()
    bus.convert_temp()
    time.sleep_ms(750)
    row = {}
    for rom in roms:
        key = "".join("%02x" % b for b in rom)
        name = NAMES.get(key, key)
        try:
            value = bus.read_temp(rom)
        except Exception:            # broken cable, bad checksum
            continue
        if value == 85.0:            # power-on value, not a reading
            continue
        row[name] = round(value + OFFSET.get(name, 0), 2)
    return row

def run(minutes=15):
    try:
        row = read_all()
        row["t"] = time.time() + SHIFT
        with open("temps.jsonl", "a") as f:
            f.write(json.dumps(row) + "\n")
        print(row)
    except Exception as error:       # no probe answers, or no room left
        print("nothing saved:", error)
    machine.deepsleep(minutes * 60_000)

if __name__ == "__main__":
    run()
