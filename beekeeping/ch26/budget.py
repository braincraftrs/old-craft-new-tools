"""How long does the battery last, and how big must the panel be?"""

def average_ma(sleep_ma, tasks, every_s):
    """tasks: (milliamps, seconds) for everything done per wake-up."""
    work = sum(ma * s for ma, s in tasks)
    awake = sum(s for _, s in tasks)
    return (work + sleep_ma * (every_s - awake)) / every_s

def days(capacity_mah, ma, usable=0.7):
    """usable: what remains after frost, ageing and self-discharge."""
    return capacity_mah * usable / (24 * ma)

def panel_watts(ma, volts, sun_hours, losses=0.5):
    """Panel for an average day. sun_hours: hours of full sun."""
    return ma * volts * 24 / 1000 / (sun_hours * losses)

SENSE = (30, 2.5)            # processor, HX711, probe
WIFI = (120, 6)              # join, send, wait
LORA = (45, 2.5)             # send, listen for an answer
CELL = (150, 35)             # register, send, log off

if __name__ == "__main__":
    print("3,000 mAh cell, a reading every 15 minutes")
    for name, sleep, tasks in [
            ("dev board with power light, Wi-Fi", 10, [SENSE, WIFI]),
            ("good board, Wi-Fi", 0.05, [SENSE, WIFI]),
            ("good board, LoRa", 0.05, [SENSE, LORA]),
            ("good board, mobile network", 0.05, [SENSE, CELL])]:
        ma = average_ma(sleep, tasks, 900)
        print(f"{name:34}{ma:6.2f} mA {days(3000, ma):6.0f} days")
    ma = average_ma(0.05, [SENSE, CELL], 900)
    print(f"panel for the last one in December: "
          f"{panel_watts(ma, 3.7, 0.7):.1f} W")
