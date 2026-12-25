"""A greenhouse small enough to understand and good enough to test on."""
from air import es, water, vpd

class House:
    def __init__(self, floor=72, cover=158, volume=200, u=4.0,
                 light=0.60, leak=0.8, plants=1.0, t=15.0, rh=80):
        self.floor, self.cover, self.volume = floor, cover, volume
        self.u, self.light, self.leak = u, light, leak
        self.plants = plants            # leaf area: 0 empty, 1 full crop
        self.t, self.soil, self.w = t, t + 1, water(t, rh)

    @property
    def rh(self):
        return min(100.0, 100 * self.w / water(self.t, 100))

    @property
    def vpd(self):
        return vpd(self.t, self.rh)

    def step(self, out, dt=20, heat=0, vent=0, fog=0, screen=0,
             shade=0, lamps=0):
        """heat, lamps in W; fog in g/s; vent, screen, shade 0 to 1."""
        t_out, sun, w_out, wind = out
        sun_in = self.floor * self.light * sun * (1 - 0.5 * shade)
        sun_in = sun_in + lamps
        # 1. air exchange, in m3 per second
        warm = max(0.0, self.t - t_out) ** 0.5
        ach = self.leak + 45 * vent * (0.25 * wind + 0.12 * warm)
        flow = ach * self.volume / 3600
        # 2. water: leaves give it off, vents and cold film remove it
        leaves = self.plants * self.floor * (
            2.0e-4 * sun_in / self.floor + 0.006 * self.vpd)
        film = t_out + 0.35 * (self.t - t_out)
        drip = max(0.0, self.w - water(film, 100)) * self.cover * 0.0022
        self.w += dt / self.volume * (
            leaves + fog + flow * (w_out - self.w) - drip)
        self.w = min(self.w, water(self.t, 100))
        # 3. heat: sun and heater in, cover, air and evaporation out
        u = self.u * (1 - 0.4 * screen)
        to_soil = 6.0 * self.floor * (self.t - self.soil)
        gain = (heat + 0.75 * sun_in - u * self.cover * (self.t - t_out)
                - 1210 * flow * (self.t - t_out)
                - 2450 * (leaves + fog) + 2450 * drip * 0.5 - to_soil)
        self.t += dt * gain / 9.0e5             # air, leaves, frame
        self.soil += dt * (to_soil + 0.15 * sun_in) / 2.2e7
        return leaves

def run(house, day=100, control=None, dt=20, **weather):
    """Simulate one day. control(house, hour, out) returns settings."""
    from weather import outside
    log = []
    for k in range(86400 // dt):
        hour = k * dt / 3600
        out = outside(day, hour, **weather)
        settings = control(house, hour, out) if control else {}
        house.step(out, dt, **settings)
        if k % (600 // dt) == 0:
            log.append((hour, out[0], house.t, house.rh, house.vpd,
                        settings.get("vent", 0), settings.get("heat", 0)))
    return log
