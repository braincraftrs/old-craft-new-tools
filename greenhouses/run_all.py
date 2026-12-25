"""Runs the programs in the book and the tests. Prints what failed.
SKIP names the ones that need a board, a camera, pictures, a key or a
server. Most of these have a test of their own.
Usage: python run_all.py        (add --slow for the broker test)"""
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
SKIP = {"features.py", "experiment.py", "inspector.py", "store.py",
        "dashboard.py", "backup.py", "main.py", "config.py", "capture.py"}
MICRO = ["fake_air.py", "fake_probe.py", "fake_actuators.py"]
CHAPTERS = [str(p) for p in sorted(HERE.glob("ch*"))]
ENV = dict(os.environ, PYTHONPATH=os.pathsep.join(CHAPTERS),
           PYTHONDONTWRITEBYTECODE="1", NO_PROXY="127.0.0.1,localhost")

def run(command):
    r = subprocess.run(command, cwd=HERE, env=ENV, capture_output=True,
                       text=True)
    ok = r.returncode == 0
    print("ok  " if ok else "FAIL", " ".join(map(str, command[1:])))
    if not ok:
        print(r.stderr[-600:])
    return ok

def main():
    results = []
    for path in sorted(HERE.glob("ch*/*.py")):
        text = path.read_text()
        if path.name in SKIP or '"__main__"' not in text:
            continue
        results.append(run([sys.executable, path.relative_to(HERE)]))
    for path in sorted(HERE.glob("test/*.py")):
        if path.name == "end_to_end.py" and "--slow" not in sys.argv:
            continue
        python = "micropython" if path.name in MICRO else sys.executable
        results.append(run([python, path.relative_to(HERE)]))
    print(sum(results), "of", len(results), "fine")
    return all(results)

if __name__ == "__main__":
    sys.exit(0 if main() else 1)
