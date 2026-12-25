"""Readings in, one table out. SQLite is plenty for a hundred hives."""
import json
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS readings (
    hive TEXT, t INTEGER, name TEXT, value REAL,
    PRIMARY KEY (hive, t, name)
) WITHOUT ROWID;
"""
LIMITS = {"temp": (-40, 85), "nest": (-20, 60), "edge": (-20, 60),
          "outside": (-40, 60), "humidity": (0, 100),
          "battery": (2000, 16000), "raw": (-8388608, 8388607)}

def connect(path="readings.db"):
    db = sqlite3.connect(path)
    db.executescript(SCHEMA)
    return db

def save(db, topic, payload, now):
    """topic: hives/<hive>/<device>. Returns the number of new rows."""
    try:
        _, hive, _ = topic.split("/")
        row = json.loads(payload)
        t = int(row.pop("t"))
    except (ValueError, KeyError, TypeError, AttributeError, OverflowError):
        return 0
    if not 1_700_000_000 < t < now + 3600:       # clock was wrong
        return 0
    before = db.total_changes
    for name, value in row.items():
        low, high = LIMITS.get(name, (-1e12, 1e12))
        if (isinstance(value, (int, float)) and value == value
                and low <= value <= high):
            db.execute("INSERT OR IGNORE INTO readings VALUES (?,?,?,?)",
                       (hive, t, name, value))
    db.commit()
    return db.total_changes - before
