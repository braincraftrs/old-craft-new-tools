"""Pretend hardware, so that the programs for the ESP32 run on a laptop.

Works with ordinary Python and with MicroPython for the desktop. Import it
before the program you want to test: it puts a pretend clock and pretend
pins in the place of the real ones.
"""
import sys


DAYS = 9862                     # from 1 January 2000 to 1 January 2027


class Clock:
    """Time that only moves when a program sleeps. The test starts on
    1 January 2027 at midnight, world time. Like the clock of a real
    ESP32 it counts seconds from the year 2000, and until somebody sets
    it (is_set = False), it believes that it is the year 2000."""
    def __init__(self):
        self.now = 0.0          # seconds since the start of the test
        self.tick = None        # called after every sleep, to move the world
        self.is_set = True

    def sleep(self, s):
        self.now += s
        if self.tick:
            self.tick(self.now)

    def sleep_ms(self, ms):
        self.sleep(ms / 1000)

    def sleep_us(self, us):
        pass

    def time(self):
        return int(self.now) + (DAYS * 86400 if self.is_set else 0)

    def gmtime(self, t=None):
        """Only year, hour, minute, second and day of the year count."""
        t = self.time() if t is None else t
        day, left = t // 86400, t % 86400
        year = 2000
        if day >= 366:
            year, day = 2027 + (day - DAYS) // 365, (day - DAYS) % 365
        return (year, 1, 1, left // 3600, left % 3600 // 60, left % 60,
                0, day + 1)

    localtime = gmtime          # an ESP32 knows no time zones

    def ticks_ms(self):
        return int(self.now * 1000)

    def ticks_diff(self, a, b):
        return a - b


clock = Clock()


class Pin:
    IN, OUT, PULL_UP = 0, 1, 2
    pins = {}

    def __init__(self, n, mode=0, pull=None, value=0):
        self.n, self.v = n, value
        self.read = None        # tests put a function here for inputs
        self.log = []           # (time, value) for every change
        self.hook = None        # called with every value that is written
        Pin.pins[n] = self

    def value(self, v=None):
        if v is None:
            return self.read() if self.read else self.v
        if self.hook:
            self.hook(int(v))
        if int(v) != self.v and not self.hook:
            self.log.append((clock.now, int(v)))
        self.v = int(v)

    def on(self):
        self.value(1)

    def off(self):
        self.value(0)

    def seconds_on(self):
        """How long the pin has been on in all, up to now."""
        total, since = 0.0, None
        for t, v in self.log:
            if v and since is None:
                since = t
            if not v and since is not None:
                total, since = total + t - since, None
        return total + (clock.now - since if since is not None else 0)


class PWM:
    """A pin that is dimmed: duty runs from 0 (off) to 1023 (full)."""
    def __init__(self, pin, freq=1000, duty=0):
        self.pin, self.d = pin, duty

    def duty(self, d=None):
        if d is None:
            return self.d
        self.d = d


def crc(a, b):
    """The check number of the SHT31, as its data sheet describes it."""
    c = 0xFF
    for bit in range(16):
        if bit % 8 == 0:
            c ^= (a, b)[bit // 8]
        c = ((c << 1) ^ (0x31 if c & 0x80 else 0)) & 0xFF
    return c


class I2C:
    """One SHT31 sensor at address 0x44. Set air = (degrees, per cent)."""
    air = (20.0, 60.0)
    broken = False              # True: the cable is off
    garble = None               # a function that changes the six bytes

    def __init__(self, n=0, scl=None, sda=None, freq=100000):
        pass

    def writeto(self, addr, data):
        if I2C.broken:
            raise OSError("no answer")

    def readfrom(self, addr, n):
        if I2C.broken:
            raise OSError("no answer")
        t, rh = I2C.air
        a = int((t + 45) / 175 * 65535)
        b = int(rh / 100 * 65535)
        a, b, c, d = a >> 8, a & 255, b >> 8, b & 255
        six = [a, b, crc(a, b), c, d, crc(c, d)]
        return bytes(I2C.garble(six) if I2C.garble else six)


_seed = [12345]


def noise(low, high):
    """A random-looking number between low and high. It comes out the
    same on every computer, so the tests always print the same."""
    _seed[0] = (_seed[0] * 1103515245 + 12345) % 2147483648
    return low + (high - low) * _seed[0] / 2147483648


class HX711:
    """The amplifier of a load cell, as a pretend chip on two pins.
    Set grams to a function that gives the load at this moment."""
    def __init__(self, data, sck, per_gram=420.0, zero=84000):
        self.per_gram, self.zero = per_gram, zero
        self.grams = lambda: 0.0
        self.dead = False       # True: a chip without power
        self.n = self.count = self.cur = self.high = 0
        data.read = self.bit
        sck.hook = self.pulse

    def bit(self):
        return 1 if self.dead else self.cur

    def pulse(self, v):
        if v and not self.high:             # the clock line goes up
            self.count += 1
            if self.count == 1:             # a new reading starts
                n = int(self.zero + self.grams() * self.per_gram)
                self.n = n & 0xFFFFFF
            if self.count <= 24:
                self.cur = (self.n >> (24 - self.count)) & 1
            else:                           # pulse 25 ends the reading
                self.count = self.cur = 0
        self.high = v


class Module:
    pass


machine = Module()
machine.Pin, machine.PWM, machine.I2C = Pin, PWM, I2C
machine.disable_irq, machine.enable_irq = lambda: 0, lambda state: None
sys.modules["machine"] = machine
sys.modules["time"] = clock


class WLAN:
    """A pretend Wi-Fi. Set WLAN.there = False for a router that is off.
    Like the real one, it goes on trying by itself after connect(), and
    a second connect() in the meantime is an error."""
    there = True
    asked = False

    def __init__(self, kind=0):
        pass

    def active(self, on=True):
        pass

    def connect(self, name, password):
        if WLAN.asked and not WLAN.there:
            raise OSError("Wifi Internal State Error")
        WLAN.asked = True

    def isconnected(self):
        return WLAN.asked and WLAN.there


class MQTTClient:
    """A pretend broker. What arrives is kept in MQTTClient.got."""
    got = []
    there = True

    def __init__(self, device, broker, user=None, password=None):
        self.user = user

    def connect(self, clean_session=True, timeout=None):
        if not MQTTClient.there:
            raise OSError("broker doesn't answer")
        assert self.user and timeout, "no name, or could wait for ever"

    def publish(self, topic, text, qos=0):
        MQTTClient.got.append((topic, text))

    def disconnect(self):
        pass


def _settime():
    if not WLAN.there:
        raise OSError("no network")
    clock.is_set = True


network, ntptime, umqtt, simple = Module(), Module(), Module(), Module()
network.WLAN, network.STA_IF = WLAN, 0
ntptime.settime = _settime
simple.MQTTClient = MQTTClient
umqtt.simple = simple
sys.modules["network"] = network
sys.modules["ntptime"] = ntptime
sys.modules["umqtt"] = umqtt
sys.modules["umqtt.simple"] = simple
