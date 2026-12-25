"""Doses fertiliser and acid, slowly and with a leash."""

class Doser:
    """Small shots, long waits, hard limits. Pumps are functions that
    run for a number of seconds."""
    def __init__(self, tank_l, pump_a, pump_b, pump_acid, alarm,
                 ec=2.0, ph=5.8, ml_per_s=1.5, daily_ml=600):
        self.tank, self.alarm = tank_l, alarm
        self.a, self.b, self.acid = pump_a, pump_b, pump_acid
        self.ec, self.ph, self.rate = ec, ph, ml_per_s
        self.left = {"food": daily_ml, "acid": daily_ml / 5}
        self.tries, self.before = 0, None

    def new_day(self, daily_ml=600):
        self.left = {"food": daily_ml, "acid": daily_ml / 5}

    def shot(self, kind, ml, *pumps):
        if ml > self.left[kind]:
            return self.stop("daily limit reached: " + kind)
        self.left[kind] -= ml
        for pump in pumps:
            pump(ml / self.rate)
        return kind

    def stop(self, why):
        self.alarm(why)
        self.tries = 99
        return "stopped"

    def step(self, ec, ph, level):
        """Call every 10 minutes, with the tank stirred in between."""
        if self.tries >= 99:
            return "stopped"
        if not (0.05 < ec < 6 and 3.5 < ph < 9.5):
            return self.stop("probe out of range")
        if level < 0.2:
            return "tank too low"
        if self.before is not None and ec < self.before + 0.02:
            self.tries += 1               # we dosed and nothing happened
            if self.tries >= 3:
                return self.stop("EC doesn't react: empty can or bad probe")
        else:
            self.tries = 0
        self.before = None
        if ec < self.ec - 0.1:            # food first, it changes pH too
            self.before = ec
            ml = min(100, (self.ec - ec) * 0.5 * 5 * self.tank * level)
            return self.shot("food", ml, self.a, self.b)
        if ph > self.ph + 0.2:
            return self.shot("acid", 0.02 * self.tank * level, self.acid)
        return "ok"
