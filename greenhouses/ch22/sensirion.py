"""SHT45 air sensor and SCD41 CO2 sensor. MicroPython, I2C."""
from time import sleep_ms

def crc8(data):
    crc = 0xFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = (crc << 1) ^ 0x31 if crc & 0x80 else crc << 1
            crc &= 0xFF
    return crc

def words(raw):
    """Both chips send pairs of bytes, each with a checksum."""
    out = []
    for i in range(0, len(raw), 3):
        if crc8(raw[i:i + 2]) != raw[i + 2]:
            raise OSError("bad checksum, look at the cable")
        out.append(raw[i] << 8 | raw[i + 1])
    return out

class SHT45:
    def __init__(self, i2c, address=0x44):
        self.i2c, self.address = i2c, address

    def read(self, command=0xFD, wait=10):
        self.i2c.writeto(self.address, bytes([command]))
        sleep_ms(wait)
        t, rh = words(self.i2c.readfrom(self.address, 6))
        rh = -6 + 125 * rh / 65535
        return -45 + 175 * t / 65535, max(0, min(100, rh))

    def dry_out(self):
        """One second of heat drives off dew. Skip the next reading."""
        self.read(command=0x39, wait=1100)

class SCD41:
    def __init__(self, i2c, address=0x62):
        self.i2c, self.address = i2c, address

    def send(self, command, value=None):
        data = bytes([command >> 8, command & 0xFF])
        if value is not None:
            v = bytes([value >> 8, value & 0xFF])
            data += v + bytes([crc8(v)])
        self.i2c.writeto(self.address, data)

    def start(self):
        self.stop()
        self.send(0x2416, 0)                 # no self-calibration
        sleep_ms(1)
        self.send(0x21B1)                    # a new value every 5 s

    def stop(self):
        self.send(0x3F86)
        sleep_ms(500)

    def fresh_air(self, ppm=430):
        """Call outside, after ten minutes in moving air."""
        self.stop()
        self.send(0x362F, ppm)
        sleep_ms(400)
        shift = words(self.i2c.readfrom(self.address, 3))[0]
        self.start()
        return shift - 0x8000                # how wrong it was

    def pressure(self, hpa):
        self.send(0xE000, int(hpa))          # needed above 500 m or so

    def ready(self):
        self.send(0xE4B8)
        sleep_ms(1)
        return words(self.i2c.readfrom(self.address, 3))[0] & 0x7FF

    def read(self):
        self.send(0xEC05)
        sleep_ms(1)
        co2, t, rh = words(self.i2c.readfrom(self.address, 9))
        return co2, -45 + 175 * t / 65535, 100 * rh / 65535
