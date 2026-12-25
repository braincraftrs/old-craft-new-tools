"""Decide what is worth a message. Quiet by design."""

class Alert:
    """Fires after `need` bad checks in a row, then stays silent
    until things have been fine for `calm` checks."""

    def __init__(self, name, need=3, calm=4):
        self.name, self.need, self.calm = name, need, calm
        self.bad = self.good = 0
        self.active = False

    def check(self, is_bad):
        if is_bad is None:               # no data is not good news
            return None
        if is_bad:
            self.bad, self.good = self.bad + 1, 0
        else:
            self.bad, self.good = 0, self.good + 1
        if not self.active and self.bad >= self.need:
            self.active = True
            return "start"
        if self.active and self.good >= self.calm:
            self.active = False
            return "end"
        return None

def message(hive, what, seen, do, season="summer"):
    """Every message says what was seen and what to do about it."""
    text = f"{hive}: {what}. {seen}. {do}."
    if season == "winter":
        text += " Don't open the hive, lift it first."
    return text

def food_left(kg_now, empty_kg, loss_per_day):
    """Days until the stores are gone. None if it isn't falling."""
    if loss_per_day <= 0:
        return None
    return max(0, kg_now - empty_kg) / loss_per_day
