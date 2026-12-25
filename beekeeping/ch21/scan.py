"""First program on a new board: blink, then list what is connected."""
from machine import I2C, Pin
import time
import ds18x20, onewire

LED, SDA, SCL, ONE_WIRE = 2, 21, 22, 27
KNOWN = {0x44: "SHT4x humidity", 0x48: "ADS1115 analogue input",
         0x68: "clock or motion sensor", 0x76: "BME280 pressure"}

def blink(times=3):
    led = Pin(LED, Pin.OUT)
    for _ in range(times):
        led(1)
        time.sleep_ms(200)
        led(0)
        time.sleep_ms(200)

def report():
    bus = I2C(0, sda=Pin(SDA), scl=Pin(SCL), freq=100_000)
    for address in bus.scan():
        print("I2C", hex(address), KNOWN.get(address, "unknown"))
    probes = ds18x20.DS18X20(onewire.OneWire(Pin(ONE_WIRE)))
    for rom in probes.scan():
        print("1-Wire", "".join("%02x" % b for b in rom))

blink()
report()
