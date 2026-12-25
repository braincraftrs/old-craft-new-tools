# Old Craft, New Tools: Peppers. The code

Run everything from this folder with Python 3.10 or newer. No packages needed.
Open a terminal here (on Windows: Command Prompt) and type one of the lines.
On Windows, type `py` in place of `python3`.

    python3 ch02/season.py           sowing and harvest dates for your garden
    python3 ch02/choose.py           a query over the catalogue
    python3 ch05/sauce_heat.py       estimate the heat of a sauce
    python3 ch06/sprout.py           days to sprout by soil temperature
    python3 ch08/vpd.py              how thirsty the air is
    python3 ch15/report.py           turn a day of readings into sentences
    python3 test/warm_test.py        the heat mat, simulated for 24 hours
    python3 test/water_test.py       the watering pot, simulated for a week

`ch02/peppers.py` is the model behind the bars. The first two programs use
it. Started on its own, it prints nothing.

`ch13/warm.py` and `ch14/water.py` are MicroPython for an ESP32. They have
only run against the simulated hardware in `test/fakes.py`, never on a real
board. Try them with a glass of water before you trust them with a plant.

There's no ready program that reads the air sensor of Project 3.
`ch15/report.py` starts from a finished day of readings, and the four days
that it prints are invented.

`data/varieties.txt` is the catalogue: 286 varieties, one per line. A `~`
in the days column marks an estimate.
