"""Train on laboratory pictures, then walk into a real greenhouse.
Usage: python experiment.py features.npz leaf-map.json"""
import json
import sys
from pathlib import Path
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def leaf_of(path, leaves):
    """Several pictures show the same leaf. They must stay together,
    or the test contains leaves the model has already seen."""
    key = Path(path).stem.split("___")[-1].lower().strip()
    return leaves.get(key, [path])[0]

def percent(share):
    return f"{share:.0%}"

def main(features, leaf_map):
    d = np.load(features)
    x, y, names = d["x"], d["kind"], list(d["names"])
    lab, field = d["field"] == 0, d["field"] == 1
    leaves = {k.lower().strip(): v
              for k, v in json.load(open(leaf_map)).items()}
    groups = [leaf_of(f, leaves) for f in d["files"][lab]]
    xl, yl, corners = x[lab], y[lab], d["corners"][lab]
    split = GroupShuffleSplit(1, test_size=0.25, random_state=1)
    train, test = next(split.split(xl, yl, groups))

    model = make_pipeline(StandardScaler(),
                          LogisticRegression(C=0.01, max_iter=400))
    model.fit(xl[train], yl[train])
    guess, sure = model.predict(x[field]), model.predict_proba(x[field])
    right = guess == y[field]
    print("pictures:", len(train), "to learn,", len(test), "to test,",
          len(right), "from the field")
    print("laboratory pictures, new leaves:",
          percent(model.score(xl[test], yl[test])))
    print("field pictures:                 ", percent(right.mean()))
    print("pure guessing would give:       ", percent(1 / len(names)))
    very = sure.max(axis=1) > 0.95
    print(f"'more than 95% sure' in the field: {very.sum()} times, "
          f"right in {percent(right[very].mean())} of them")
    h = names.index("healthy")
    print("healthy field leaves called sick:",
          percent((guess[y[field] == h] != h).mean()))

    cheat = RandomForestClassifier(200, n_jobs=-1, random_state=0)
    cheat.fit(corners[train], yl[train])
    print("a model that sees only 8 background pixels:",
          percent(cheat.score(corners[test], yl[test])))

if __name__ == "__main__":
    main(*sys.argv[1:])
