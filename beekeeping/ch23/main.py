"""Hive scale node: wake, measure, store, send, sleep."""
import json, os, time
import ds18x20, machine, network, ntptime, onewire
from machine import Pin
from umqtt.simple import MQTTClient
from hx711 import HX711
import config

QUEUE = "queue.jsonl"
PAUSE = 15 * 60 * 1000                   # in thousandths of a second
# The ESP32 counts its seconds from 2000, the server from 1970.
SHIFT = 946_684_800 if time.gmtime(0)[0] == 2000 else 0

def temperature():
    """The probe on the load cell. None if it doesn't answer."""
    try:
        probe = ds18x20.DS18X20(onewire.OneWire(Pin(27)))
        rom = probe.scan()[0]
        probe.convert_temp()
        time.sleep_ms(750)
        return probe.read_temp(rom)
    except Exception:
        return None

def measure():
    scale = HX711(Pin(26, Pin.OUT), Pin(25, Pin.IN))
    row = {"raw": scale.median(), "temp": temperature()}
    scale.sleep()
    return row

def connect(timeout_s=15):
    wifi = network.WLAN(network.STA_IF)
    wifi.active(True)
    if not wifi.isconnected():
        wifi.connect(config.SSID, config.PASSWORD)
    for _ in range(timeout_s * 5):
        if wifi.isconnected():
            return True
        time.sleep_ms(200)
    return False

def set_clock():
    try:
        ntptime.settime()
    except Exception:
        print("no time from the internet, keeping my own")

def send_queue(dog):
    client = MQTTClient(config.HIVE, config.BROKER,
                        user=config.HIVE, password=config.MQTT_PASSWORD)
    client.connect()
    with open(QUEUE) as f:
        for line in f:
            client.publish("hives/%s/scale" % config.HIVE,
                           line.strip(), qos=1)
            dog.feed()
    client.disconnect()
    os.remove(QUEUE)                     # only after every publish

def run():
    if machine.reset_cause() == machine.WDT_RESET:
        machine.deepsleep(PAUSE)         # it hung last time: rest first
    dog = machine.WDT(timeout=60_000)    # restarts a program that hangs
    try:
        row = measure()                  # while the radio is still off
        if time.gmtime()[0] < 2026 and connect():
            set_clock()                  # the time was lost with the power
        row["t"] = time.time() + SHIFT
        with open(QUEUE, "a") as f:      # flash first, radio second
            f.write(json.dumps(row) + "\n")
        dog.feed()
        if connect():
            set_clock()                  # it drifts while the board sleeps
            send_queue(dog)
    except Exception as error:
        print("will retry next time:", error)
    machine.deepsleep(PAUSE)

run()
