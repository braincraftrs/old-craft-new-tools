import sys

sys.path[:0] = ["ch35"]
import cv2
import numpy as np
from traps import count, new_since

rng = np.random.default_rng(5)
res = []


def card():
    y, x = np.mgrid[0:1000, 0:1000]
    im = np.stack(
        [np.full((1000, 1000), 30.0), 200 - x * 0.03, 225 - y * 0.03], 2
    )
    return im + rng.normal(0, 4, im.shape)


for true in (5, 20, 60, 150):
    im = card()
    pos = []
    for _ in range(true):
        p = rng.integers(20, 980, 2)
        pos.append(p)
        L = rng.integers(4, 12)
        cv2.ellipse(
            im,
            tuple(int(v) for v in p),
            (int(L), max(2, int(L * 0.35))),
            int(rng.integers(0, 180)),
            0,
            360,
            (40, 45, 50),
            -1,
        )
    im = cv2.GaussianBlur(np.clip(im, 0, 255).astype(np.uint8), (0, 0), 0.8)
    b = count(im, 0.1)
    res.append((true, len(b)))
    if true == 20:
        im2 = im.copy()
        cv2.ellipse(im2, (500, 30), (9, 3), 20, 0, 360, (40, 45, 50), -1)
        print("new:", len(new_since(b, count(im2, 0.1))))
print("insects drawn and counted:", res)
