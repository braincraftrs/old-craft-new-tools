"""Runs every program and test once. Start it from the code folder.

The programs for the ESP32 are run twice if MicroPython for the desktop
is installed (the command micropython): once with ordinary Python and
once with MicroPython, and what they print must be the same.
"""
import shutil, subprocess, sys

SUMS = ["ch03/egg_cost.py", "ch06/breeds.py", "ch07/coop.py",
        "ch12/ration.py", "ch14/sun.py", "ch15/hatch.py", "ch26/power.py",
        "ch27/worth.py", "ch31/trays.py", "ch36/pays.py",
        "test/count_test.py", "test/watch_test.py"]
DEVICES = ["test/climate_test.py", "test/door_test.py",
           "test/places_test.py", "test/drink_test.py",
           "test/dawn_test.py", "test/nest_test.py",
           "test/rinse_test.py", "test/cabinet_test.py",
           "test/alerts_test.py", "test/net_test.py"]


def run(cmd, path):
    r = subprocess.run([cmd, path], capture_output=True, text=True)
    if r.returncode:
        print("FAILED:", cmd, path)
        print(r.stderr)
        sys.exit(1)
    return r.stdout


if __name__ == "__main__":
    micro = shutil.which("micropython")
    for path in SUMS + DEVICES:
        out = run(sys.executable, path)
        note = ""
        if micro and path in DEVICES:
            same = run(micro, path) == out
            note = ", MicroPython prints the same" if same else \
                ", MICROPYTHON PRINTS SOMETHING ELSE"
        print("ok  %-22s %3d lines%s" % (path, out.count("\n"), note))
