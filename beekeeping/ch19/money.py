"""What does an apiary pay per hour? Put in your own numbers."""
from dataclasses import dataclass

@dataclass
class Apiary:
    hives: int
    kg_per_hive: float        # after bad years and losses
    price: float              # euros per kilo you really get
    jar_cost: float = 0.9     # jar, lid and label, per kilo
    running: float = 45       # feed, medicine, queens, frames per hive
    equipment: float = 260    # per hive, everything
    years: int = 10           # how long the equipment lasts
    fixed: float = 150        # insurance, club, travel per year
    hours_per_hive: float = 10
    hours_fixed: float = 40   # selling, cleaning, paperwork

    def result(self):
        kg = self.hives * self.kg_per_hive
        income = kg * (self.price - self.jar_cost)
        cost = (self.hives * (self.running + self.equipment / self.years)
                + self.fixed)
        hours = self.hives * self.hours_per_hive + self.hours_fixed
        profit = income - cost
        return kg, profit, hours, profit / hours

CASES = {
    "2 hives, friends": Apiary(2, 12, 10, hours_per_hive=20, hours_fixed=10),
    "10 hives, market": Apiary(10, 16, 10),
    "50 hives, mixed": Apiary(50, 18, 7.5, fixed=1500, hours_per_hive=7,
                              hours_fixed=250),
    "50 hives, wholesale": Apiary(50, 18, 4, jar_cost=0.1, fixed=1500,
                                  hours_per_hive=7, hours_fixed=60),
}

if __name__ == "__main__":
    print(f"{'':22}{'kg':>6}{'profit':>9}{'hours':>7}{'per hour':>10}")
    for name, a in CASES.items():
        kg, profit, hours, rate = a.result()
        print(f"{name:22}{kg:6.0f}{profit:9.0f}{hours:7.0f}{rate:10.2f}")
