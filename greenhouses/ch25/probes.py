"""pH and EC: from volts to numbers you can trust."""

def ph_line(v7, v4, t=25.0):
    """Two buffers give slope and centre. New probes: near 59 mV/pH."""
    slope = (v4 - v7) / 3.0                       # volts per pH step
    health = slope / (0.0001984 * (t + 273.15))   # 1.0 is perfect
    return slope, v7, health

def ph(volts, slope, v7, t_cal=25.0, t=25.0):
    now = slope * (t + 273.15) / (t_cal + 273.15)
    return 7.0 - (volts - v7) / now

def ec25(raw, cell, t):
    """Conductivity rises about 2% per degree, so refer it to 25 C."""
    return raw * cell / (1 + 0.02 * (t - 25))

def cell_constant(raw_in_1413, t):
    """Put the probe into 1.413 mS/cm solution, once a month."""
    return 1.413 * (1 + 0.02 * (t - 25)) / raw_in_1413

if __name__ == "__main__":
    slope, v7, health = ph_line(v7=0.004, v4=0.171)
    print(f"slope {slope * 1000:.1f} mV per pH, health {health:.0%}")
    print(f"tank at 0.071 V and 19 C: pH {ph(0.071, slope, v7, t=19):.2f}")
    k = cell_constant(1.352, 22)
    print(f"EC at 16 C: {ec25(1.50, k, 16):.2f} mS/cm at 25 C, "
          f"uncorrected {1.50 * k:.2f}")
