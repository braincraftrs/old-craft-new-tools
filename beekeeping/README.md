# Old Craft, New Tools: Beekeeping. The code

Run everything from this folder. Python 3.9 or newer, no extra packages unless noted.

## On your computer

| Program | What it does |
|---|---|
| `ch03/fanning.py`, `ch03/househunt.py` | small simulations of bees fanning and choosing a home |
| `ch04/colony.py`, `ch04/dates.py` | colony size through the year; dates of eggs, larvae and bees |
| `ch05/waggle.py`, `ch06/bloom.py` | reading a waggle dance; predicting flowering |
| `ch09/hivelog.py` | your inspection log: `python3 ch09/hivelog.py north --eggs 1 --food 3` |
| `ch09/example.py` | the log with example data |
| `ch12/queens.py`, `ch13/stores.py` | dates for raising queens; winter food |
| `ch14/wash.py`, `ch14/mites.py` | how sure is a mite count; mites under four plans |
| `ch17/honey.py`, `ch19/money.py` | jars and water content; cost per kilo |
| `ch20/baserate.py` | why rare events give false alarms |
| `ch22/brood.py` | from nest temperature to "is there brood?" |
| `ch23/calibrate.py`, `ch23/drift.py`, `ch23/events.py` | scale calibration, temperature correction, swarm and harvest |
| `ch24/piping.py`, `ch25/gate.py`, `ch25/loss.py` | listening for queens; counting bees |
| `ch26/budget.py`, `ch26/airtime.py`, `ch26/pack.py` | battery life, radio time, 12-byte message |
| `ch27/store.py`, `ch27/story.py` | readings into SQLite; visits and readings together |
| `ch27/listen.py` | MQTT to SQLite. Needs a broker and paho-mqtt 2.0 or newer (see below). Start it inside its own folder (`cd ch27`, then `python3 listen.py`): it looks there for the password of the user `store` in a file `password.txt`, and it makes `readings.db` there |
| `ch28/baseline.py`, `ch28/alerts.py` | what's normal, and when to send a message |
| `ch29/cabinet.py`, `ch29/tilt.py`, `ch30/payoff.py` | heater logic, tilt alarm, does it pay |

paho-mqtt: `sudo apt install python3-paho-mqtt` gives version 2 on Debian 13, Ubuntu 26.04 and newer.
Older systems bring version 1, which stops at `CallbackAPIVersion`. There, make a virtual environment
in `ch27` (`python3 -m venv env`), then `env/bin/pip install paho-mqtt` and `env/bin/python listen.py`.

## On the ESP32 (MicroPython)

`ch21/scan.py`, `ch22/temps.py`, `ch23/hx711.py`, `ch23/main.py`, `ch24/record.py`,
`ch29/warm.py` (needs `ch29/cabinet.py` beside it).

`ch23/main.py` needs the `umqtt.simple` package and your own `config.py`:

    SSID = "your network"
    PASSWORD = "the password of your network"
    BROKER = "192.168.1.10"
    HIVE = "north"                    # also its user name at the broker
    MQTT_PASSWORD = "its password at the broker"

## Tests

    python3 test/sim_season.py      # and the other sim_*.py and test_*.py
    micropython test/fake_run.py    # the scale on simulated chips, with an ESP32's clock
    python3 test/test_chain.py      # the same, and on into the table. Needs micropython
    micropython test/fake_sensors.py
    sh test/try_listen.sh           # needs mosquitto, its clients and paho-mqtt

## What has not been tested

Nothing here has run on real hardware or a real hive. The sensor programs ran
against simulated chips, and the analysis ran on simulated data.
`ch27/listen.py` ran against a real Mosquitto broker on one computer, with
messages sent by hand.
