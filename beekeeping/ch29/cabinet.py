"""Controller for a honey warming cabinet. Safe by default."""

class Cabinet:
    """Call step() once a second. It returns True for heater on."""

    def __init__(self, target=38.0, band=0.5, top=45.0,
                 longest=12 * 3600):
        self.target, self.band = target, band
        self.top, self.longest = top, longest
        self.heating = False
        self.fault = None
        self.last_good = 0
        self.on_since = None
        self.warm_from = None

    def step(self, now, temp):
        if self.fault:
            return False                 # stays off until a person looks
        if temp is None or not -10 < temp < 80:
            if now - self.last_good > 10:
                return self.stop("sensor lost")
            return self.heating
        self.last_good = now
        if temp >= self.top:
            return self.stop("too hot")
        if self.heating:
            if temp >= self.target + self.band:
                self.heating = False
            elif now - self.on_since > 1800:
                if temp - self.warm_from < 0.5:
                    return self.stop("heats but doesn't get warmer")
                self.on_since, self.warm_from = now, temp
        elif temp <= self.target - self.band:
            self.heating = True
            self.on_since, self.warm_from = now, temp
        if now > self.longest:
            return self.stop("finished")
        return self.heating

    def stop(self, why):
        self.fault, self.heating = why, False
        return False
