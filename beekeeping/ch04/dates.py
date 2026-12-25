"""Turn a brood event into dates for the calendar."""
from datetime import date, timedelta

STAGES = {                    # days after the egg is laid
    "worker": {"hatches": 3, "sealed": 9, "emerges": 21},
    "queen": {"hatches": 3, "sealed": 8, "emerges": 16},
    "drone": {"hatches": 3, "sealed": 10, "emerges": 24},
}

def timeline(laid, caste="worker"):
    return {name: laid + timedelta(days=n)
            for name, n in STAGES[caste].items()}

if __name__ == "__main__":
    # A sealed queen cell found today was laid at least 8 days ago.
    found = date(2027, 5, 10)
    latest = found - timedelta(days=STAGES["queen"]["sealed"])
    earliest = found - timedelta(days=STAGES["queen"]["emerges"] - 1)
    for label, laid in [("laid", earliest), ("laid", latest)]:
        out = timeline(laid, "queen")["emerges"]
        print(f"{label} {laid:%d %b}  ->  queen emerges {out:%d %b}")
