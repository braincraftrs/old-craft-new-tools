"""Record ten seconds of hive sound to a file, MicroPython."""
from machine import I2S, Pin

RATE = 8000                # enough for sounds up to 4 kHz

def record(path, seconds=10):
    mic = I2S(0, sck=Pin(14), ws=Pin(15), sd=Pin(32), mode=I2S.RX,
              bits=32, format=I2S.MONO, rate=RATE, ibuf=16_000)
    block = bytearray(4096)              # 1024 samples of 32 bits
    try:
        for _ in range(3):               # the first blocks are a click
            mic.readinto(block)
        left = RATE * seconds
        with open(path, "wb") as f:
            while left > 0:
                n = mic.readinto(block)
                small = bytearray(n // 2)
                for i in range(0, n // 4):       # keep the top 16 bits
                    small[2 * i] = block[4 * i + 2]
                    small[2 * i + 1] = block[4 * i + 3]
                f.write(small)
                left -= n // 4
    finally:
        mic.deinit()                     # also switches the clock off
