"""Decides when to wake you. Being quiet is part of the job."""

RULES = [  # name, test on the newest values, minutes, level
    ("frost", lambda v: v["t"] < 4, 5, "wake"),
    ("too hot", lambda v: v["t"] > 36, 10, "wake"),
    ("too cold for tomatoes", lambda v: v["t"] < 9, 20, "wake"),
    ("tank almost empty", lambda v: v["level"] < 0.2, 30, "tell"),
    ("leaves wet all night", lambda v: v["rh"] > 95, 240, "tell"),
    ("carbon monoxide", lambda v: v["co"] > 30, 0, "wake"),
]
SILENT = 15                                # minutes without any message
REPEAT = {"wake": 15, "tell": 720}

class Alarms:
    def __init__(self, send, rules=RULES):
        self.send, self.rules = send, rules
        self.since, self.told, self.heard = {}, {}, {}

    def heartbeat(self, node, minute):
        self.heard[node] = minute

    def seen(self, name, minute, rest=120):
        """You pressed 'I know'. Keep quiet for two hours, not longer."""
        if name != "carbon monoxide":      # this one never rests
            self.told[name] = minute + rest - REPEAT["wake"]

    def check(self, values, minute):
        """values: newest reading of everything. minute: a clock."""
        active = []
        for name, test, patience, level in self.rules:
            try:
                bad = test(values)
            except KeyError:
                continue                   # silence is handled below
            if not bad:
                if name in self.told:
                    self.send("tell", name + ": over", minute)
                self.since.pop(name, None)
                self.told.pop(name, None)
                continue
            start = self.since.setdefault(name, minute)
            if minute - start >= patience:
                active.append((name, level))
        for node, last in self.heard.items():
            name = node + " is silent"
            if minute - last >= SILENT:
                active.append((name, "wake"))
            elif self.told.pop(name, None) is not None:
                self.send("tell", name + ": over", minute)
        for name, level in active:
            last = self.told.get(name)
            if last is None or minute - last >= REPEAT[level]:
                self.told[name] = minute
                self.send(level, name, minute)

if __name__ == "__main__":
    def show(level, text, minute):
        print(f"{minute // 60:02}:{minute % 60:02}  {level:<5}{text}")
    alarms = Alarms(show)
    for minute in range(0, 420):           # one bad night
        t = 11 - 0.02 * minute if minute < 200 else 7 + (
            minute - 200) * 0.05
        values = {"t": t, "rh": 96, "level": 0.6}
        if not 300 <= minute < 330:        # router restarts itself
            alarms.heartbeat("climate1", minute)
        alarms.check(values, minute)
        if minute == 125:                  # you wake up and press OK
            alarms.seen("too cold for tomatoes", minute)
