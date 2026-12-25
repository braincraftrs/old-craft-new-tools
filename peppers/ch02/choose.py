"""Ask the catalogue a question."""
from peppers import load

picks = [p for p in load()
         if p["difficulty"] <= 2          # a first year
         and p["height"] <= 60            # a balcony
         and 2_500 <= p["shu_high"] <= 50_000]
for p in sorted(picks, key=lambda p: p["shu_high"])[:12]:
    print(f"{p['name']:<26}{p['shu_high']:>7,.0f} SHU"
          f"{p['height']:>5.0f} cm  sow {p['sow']:%d %b}")
