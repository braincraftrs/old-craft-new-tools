"""Draws plants of known size, photographs them crookedly, measures them."""

import sys

sys.path[:0] = ["ch34", "ch33"]
import cv2
import numpy as np
from area import leaf_area_cm2

rng = np.random.default_rng(3)
worst = 0
rows = []
K = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
for n in range(12):
    S = 4  # truth at 4 px per mm
    img = np.zeros((1400, 1800, 3), np.uint8)
    img[:] = (60, 80, 105)
    img = np.clip(img + rng.normal(0, 12, img.shape), 0, 255).astype(np.uint8)
    mk = cv2.cvtColor(
        cv2.aruco.generateImageMarker(K, 7, 50 * S), cv2.COLOR_GRAY2BGR
    )
    img[40 : 80 + 50 * S + 40, 40 : 80 + 50 * S + 40] = 245
    img[80 : 80 + 50 * S, 80 : 80 + 50 * S] = mk
    m = np.zeros(img.shape[:2], np.uint8)
    size = rng.uniform(60, 330)
    for k in range(rng.integers(5, 10)):
        a = k * 137.5
        L = size * rng.uniform(0.7, 1.1)
        c = (
            int(1050 + 0.55 * L * np.cos(np.radians(a))),
            int(760 + 0.55 * L * np.sin(np.radians(a))),
        )
        s = rng.uniform(0.7, 1.1)
        leaf = np.zeros_like(m)
        cv2.ellipse(leaf, c, (int(L * 0.5), int(L * 0.3)), a, 0, 360, 255, -1)
        img[leaf > 0] = np.clip(
            np.array([48, 150, 82]) * s
            + rng.normal(0, 9, (int((leaf > 0).sum()), 3)),
            0,
            255,
        )
        m |= leaf
    truth = (m > 0).sum() / S / S / 100
    h, w = m.shape
    q = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    j = rng.uniform(-70, 70, (4, 2)).astype(np.float32)
    M = cv2.getPerspectiveTransform(q, q * 0.55 + 150 + j * 0.6)
    photo = cv2.warpPerspective(
        img, M, (1300, 1050), borderValue=(60, 80, 105)
    )
    photo = cv2.GaussianBlur(photo, (0, 0), 1)
    photo = np.clip(photo * rng.uniform(0.6, 1.1), 0, 255).astype(np.uint8)
    got = leaf_area_cm2(photo)
    rows.append((truth, got))
    worst = max(worst, abs(got / truth - 1))
print("true and measured cm2:", [f"{a:.0f}/{b:.0f}" for a, b in rows])
print(
    f"mean error {np.mean([abs(b/a-1) for a, b in rows]):.1%}, worst {worst:.1%}"
)
assert worst < 0.10
