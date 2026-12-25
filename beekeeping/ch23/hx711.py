"""HX711 load cell amplifier, MicroPython driver."""
from machine import disable_irq, enable_irq
from time import sleep_us, sleep_ms, ticks_ms, ticks_diff

class HX711:
    def __init__(self, sck, dout):
        self.sck, self.dout = sck, dout
        self.sck(0)                      # low = awake

    def read(self, timeout_ms=1000):
        start = ticks_ms()
        while self.dout():               # high = still converting
            if ticks_diff(ticks_ms(), start) > timeout_ms:
                raise OSError("HX711 not responding")
            sleep_ms(1)
        value = 0
        irq = disable_irq()              # a long pulse means "sleep"
        for _ in range(24):
            self.sck(1)
            value = (value << 1) | self.dout()
            self.sck(0)
        self.sck(1)                      # 25th pulse: channel A,
        self.sck(0)                      # gain 128 next time
        enable_irq(irq)
        return value - (1 << 24) if value & 0x800000 else value

    def median(self, n=15, discard=5):
        for _ in range(discard):         # let the input settle
            self.read()
        return sorted(self.read() for _ in range(n))[n // 2]

    def sleep(self):
        self.sck(0)
        self.sck(1)
        sleep_us(80)                     # over 60 us = power down
