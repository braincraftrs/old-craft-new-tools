"""Waters by sunlight, and corrects itself from what drains out."""

class SunWater:
    """Plants drink about 1.7 ml for every joule/cm2 of sun per m2,
    a little less when small. shot: litres per m2 per watering."""
    def __init__(self, shot=0.4, ml_per_joule=1.7, cover=1.0):
        self.shot, self.k, self.cover = shot, ml_per_joule, cover
        self.joules = 0.0
        self.given = self.drained = 0.0
        self.factor = 1.0                 # learned from the drain

    def add_sun(self, watts, seconds):
        """Outside sun in W/m2. 1 J/cm2 is 10 000 J/m2."""
        self.joules += watts * seconds / 1e4

    def due(self, hour, sunrise, sunset):
        """True when it's time for the next shot."""
        if not sunrise + 1.5 <= hour <= sunset - 1.5:
            return False                  # roots want air at night
        need = self.joules * self.k * self.cover * self.factor / 1000
        return need >= self.shot

    def watered(self, litres, drained):
        self.given += litres
        self.drained += drained
        self.joules = 0.0

    def end_of_day(self, joules_today):
        """Compare drain with the target and nudge the factor."""
        target = min(0.35, max(0.05, joules_today / 1500 * 0.25))
        if self.given:
            share = self.drained / self.given
            self.factor *= min(1.15, max(0.87, 1 + target - share))
        self.given = self.drained = 0.0
        return target
