"""Copies the data file at night, while everything keeps running."""
import os
import sqlite3
import sys
import time

def backup(path="/data/house.db", folder="/backup"):
    """One copy for each day of the week, so a mistake has a week."""
    if not os.path.exists(path):
        sys.exit("no data file at " + path)
    name = "%s/house-%s.db" % (folder, time.strftime("%A").lower())
    copy = sqlite3.connect(name)
    sqlite3.connect(path).backup(copy)
    count, = copy.execute("SELECT COUNT(*) FROM reading").fetchone()
    return "%s: %d readings" % (name, count)

if __name__ == "__main__":
    print(backup(*sys.argv[1:]))
