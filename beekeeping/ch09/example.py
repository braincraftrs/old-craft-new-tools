"""Three visits, and what the log says about them."""
from datetime import date
from hivelog import add, advice, connect

db = connect(":memory:")
add(db, "north", "2027-05-02", eggs=1, brood=5, bees=7, food=3, cells=0)
add(db, "north", "2027-05-11", eggs=1, brood=7, bees=9, food=3, cells=0,
    action="added a super", next="check if they use the super")
add(db, "south", "2027-05-02", eggs=1, brood=7, bees=9, food=2, cells=0)
add(db, "south", "2027-05-11", eggs=0, brood=7, bees=10, food=1.5, cells=6)
for hive in ("north", "south"):
    print(hive)
    for line in advice(db, hive, date(2027, 5, 12)):
        print("  -", line)
