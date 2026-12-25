"""Listens to every node and keeps everything in one SQLite file."""
import json
import os
import sqlite3
import time

SCHEMA = """
CREATE TABLE IF NOT EXISTS reading (
    time REAL NOT NULL,          -- seconds since 1970, UTC
    node TEXT NOT NULL,          -- climate1
    name TEXT NOT NULL,          -- t, rh, co2 ...
    value REAL NOT NULL,
    PRIMARY KEY (node, name, time)) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS newest (      -- the last one of each kind
    time REAL NOT NULL, node TEXT, name TEXT, value REAL NOT NULL,
    PRIMARY KEY (node, name));
CREATE TABLE IF NOT EXISTS event (
    time REAL NOT NULL, node TEXT, kind TEXT, note TEXT);
"""

def vpd(t, rh):
    """Worked out here, so every node gets it for free (chapter 4)."""
    return 0.6108 * 10 ** (7.5 * t / (t + 237.3)) * (1 - rh / 100)

class Store:
    def __init__(self, path="house.db"):
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.executescript(SCHEMA)

    def message(self, topic, payload, now=None):
        """house/<node>/<kind> with JSON inside."""
        now = now or time.time()
        _, node, kind = topic.split("/")
        if kind == "status":
            return self.event(now, node, "status", payload.decode())
        row = json.loads(payload)
        when = round(now - row.pop("age", 0))
        row.pop("up", None)
        for error in row.pop("errors", []):
            self.event(when, node, "error", error)
        if "t" in row and "rh" in row:
            row["vpd"] = vpd(row["t"], row["rh"])
        good = [(when, node, k, float(v)) for k, v in row.items()
                if isinstance(v, (int, float))]
        with self.db:
            self.db.executemany(
                "INSERT OR REPLACE INTO reading VALUES (?,?,?,?)", good)
            self.db.executemany(
                "INSERT INTO newest VALUES (?,?,?,?) "
                "ON CONFLICT (node, name) DO UPDATE SET "
                "time = excluded.time, value = excluded.value "
                "WHERE excluded.time >= time", good)

    def event(self, when, node, kind, note):
        with self.db:
            self.db.execute("INSERT INTO event VALUES (?,?,?,?)",
                            (when, node, kind, note))

    def series(self, node, name, since, step=600):
        """Averages in steps, which is all a chart can show anyway."""
        return self.db.execute(
            "SELECT CAST(time / ? AS INT) * ? AS slot, AVG(value), "
            "MIN(value), MAX(value) FROM reading "
            "WHERE node = ? AND name = ? AND time >= ? "
            "GROUP BY slot ORDER BY slot",
            (step, step, node, name, since)).fetchall()

    def latest(self):
        return self.db.execute(
            "SELECT node, name, value, time FROM newest "
            "ORDER BY node, name").fetchall()

def main(broker="localhost", path="house.db"):
    import paho.mqtt.client as mqtt
    store = Store(path)
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, "store")

    def hello(client, *_):
        client.subscribe("house/+/+", qos=1)

    def letter(client, data, m):
        try:
            store.message(m.topic, m.payload)
        except Exception as error:                # one bad letter
            store.event(time.time(), m.topic, "garbage", str(error))

    client.on_connect, client.on_message = hello, letter
    if "MQTT_PASSWORD" in os.environ:
        client.username_pw_set("house", os.environ["MQTT_PASSWORD"])
    client.connect_async(broker)
    client.loop_forever(retry_first_connection=True)

if __name__ == "__main__":
    import sys
    main(*sys.argv[1:])
