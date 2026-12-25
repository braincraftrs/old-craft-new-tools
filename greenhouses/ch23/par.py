"""Quantum sensor on an ADS1115 converter, plus the daily light sum."""
from time import sleep_ms

class ADS1115:
    """16-bit converter on I2C. Range 2.048 V, one shot at a time."""
    def __init__(self, i2c, address=0x48):
        self.i2c, self.address = i2c, address

    def volts(self, channel):
        config = 0x8000 | (4 + channel) << 12 | 0x0500 | 0x0083
        self.i2c.writeto(self.address,
                         bytes([1, config >> 8, config & 0xFF]))
        sleep_ms(9)                          # 128 samples per second
        raw = self.i2c.readfrom_mem(self.address, 0, 2)
        n = raw[0] << 8 | raw[1]
        return (n - 65536 if n & 0x8000 else n) * 2.048 / 32768

class LightSum:
    """Adds up micromoles per second into moles per day."""
    def __init__(self, umol_per_volt):
        self.scale, self.total = umol_per_volt, 0.0
        self.day, self.last = None, None

    def add(self, volts, now, day):
        """now in seconds, day any number that changes at midnight."""
        if day != self.day:
            self.day, self.total = day, 0.0
        ppfd = max(0.0, volts * self.scale)
        if self.last is not None and 0 < now - self.last < 600:
            self.total += ppfd * (now - self.last) / 1e6
        self.last = now
        return ppfd, self.total
