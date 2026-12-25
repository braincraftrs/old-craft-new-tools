"""A simulated seed tray in a cool room, run through ch13/warm.py."""
import sys, random
sys.path[:0] = ["test", "ch13"]
import fakes, warm

def tray(control=True, hours=24, room=19.0, seed=1):
    rng = random.Random(seed); soil = room; on = False; log = []
    for i in range(hours * 180):                     # every 20 seconds
        r = room + (-2.5 if 0 < (i / 180) % 24 < 8 else 0)
        soil += ((r - soil) / 7200 + (0.0021 if on else 0)) * 20
        fakes.DS.temp = lambda: soil + rng.gauss(0, .06)
        on = warm.decide(warm.soil(), on) if control else True
        log.append((i / 180, soil, on))
    return log

if __name__ == "__main__":
    log = tray(); late = [s for h, s, _ in log if h > 4]
    print(f"after warm-up: {min(late):.1f} to {max(late):.1f} C")
    print(f"mat on {100 * sum(o for h, _, o in log if h > 4) / len(late):.0f}% of the time")
    print(f"no controller: {tray(False)[-1][1]:.1f} C")
    assert warm.decide(None, True) is False          # probe unplugged
    assert warm.decide(36, True) is False            # overheated
    fakes.DS.temp = lambda: 85.0
    assert warm.soil() is None                       # DS18B20 power-up value
    fakes.DS.temp = lambda: 20.0
    rounds = [0]
    def nap(seconds):                                # an hour of run(), then Ctrl and C
        fakes.clock[0] += seconds; rounds[0] += 1
        if rounds[0] == 180: raise KeyboardInterrupt
    warm.time.sleep, warm.print = nap, lambda *a: None
    try: warm.run()
    except KeyboardInterrupt: pass
    assert warm.heater.value() == 0                  # stopped with Ctrl and C
    print("faults: heater off in all four cases")
    dog = fakes.WDT.last
    assert dog.longest < dog.timeout / 2             # fed in good time, every round
    print(f"watchdog: fed every {dog.longest:.0f} seconds, restarts the board after {dog.timeout:.0f}")
