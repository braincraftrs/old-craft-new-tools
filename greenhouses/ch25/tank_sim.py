"""Test the doser on a simulated tank before it meets a real one."""
from doser import Doser

class Tank:
    def __init__(self, litres=200, ec=0.5, ph=7.4):
        self.litres, self.ec, self.ph = litres, ec, ph
        self.empty_can = False

    def food(self, seconds):              # 100x stock, EC 2.0 when mixed
        ml = seconds * 1.5
        if not self.empty_can:
            self.ec += ml / self.litres / 10 * 2.0
            self.ph -= ml / self.litres * 0.12

    def acid(self, seconds):
        self.ph -= seconds * 1.5 / self.litres * 5

def run(empty_can=False, steps=40):
    tank, notes = Tank(), []
    tank.empty_can = empty_can
    d = Doser(200, tank.food, lambda s: None, tank.acid, notes.append,
              daily_ml=2500)
    log = []
    for _ in range(steps):
        what = d.step(tank.ec, tank.ph, level=1.0)
        log.append((what, tank.ec, tank.ph))
        if what in ("ok", "stopped"):
            break
    return log, notes

if __name__ == "__main__":
    for name, broken in [("normal", False), ("empty fertiliser can", True)]:
        log, notes = run(broken)
        what, ec, ph = log[-1]
        print(f"{name}: {len(log) - 1} shots, EC {ec:.2f}, pH {ph:.2f}, "
              f"{what}")
        for note in notes:
            print("  message:", note)
