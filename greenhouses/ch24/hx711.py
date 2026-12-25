"""Load cell amplifier HX711 (MicroPython). Weight in grams."""
from time import sleep_us

class HX711:
    def __init__(self, clock, data, zero=0, per_gram=1.0):
        self.clock, self.data = clock, data
        self.zero, self.per_gram = zero, per_gram
        clock(0)

    def raw(self):
        for _ in range(500_000 // 50):           # new value within 0.5 s
            if self.data() == 0:
                break
            sleep_us(50)
        else:
            raise OSError("scale doesn't answer")
        n = 0
        for _ in range(24):
            self.clock(1)
            sleep_us(1)
            self.clock(0)
            n = n << 1 | self.data()
            sleep_us(1)
        self.clock(1)                            # 25th pulse: gain 128
        sleep_us(1)
        self.clock(0)
        return n - (1 << 24) if n & 0x800000 else n

    def grams(self, count=7):
        s = sorted(self.raw() for _ in range(count))
        return (s[count // 2] - self.zero) / self.per_gram

    def calibrate(self, known_grams, empty, loaded):
        """empty, loaded: raw() without and with a known weight."""
        self.zero = empty
        self.per_gram = (loaded - empty) / known_grams
