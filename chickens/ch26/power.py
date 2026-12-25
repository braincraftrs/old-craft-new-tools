"""Will a battery and a small solar panel carry the coop's electronics?"""

# name, watts while running, hours a day it runs
LOADS = [("ESP32 board, awake all day", 0.5, 24.0),
         ("door motor, twice a day", 6.0, 0.007),
         ("sensors", 0.01, 24.0)]
LAMP = ("LED strip at dawn, December", 3.0, 5.7)
PI = ("Raspberry Pi Zero 2 W with camera, always on", 1.0, 24.0)
SUN_HOURS = 1.0          # December, hours of full sun a day on the panel
DARK_DAYS = 5            # days in a row the battery must manage alone
LOSS = 0.7               # what is left after charger, cold and age
LITHIUM, LEAD = 0.9, 0.5     # the share of a battery you may use up


def needs(loads):
    """Watt-hours a day, panel in watts, and the size of the battery in
    amp-hours at 12 volts: a lithium one, and a lead-acid one."""
    day = sum(watts * hours for _, watts, hours in loads)
    store = day * DARK_DAYS / LOSS / 12
    return day, day / SUN_HOURS / LOSS, store / LITHIUM, store / LEAD


if __name__ == "__main__":
    for name, loads in (("door and sensors", LOADS),
                        ("... and the camera", LOADS + [PI]),
                        ("... and the dawn lamp", LOADS + [PI, LAMP])):
        day, panel, lithium, lead = needs(loads)
        print("%-22s %5.1f Wh a day, panel %3.0f W" % (name, day, panel))
        print("%-22s battery %.0f Ah lithium or %.0f Ah lead-acid"
              % ("", lithium, lead))
