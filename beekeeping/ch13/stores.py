"""How long will the food last? Uses monthly weights of the same hive."""

# Rough use of stores in kg per month, for a mild continental winter.
USE = {"Oct": 1.5, "Nov": 1.0, "Dec": 1.0, "Jan": 1.5,
       "Feb": 2.5, "Mar": 4.5, "Apr": 5.0}

def forecast(food_kg, start, income=None):
    """Food left at the end of each month. income: kg gained per month."""
    income = income or {}
    months = list(USE)
    left, out = food_kg, []
    for month in months[months.index(start):]:
        left += income.get(month, 0) - USE[month]
        out.append((month, round(left, 1)))
    return out

if __name__ == "__main__":
    for food in (18, 12):
        print(f"{food} kg on 1 October")
        for month, left in forecast(food, "Oct", {"Apr": 6}):
            print(f"  end of {month}: {left:5.1f} kg",
                  "  <- feed before this" if left < 4 else "")
