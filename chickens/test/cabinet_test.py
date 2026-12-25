"""Four pretend days in the cabinet, run through ch30/cabinet.py."""
import sys
sys.path[:0] = ["test", "ch21", "ch30"]
import fakes, cabinet


def spell(name, room, hours, watch, with_fan=True):
    """The trays give off damp. A running fan swaps it for room air."""
    rh, t, fan_minutes, top = 70.0, room, 0, 0.0
    for minute in range(hours * 60):
        fakes.I2C.air = (t, rh)
        a, b = cabinet.read()
        on = cabinet.fan_on(a, b, minute % 60) and with_fan
        rh = min(99.0, rh + 0.25) if not on else max(55.0, rh - 1.0)
        t += ((room + (0.0 if on else 2.0)) - t) / 30
        fan_minutes += on
        top = max(top, rh)
        said = watch.note(a, b, 1 / 60)
    print("%-23s fan on %3d%% of the time, damp up to %2d%%"
          % (name, 100 * fan_minutes / (hours * 60), top))
    print("    " + said)


if __name__ == "__main__":
    w = cabinet.Watch()
    spell("room at 20 C, one day", 20.0, 24, w)
    spell("room at 12 C, one day", 12.0, 24, w)
    spell("room at 26 C, one day", 26.0, 24, w)
    w = cabinet.Watch()
    spell("20 C, the fan has died", 20.0, 24, w, with_fan=False)
    fakes.I2C.broken = True
    t, rh = cabinet.read()
    assert cabinet.fan_on(t, rh, 30) is True
    print("sensor unplugged")
    print("    " + w.note(t, rh, 0))
    # the whole program, for two days: a warm day, a cool one, and then
    # somebody stops it. The fan must be on when it ends
    fakes.I2C.broken, said = False, []

    def tick(t):
        fakes.I2C.air = (26.0 if t < 86400 else 18.0, 60.0)
        if t > 3 * 86400 + 1800:
            assert cabinet.fan.value() == 0      # good air: it rests
            raise KeyboardInterrupt
    fakes.clock.now, fakes.clock.tick = 0.0, tick
    try:
        cabinet.run(tell=said.append)
    except KeyboardInterrupt:
        pass
    assert cabinet.fan.value() == 1
    assert [x[:4] for x in said] == ["MOUL", "fine"], said
