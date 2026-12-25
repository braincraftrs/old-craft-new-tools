"""Six kinds of weather and three faults, run through ch21/climate.py."""
import sys
sys.path[:0] = ["test", "ch21"]
import fakes, climate

if __name__ == "__main__":
    for name, air in (("spring night", (12.0, 65.0)),
                      ("wet November", (6.0, 88.0)),
                      ("frosty and shut tight", (-4.0, 92.0)),
                      ("frosty and aired", (-4.0, 70.0)),
                      ("July afternoon", (31.0, 45.0)),
                      ("heatwave", (36.5, 40.0))):
        fakes.I2C.air = air
        t, rh = climate.read()
        print("%-21s %5.1f C %3.0f%%  %s"
              % (name, t, rh, climate.advice(t, rh)))
    fakes.I2C.garble = lambda six: [six[0] ^ 64] + six[1:]
    print("%-21s %s" % ("one bit garbled", climate.advice(*climate.read())))
    fakes.I2C.garble = None
    fakes.I2C.broken = True
    print("%-21s %s" % ("cable pulled out", climate.advice(*climate.read())))
    # the example from the sensor's data sheet
    assert climate.check(b"\xbe\xef") == 0x92
    # the whole program, through a cable that comes off and air so dry
    # that the sensor says 0 per cent: it must go on, whatever comes
    said = []

    def tick(t):
        fakes.I2C.broken = 1000 < t < 2000
        fakes.I2C.air = (20.0, 0.0 if t > 3000 else 50.0)
        if t > 6000:
            raise KeyboardInterrupt
    fakes.I2C.broken = False
    fakes.clock.now, fakes.clock.tick = 0.0, tick
    try:
        climate.run(tell=said.append)
    except KeyboardInterrupt:
        pass
    assert len(said) == 10 and sum("SENSOR" in x for x in said) == 2
