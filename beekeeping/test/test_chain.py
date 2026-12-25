"""From the simulated scale into the real table. Needs the MicroPython program for your computer
(Linux and macOS): it runs fake_run.py and saves what the scale sent with the program of Chapter 27."""
import json, os, shutil, subprocess, sys, time
here = os.path.dirname(os.path.abspath(__file__)); code = os.path.dirname(here)
sys.path.insert(0, os.path.join(code, "ch27"))
from store import connect, save

if not shutil.which("micropython"):
    sys.exit("test_chain.py needs MicroPython on this computer. Nothing was tested.")
done = subprocess.run(["micropython", "test/fake_run.py"], cwd=code, capture_output=True, text=True)
assert done.returncode == 0, done.stdout + done.stderr
messages = [line.split(" ", 1) for line in done.stdout.splitlines() if line.startswith("hives/")]
db = connect(":memory:")
new = [save(db, topic, text, time.time() + 9 * 900) for topic, text in messages]
assert len(new) == 9 and all(new), new                # the table took something from every message
first, last = db.execute("SELECT min(t), max(t) FROM readings").fetchone()
assert abs(first - time.time()) < 60 and 7000 < last - first < 9000, (first, last)
print("chain OK:", len(messages), "messages from the board,", sum(new), "values in the table")
