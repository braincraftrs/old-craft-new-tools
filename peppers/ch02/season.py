"""When do I sow, for my own two dates?"""
from datetime import date
import peppers

for place, warm, frost in (("Belgrade", date(2027, 5, 1), date(2027, 11, 1)),
                           ("Oslo", date(2027, 6, 1), date(2027, 10, 1))):
    peppers.LAST_COLD, peppers.FIRST_FROST = warm, frost
    print(place)
    for p in peppers.load():
        if p["name"] in ("Early Jalapeño", "Orange Habanero",
                         "Carolina Reaper"):
            print(f"  {p['name']:<17} sow {p['sow']:%d %b}, "
                  f"pick from {p['harvest']:%d %b}, "
                  f"{p['picking_days']:>3} days of picking")
