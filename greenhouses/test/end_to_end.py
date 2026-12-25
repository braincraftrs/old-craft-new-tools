"""A real broker, the real store, the real dashboard, fake nodes."""

import atexit
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request
import paho.mqtt.client as mqtt

here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [
    here + "/ch30",
    here + "/ch06",
    here + "/ch05",
    here + "/ch04",
    here + "/ch27",
]
tmp = tempfile.mkdtemp()
db = tmp + "/house.db"
conf = tmp + "/m.conf"
open(conf, "w").write("listener 18830 127.0.0.1\nallow_anonymous true\n")
src = (
    open(here + "/ch30/store.py")
    .read()
    .replace("connect_async(broker)", "connect_async(broker, 18830)")
)
open(tmp + "/store_t.py", "w").write(src)
P = subprocess.Popen
procs = [P(["/usr/sbin/mosquitto", "-c", conf], stdout=-3, stderr=-3)]
atexit.register(lambda: [p.kill() for p in procs])  # also after a failure
time.sleep(1)
procs.append(P([sys.executable, tmp + "/store_t.py", "127.0.0.1", db]))
time.sleep(1.5)
c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, "fake")
c.connect("127.0.0.1", 18830)
c.loop_start()


def send(kind, node, row):
    c.publish(
        f"house/{node}/{kind}",
        json.dumps(row) if isinstance(row, dict) else row,
        qos=1,
    ).wait_for_publish()


from twin import House, run
from control import Climate

brain = Climate(day=18, night=12)
h = House(plants=0.7)
log = []
for d in (103, 104, 105):
    log += run(
        h,
        d,
        lambda x, hr, o: brain.step(x.t, x.vpd, o, o[1] / 800),
        low=4,
        high=17 + d - 103,
        sky=0.9 - 0.2 * (d == 104),
    )
n = len(log)
for i, r in enumerate(log):
    age = (n - 1 - i) * 600
    send(
        "air",
        "climate1",
        {
            "up": i,
            "age": age,
            "t": round(r[2], 2),
            "rh": round(r[3], 1),
            "co2": round(420 - 90 * (8 < r[0] < 17) + 150 * (r[0] < 6)),
            "leaf": round(r[2] - 0.8, 2),
        },
    )
    send("soil", "bed1", {"age": age, "soil": round(62 - 9 * (r[0] / 24), 1)})
send("status", "climate1", b"alive")
for bad in (
    b"{broken",  # not JSON
    b"5",  # JSON, but not a row
    b'{"t": NaN}',
    b'{"t": 20, "age": "x"}',
    b"\xff\xfe",
):
    send("air", "climate1", bad)
time.sleep(1)


def subscribers():
    pass


from store import Store

s = Store(db)
assert s.db.execute("SELECT COUNT(*) FROM reading").fetchone()[0] == n * 6
assert s.db.execute(
    "SELECT kind, COUNT(*) FROM event GROUP BY kind"
).fetchall() == [("garbage", 5), ("status", 1)]
procs[1].terminate()
procs[1].wait()  # store is down
send("air", "climate1", {"age": 0, "t": 99.0})  # nobody listens now
procs[1] = P([sys.executable, tmp + "/store_t.py", "127.0.0.1", db])
time.sleep(2)
# a letter that had waited at the broker would get the wrong time
assert not s.db.execute("SELECT 1 FROM reading WHERE value = 99").fetchall()
send("air", "climate1", {"age": 0, "t": round(log[-1][2], 2)})
time.sleep(0.5)
procs.append(P([sys.executable, here + "/ch30/dashboard.py", db], stdout=-3))
time.sleep(1)
get = lambda u: urllib.request.urlopen("http://localhost:8080" + u).read()
assert (
    len(json.loads(get("/now"))) == 6
    and len(json.loads(get("/series?node=climate1&name=t&hours=48"))) > 200
    and b"Greenhouse" in get("/")
)
# the table for the tiles must agree with the whole history
assert (
    s.latest()
    == s.db.execute(
        "SELECT node, name, value, MAX(time) FROM reading "
        "GROUP BY node, name ORDER BY node, name"
    ).fetchall()
)
copy = subprocess.run(
    [sys.executable, here + "/ch30/backup.py", db, tmp],
    capture_output=True,
    text=True,
    check=True,
).stdout
rows = s.db.execute("SELECT COUNT(*) FROM reading").fetchone()[0]
assert copy.endswith(f"{rows} readings\n"), copy
print(
    f"broker, store and dashboard OK: {n * 6} readings, and the store came back by itself"
)
if len(sys.argv) > 1:
    subprocess.run(
        [
            "google-chrome",
            "--headless",
            "--no-sandbox",
            "--disable-gpu",
            "--hide-scrollbars",
            "--force-device-scale-factor=2",
            "--virtual-time-budget=4000",
            "--window-size=900,560",
            "--screenshot=" + sys.argv[1],
            "http://localhost:8080/",
        ],
        stderr=-3,
    )
