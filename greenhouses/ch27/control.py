"""The brain: turns measurements into settings. No hardware in here,
so every line can be tested on the simulated house."""

class Hysteresis:
    """On below `low`, off above `high`, unchanged in between."""
    def __init__(self, low, high):
        self.low, self.high, self.on = low, high, False

    def step(self, value):
        if value < self.low:
            self.on = True
        elif value > self.high:
            self.on = False
        return self.on

class PI:
    """Proportional plus integral, output between 0 and 1."""
    def __init__(self, band, minutes):
        self.band, self.minutes = band, minutes
        self.sum = 0.0

    def step(self, error, dt):
        """error: how far above target; dt in seconds."""
        p = error / self.band
        wanted = p + self.sum
        if 0 < wanted < 1 or (wanted >= 1) != (error > 0):
            self.sum += p * dt / 60 / self.minutes   # no wind-up
        self.sum = min(1.0, max(-1.0, self.sum))
        return min(1.0, max(0.0, p + self.sum))

class Climate:
    """Heat, vent, fog and screen for one house."""
    def __init__(self, day=20, night=14, vent_at=23, dry_from=0.25,
                 fog_above=1.3, heater=12000, fog_rate=4.0):
        self.day, self.night, self.vent_at = day, night, vent_at
        self.dry_from, self.fog_above = dry_from, fog_above
        self.heater, self.fog_rate = heater, fog_rate
        self.vents = PI(band=6.0, minutes=20)
        self.heat = Hysteresis(night - 0.4, night + 0.4)
        self.mist = Hysteresis(-fog_above, -fog_above + 0.4)

    def step(self, t, vpd, out, light, dt=20):
        """light: 0 to 1, from the sensor. Returns settings."""
        t_out, _, _, wind = out
        target = self.night + (self.day - self.night) * min(1, light * 4)
        self.heat.low, self.heat.high = target - 0.4, target + 0.4
        vent = self.vents.step(t - self.vent_at, dt)
        if vpd < self.dry_from and t_out < t - 2:
            vent = max(vent, 0.08)                 # swap damp air
        if wind > 12:
            vent = min(vent, 0.1)                  # storm beats comfort
        heat = self.heat.step(t) and vent < 0.15
        fog = self.mist.step(-vpd) and light > 0.1
        return {"vent": vent, "heat": self.heater * heat,
                "fog": self.fog_rate * fog,
                "screen": 1 if light < 0.01 and t_out < 8 else 0}
