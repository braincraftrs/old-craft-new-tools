# Old Craft, New Tools: Chickens. The code

Run everything from this folder with Python 3.10 or newer. Open a terminal
here (on Windows: Command Prompt) and type one of the lines. On Windows,
type `py` in place of `python3`.

    python3 ch03/egg_cost.py         what an egg from your hens costs
    python3 ch06/breeds.py           questions to the breed table
    python3 ch07/coop.py             floor, run, perch and nests for a flock
    python3 ch12/ration.py           what treats do to the ration
    python3 ch14/sun.py              sunrise, sunset and day length
    python3 ch15/hatch.py            an incubator calendar
    python3 ch26/power.py            battery and solar panel for the coop
    python3 ch27/worth.py            are sprouts cheaper than grain?
    python3 ch31/trays.py            what to soak and feed each day
    python3 ch36/pays.py             what each device costs and saves
    python3 test/run_all.py          every program and test, one after another

The sums need no packages. Change the numbers in capital letters near the
top of a file to your own, and start it again.

## The programs for the small board

These are MicroPython for an ESP32. Install MicroPython 1.25 or newer,
because `net.py` needs it. Each board gets its own program and the files
beside it here:

    ch21/climate.py     the air in the coop
    ch22/door.py        the door              with ch14/sun.py
    ch23/drink.py       the drinker           with ch14/sun.py
    ch24/dawn.py        the lamp              with ch14/sun.py
    ch25/nest.py        the egg counter       with ch23/drink.py, ch14/sun.py
    ch26/net.py         clock and messages    beside any of the others
    ch29/rinse.py       the sprout shelf
    ch30/cabinet.py     the sprout cabinet    with ch21/climate.py
    ch35/alerts.py      the messages          on the board or a computer

Before you use `sun.py`, set LAT, LON and UTC in it to your own place. UTC
is the winter time of your country, all year round.

Every program has at least one test that runs it on a laptop against
pretend hardware (`test/fakes.py`):

    python3 test/climate_test.py     kinds of weather, a garbled reading,
                                     and a pulled cable
    python3 test/door_test.py        seven days at the door, most with
                                     trouble
    python3 test/places_test.py      the door and the lamp in ten places
                                     round the world, through a whole year
    python3 test/drink_test.py       thirteen days at the drinker
    python3 test/dawn_test.py        the lamp's plan through a winter
    python3 test/nest_test.py        a day in one nest box
    python3 test/net_test.py         no network, a slow router, a broker
                                     that's gone
    python3 test/rinse_test.py       the sprout shelf, with a blocked drain
    python3 test/cabinet_test.py     four days in the sprouting cabinet
    python3 test/alerts_test.py      a night of jumpy readings

The same tests were run with MicroPython 1.22 for the desktop, and printed
the same lines. `net.py` was also tried against a real message server,
Mosquitto 2.0, set up as Chapter 26 says. **None of these programs has run
on a real board, and none of the devices has been built.** Try each one on
the bench, with your hand on the plug, before you trust it with a hen.

## The camera programs

`ch32/detect.py`, `ch32/count.py` and `ch33/watch.py` run on a Raspberry Pi
or a laptop. They need three packages and a model file. A Raspberry Pi
needs its 64-bit system, and wants packages in an environment of their own:

    python3 -m venv env
    source env/bin/activate          on Windows: env\Scripts\activate
    pip install ai-edge-litert numpy pillow

Type the second line again each time you open a terminal.

**One piece is missing.** There's no ready program that switches on the
infrared lamp, takes the pictures and sends them. It can't be tested
without a camera, so Chapters 32 and 33 say what it has to do and leave
the writing to you.

The model is EfficientDet-Lite0, the one in TensorFlow's own example for
the Raspberry Pi. Download it once and save it in this folder under the
name `efficientdet_lite0.tflite`:

    https://storage.googleapis.com/download.tensorflow.org/models/tflite/task_library/object_detection/rpi/lite-model_efficientdet_lite0_detection_metadata_1.tflite

Then:

    python3 ch32/detect.py hens.jpg              what the model sees in a photo
    python3 ch32/count.py a.jpg b.jpg c.jpg      a head count from three photos
    python3 test/count_test.py       the count, checked on 203 real photos
    python3 test/watch_test.py       foxes, raccoons and hens, in 1,052 photos

The two tests don't need the model or the photographs. What the model found
in each photograph is in `data/seen.json`, and what people had marked in it
is in `data/truth.json`. `test/photos.py` fetches the photographs and runs
the model again, if you want to check. The photographs are from Open Images
and are licensed under CC BY 2.0; `data/photos.tsv` lists the page and the
author of each. They are not in this folder and not in the book.

`data/truth.json` is made from the marks that come with Open Images, which
Google LLC licenses under CC BY 4.0. It keeps only the counts for each
photograph.

## The data

`data/breeds.txt` is the breed table of Chapter 6, one breed per line.
