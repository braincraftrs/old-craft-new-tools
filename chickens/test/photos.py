"""Fetches the 1,052 test photographs and runs the model on them again.

You don't need this to run count_test.py and watch_test.py: what the
model found is already in data/seen.json. Use it to check that file, or
to try another model. It needs the packages of ch32/detect.py and about
300 MB of disk. The photographs are from Open Images, all under CC BY 2.0;
data/photos.tsv names the page and the author of each.
"""
import io, json, os, sys, urllib.request
sys.path[:0] = ["ch32"]
from PIL import Image

WHERE = "https://open-images-dataset.s3.amazonaws.com/%s/%s.jpg"

if __name__ == "__main__":
    import detect
    model, seen = detect.Detector(), {}
    os.makedirs("photos", exist_ok=True)
    for line in open("data/photos.tsv").read().split("\n")[1:]:
        if not line:
            continue
        name, group = line.split("\t")[:2]
        path = "photos/%s.jpg" % name
        if not os.path.exists(path):
            data = urllib.request.urlopen(WHERE % (group, name)).read()
            im = Image.open(io.BytesIO(data)).convert("RGB")
            im.thumbnail((640, 640))
            im.save(path, quality=88)
        seen[name] = [[n, round(s, 2)] for n, s, box in model.find(path)]
    json.dump(seen, open("data/seen_again.json", "w"))
    print(len(seen), "photographs, written to data/seen_again.json")
