"""A small inspection log. One file, one table, no server."""
import argparse
import sqlite3
from datetime import date

FIELDS = """
    day TEXT NOT NULL, hive TEXT NOT NULL,
    eggs INTEGER,        -- 1 seen, 0 not seen, empty = not checked
    queen INTEGER,       -- 1 seen, 0 not seen
    brood REAL,          -- frames with brood
    bees REAL,           -- frames covered with bees
    food REAL,           -- frames of honey, or full-frame equivalents
    cells INTEGER,       -- queen cells with an egg or larva
    mites REAL,          -- mites per 100 bees, only when counted
    action TEXT,         -- what you changed
    next TEXT,           -- what to do at the next visit
    note TEXT
"""

def connect(path="hives.db"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute(f"CREATE TABLE IF NOT EXISTS visits ({FIELDS})")
    return db

def add(db, hive, day=None, **values):
    row = {"day": day or date.today().isoformat(), "hive": hive, **values}
    names = ", ".join(row)
    marks = ", ".join("?" * len(row))
    db.execute(f"INSERT INTO visits ({names}) VALUES ({marks})",
               list(row.values()))
    db.commit()

def last(db, hive, n=2):
    return db.execute("SELECT * FROM visits WHERE hive = ? "
                      "ORDER BY day DESC LIMIT ?", (hive, n)).fetchall()

def advice(db, hive, today):
    """Plain rules. Each one says what it saw."""
    rows = last(db, hive)
    if not rows:
        return ["no visits recorded"]
    now, before = rows[0], rows[1] if len(rows) > 1 else None
    out = []
    if now["cells"]:
        out.append(f"{now['cells']} queen cells on {now['day']}: act now")
    if now["eggs"] == 0:
        if before and before["eggs"] == 0:
            out.append("no eggs twice in a row: test for a queen")
        else:
            out.append("no eggs last time: look again within a week")
    if now["food"] is not None and now["food"] < 2:
        out.append(f"only {now['food']:g} frames of food")
    gap = (today - date.fromisoformat(now["day"])).days
    if gap > 10 and 4 <= today.month <= 7:
        out.append(f"last visit was {gap} days ago")
    if now["next"]:
        out.append("you planned to: " + now["next"])
    return out or ["nothing urgent"]

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("hive")
    for name in ("eggs", "queen", "cells"):
        cli.add_argument("--" + name, type=int)
    for name in ("brood", "bees", "food", "mites"):
        cli.add_argument("--" + name, type=float)
    for name in ("day", "action", "next", "note"):
        cli.add_argument("--" + name)
    args = {k: v for k, v in vars(cli.parse_args()).items() if v is not None}
    db = connect()
    if len(args) > 1:
        add(db, **args)
    for line in advice(db, args["hive"], date.today()):
        print("-", line)

if __name__ == "__main__":
    main()
