"""Weighs the drinker and says how much the hens drank. ESP32."""
import time
from machine import Pin, disable_irq, enable_irq
import sun

DATA = Pin(32, Pin.IN)               # DT of the HX711 amplifier
SCK = Pin(33, Pin.OUT, value=0)      # SCK of the HX711
ZERO = 84000         # the reading with the empty drinker hanging
PER_GRAM = 420.0     # steps of the reading for one gram
JUMP = 0.3           # litres: a change this sudden isn't drinking
LOW = 1.5            # litres left, a day's water: time to fill it
LESS = 0.7           # "drinking less" means under 70% of the usual
FILL = "FILL THE DRINKER: less than %.1f l left" % LOW
SILENT = "SCALE: no reading, check the cable"


def raw():
    """One reading from the HX711, or None if it doesn't answer."""
    waited = 0
    while DATA.value():              # the line goes low when it's ready
        time.sleep_ms(1)
        waited += 1
        if waited > 1000:
            return None
    n = 0
    state = disable_irq()            # a long pulse would mean "sleep"
    for _ in range(24):              # 24 bits, the biggest first
        SCK.on()
        SCK.off()
        n = n * 2 + DATA.value()
    SCK.on()                         # one more pulse ends the reading
    SCK.off()
    enable_irq(state)
    return n - 0x1000000 if n & 0x800000 else n


def litres():
    """Water in the drinker: the middle one of five readings."""
    five = [raw() for _ in range(5)]
    if None in five:
        return None
    return (sorted(five)[2] - ZERO) / PER_GRAM / 1000


def drunk(levels):
    """Litres the hens drank. A sudden jump either way is a refill, a
    hen sitting on the drinker or a spill, and isn't counted."""
    total, last = 0.0, levels[0]
    for x in levels[1:]:
        if abs(last - x) <= JUMP:
            total += last - x
        last = x
    return total


class Habit:
    """What the flock usually drinks. A day that's far from it is judged
    but not learned, or a long illness would soon count as usual."""
    def __init__(self):
        self.usual = []          # the last three ordinary days
        self.low = 0             # days of drinking less, in a row

    def judge(self, drank):
        """Give it each day's litres. Returns a verdict."""
        if len(self.usual) == 3:
            usual = sum(self.usual) / 3
            if drank < LESS * usual:
                self.low += 1
                if self.low == 1:
                    return "less than usual"
                return "LOOK AT THE HENS: %d days of drinking less" % self.low
            if drank > 2 * usual:
                self.low = 0
                return "MUCH MORE WATER: heat, or a leak?"
        self.usual, self.low = (self.usual + [drank])[-3:], 0
        return "fine"


def run(every=600, tell=print):
    """Weighs every ten minutes. An empty drinker or a silent scale is
    told at once, and each whole day's sum at midnight."""
    habit, levels, today, whole, told = Habit(), [], None, False, None
    while True:
        x, when = litres(), sun.now()
        if x is None:
            news = SILENT
        elif x < (LOW + JUMP if told == FILL else LOW):
            news = FILL
        else:
            news = None
        if news in (None, told) or tell(news) is not False:
            told = news              # say it once, when it gets through
        if x is not None:
            levels.append(x)
        if when and when[0] != today:
            if whole and levels:
                day = drunk(levels)
                tell("drank %.2f l, left %.1f l, %s"
                     % (day, levels[-1], habit.judge(day)))
            whole, today, levels = today is not None, when[0], levels[-1:]
        time.sleep(every)
