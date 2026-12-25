"""Checks ch32/count.py, then counts hens in 203 real photographs.

The photographs are from Open Images (data/photos.tsv). What the model
found in each is in data/seen.json, and what people marked in them is
in data/truth.json, so this runs without the photographs.
"""
import sys, json
sys.path[:0] = ["ch32"]
import count

if __name__ == "__main__":
    hen = ("bird", 0.8, (0.4, 0.4, 0.6, 0.6))
    unsure = ("bird", 0.3, (0.1, 0.1, 0.2, 0.2))
    dog = ("dog", 0.9, (0.1, 0.5, 0.4, 0.9))
    assert count.birds([hen, hen, unsure, dog]) == 2
    for counts in ([6, 6, 5], [5, 6, 4, 5], [6, 5, 4], [7, 7, 6]):
        print(counts, count.verdict(count.head_count(counts)))

    seen = json.load(open("data/seen.json"))
    truth = json.load(open("data/truth.json"))
    rows = {"1 hen": [], "2 or 3": [], "4 or more": []}
    for photo, marked in truth.items():
        real = marked.get("Chicken", 0)
        if not real or "group" in marked or "picture" in marked:
            continue
        said = sum(1 for name, score in seen[photo]
                   if name == "bird" and score >= count.SURE)
        key = "1 hen" if real == 1 else "2 or 3" if real < 4 else "4 or more"
        rows[key].append((real, said))
    rows["all"] = [r for group in list(rows.values()) for r in group]
    print("in the photo  photos  right  too few  too many")
    for key, r in rows.items():
        share = lambda test: 100 * sum(1 for a, b in r if test(a, b)) / len(r)
        print("%-12s %6d  %4.0f%%  %6.0f%%  %7.0f%%"
              % (key, len(r), share(lambda a, b: a == b),
                 share(lambda a, b: b < a), share(lambda a, b: b > a)))
