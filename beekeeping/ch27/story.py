"""What happened on one hive: daily weights next to the visits."""
from datetime import datetime, timezone

def daily(db, hive, slope, offset):
    """Weight at the first reading of every day, in kilos."""
    days = {}
    for t, raw in db.execute(
            "SELECT t, value FROM readings WHERE hive=? AND name='raw'"
            " ORDER BY t", (hive,)):
        day = datetime.fromtimestamp(t, timezone.utc).date().isoformat()
        days.setdefault(day, slope * raw + offset)
    return days

def story(db, visits, hive, slope, offset):
    kilos = daily(db, hive, slope, offset)
    notes = {v["day"]: v for v in visits if v["hive"] == hive}
    last = None
    for day, kg in kilos.items():
        change = "" if last is None else f"{kg - last:+5.1f}"
        note = notes.get(day, {}).get("action", "")
        yield f"{day}  {kg:5.1f} kg  {change:>5}  {note}".rstrip()
        last = kg
