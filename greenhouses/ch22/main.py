"""Climate node: measure every minute, send, and never hang."""
import gc, json, time
import machine, network
from machine import I2C, Pin, WDT
from umqtt.simple import MQTTClient
from sensirion import SHT45, SCD41
from mlx90614 import MLX90614
import config

QUEUE_LIMIT = 500                            # about 8 hours of minutes

def attempt(name, read, row, errors):
    """One broken sensor must not silence the others."""
    try:
        row.update(read())
    except Exception as error:
        errors.append("%s: %s" % (name, error))

class Node:
    def __init__(self):
        i2c = I2C(0, scl=Pin(9), sda=Pin(8), freq=50_000)
        self.air, self.co2, self.ir = SHT45(i2c), SCD41(i2c), MLX90614(i2c)
        self.fan = Pin(4, Pin.OUT, value=1)  # pulls air past the sensors
        self.queue, self.mqtt = [], None
        self.wifi = network.WLAN(network.STA_IF)
        self.wifi.active(True)
        try:
            self.co2.start()
        except OSError:
            pass                             # reported at the first read

    def measure(self):
        row, errors = {"up": time.ticks_ms()}, []
        attempt("air", lambda: dict(zip(("t", "rh"), self.air.read())),
                row, errors)
        attempt("co2", lambda: {"co2": self.co2.read()[0]}, row, errors)
        attempt("leaf", lambda: {"leaf": self.ir.leaf()}, row, errors)
        if row.get("rh", 0) > 97:
            attempt("heater", lambda: self.air.dry_out() or {}, row, errors)
        if errors:
            row["errors"] = errors
        return row

    def send(self):
        if not self.wifi.isconnected():
            self.wifi.connect(config.SSID, config.PASSWORD)
            return
        if self.mqtt is None:
            self.mqtt = MQTTClient(
                config.NAME, config.BROKER, user=config.USER,
                password=config.MQTT_PASSWORD, keepalive=180)
            topic = "house/%s/status" % config.NAME
            self.mqtt.set_last_will(topic, b"dead", retain=True)
            self.mqtt.connect()
            self.mqtt.publish(topic, b"alive", retain=True)
        start = now = time.ticks_ms()        # ten seconds, then the dog
        while self.queue and time.ticks_diff(now, start) < 10_000:
            age = time.ticks_diff(now, self.queue[0]["up"]) // 1000
            line = json.dumps(dict(self.queue[0], age=age))
            self.mqtt.sock.settimeout(10)    # no answer is an error, too
            self.mqtt.publish("house/%s/air" % config.NAME, line, qos=1)
            self.queue.pop(0)                # only after it was accepted
            now = time.ticks_ms()

    def tick(self):
        self.queue.append(self.measure())
        self.queue = self.queue[-QUEUE_LIMIT:]
        try:
            self.send()
        except Exception as error:
            print("not sent:", repr(error))
            self.mqtt = None                 # reconnect next time
            gc.collect()                     # closes the old connection

def main():
    dog = WDT(timeout=30_000)                # reboots a frozen board
    node = Node()
    while True:
        start = time.ticks_ms()
        node.tick()
        while time.ticks_diff(time.ticks_ms(), start) < 60_000:
            dog.feed()
            time.sleep_ms(200)

if __name__ == "__main__":
    main()
