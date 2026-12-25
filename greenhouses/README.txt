OLD CRAFT, NEW TOOLS: GREENHOUSES. THE CODE

One folder for each chapter, with the same file names as in the book.

ON THE COMPUTER (Python 3.11 or later, free at python.org)
  Open a terminal in this folder (on Windows: Command Prompt).

  TO START ONE PROGRAM and see what it prints, type its folder and its name:
    python3 ch02/worthit.py                   (Windows: py ch02\worthit.py)
  To try your own numbers, change them in the file, save it and start it
  again.

  If the answer is "No module named numpy" (or cv2, sklearn, PIL, paho,
  anthropic), the program needs extra packages. That happens in chapters
  8, 10, 23, 30 and 33 to 36. Fetch the packages once:
    python3 -m venv env                       (Windows: py -m venv env)
    env/bin/pip install -r requirements.txt   (Windows: env\Scripts\pip)
  From then on start programs with env/bin/python in place of python3
  (Windows: env\Scripts\python in place of py).

  Five programs use modules from other chapters: ch06/demo.py, ch10/bom.py,
  ch27/trial.py, ch37/leaky.py and ch37/plan.py. Name those folders first:
    Linux, macOS:  PYTHONPATH=ch04:ch05:ch06:ch08 python3 ch27/trial.py
    Windows:       set PYTHONPATH=ch04;ch05;ch06;ch08
                   py ch27\trial.py

  TO RUN EVERYTHING
    env/bin/python run_all.py                 runs the programs and tests
    env/bin/python run_all.py --slow          also the test with a real broker
                                              (needs Mosquitto installed)
  Three tests need the "micropython" program on the computer. Without it,
  run_all.py prints ok for every program and then stops with an error.
  Not in run_all.py: what needs a camera (ch33/capture.py), thousands of
  pictures (ch35/features.py and experiment.py) or a key (ch36/inspector.py,
  but its test runs), and the parts of the server, which --slow tests.

ON THE BOARDS (MicroPython 1.22 or later)
  Copy the files of the chapter onto the board. Chapter 21 shows how, with
  the free program Thonny. Chapter 22: fill in config.py.
  The pin numbers are those of an ESP32-S3. On the older ESP32 some of them
  are taken, and Chapter 22 says which.

TO PRINT
  ch34/marker.pdf, at 100%. The square must be exactly 50 mm.

THE DISEASE EXPERIMENT (chapter 35)
  features.py needs TensorFlow and the two picture sets, PlantVillage and
  PlantDoc, from their GitHub pages. They're not included here.

WHAT HAS BEEN TESTED
  The Python programs ran, and the book shows what they printed. The programs
  for the boards ran against simulated chips, and ch22/main.py also with the
  real MQTT library against a real broker. The containers of ch30 were started
  on a Linux computer. Nothing has run on real hardware in a real greenhouse,
  and ch36/inspector.py has never met the real model.
  Test on the table first. Never let a program be the only safety device.
  The lines for Windows above follow Python's own instructions. They were
  not tried on a Windows computer.
