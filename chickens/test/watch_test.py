"""Checks ch33/watch.py, then shows it 1,052 real photographs of animals."""
import sys, json
sys.path[:0] = ["ch33"]
import watch

if __name__ == "__main__":
    fox = [("dog", 0.6, (0.2, 0.5, 0.6, 0.9))]
    hens = [("bird", 0.8, (0.4, 0.4, 0.6, 0.6))]
    w = watch.Watch()
    said = [w.look(f) for f in (hens, fox, hens, fox, fox, fox)]
    assert said[:4] == [None] * 4 and said[4] and said[5] is None
    print(said[4])

    seen = json.load(open("data/seen.json"))
    truth = json.load(open("data/truth.json"))
    print("in the photo    photos  alarm  the model calls it")
    for kind, classes in (("fox", ["Fox"]), ("raccoon", ["Raccoon"]),
                          ("skunk", ["Skunk"]), ("mouse or rat", ["Mouse"]),
                          ("dog", ["Dog"]), ("cat", ["Cat"]),
                          ("eagle, owl, falcon", ["Eagle", "Owl", "Falcon"]),
                          ("hens only", ["Chicken"])):
        names, n = {}, 0
        for photo, marked in truth.items():
            if not any(c in marked for c in classes):
                continue
            if kind == "hens only" and any(
                    c in marked for c in ("Dog", "Cat", "Fox", "Person")):
                continue
            found = [(a, b, None) for a, b in seen[photo]]
            name = watch.visitor(found)
            if name is None:
                birds = [a for a, b, c in found if a == "bird" and b >= 0.4]
                name = "bird" if birds else "nothing"
            names[name] = names.get(name, 0) + 1
            n += 1
        top = sorted(names.items(), key=lambda kv: -kv[1])
        alarm = sum(v for k, v in names.items() if k in watch.FOUR_LEGS)
        print("%-18s %4d  %4.0f%%  %s"
              % (kind, n, 100 * alarm / n,
                 ", ".join("%s %.0f%%" % (k, 100 * v / n) for k, v in top[:3])))
