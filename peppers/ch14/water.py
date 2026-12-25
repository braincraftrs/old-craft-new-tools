"""Waters one pot, and refuses to flood the flat. Runs on an ESP32."""
import time
from machine import ADC, Pin

DRY, WET = 2650, 1180            # millivolts, from your own calibration
START, STOP = 35, 60             # percent
DOSE, SOAK = 4, 15 * 60          # seconds of pump, seconds of waiting
MAX_DOSES = 6                    # per day, whatever the sensor says

power = Pin(25, Pin.OUT, value=0)
sensor = ADC(Pin(34), atten=ADC.ATTN_11DB)   # a resistor ties 34 to GND
pump = Pin(26, Pin.OUT, value=0)


def moisture():
    """Median of nine readings, in percent. None if broken or unplugged."""
    power.on()
    time.sleep_ms(300)
    mv = sorted(sensor.read_uv() // 1000 for _ in range(9))[4]
    power.off()
    if not WET - 250 < mv < DRY + 250:
        return None
    return max(0, min(100, 100 * (DRY - mv) / (DRY - WET)))


def dose():
    try:
        pump.on()
        time.sleep(DOSE)
    finally:
        pump.off()               # also when something goes wrong


class Waterer:
    def __init__(self):
        self.today, self.watering, self.fault = 0, False, None

    def step(self, percent):
        """Returns True if it watered. Call it every SOAK seconds."""
        if percent is None:
            self.fault = "sensor"
            return False
        if percent < START:
            self.watering = True
        if percent >= STOP:
            self.watering = False
        if self.fault or not self.watering:
            return False
        if self.today >= MAX_DOSES:
            self.fault = "no effect: check tank and hose"
            return False
        dose()
        self.today += 1
        return True
