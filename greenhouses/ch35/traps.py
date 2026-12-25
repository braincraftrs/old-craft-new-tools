"""Counts dark specks on a yellow sticky trap.
Counts insects, does NOT name them. That needs a trained detector."""
import cv2
import numpy as np

def count(picture, mm_per_pixel, small=0.4, large=4.0):
    """picture: the trap only, BGR. Sizes in mm. Returns boxes."""
    lab = cv2.cvtColor(picture, cv2.COLOR_BGR2LAB).astype(np.float32)
    paper = cv2.medianBlur(cv2.resize(picture, None, fx=.25, fy=.25), 21)
    paper = cv2.resize(paper, picture.shape[1::-1])
    paper = cv2.cvtColor(paper, cv2.COLOR_BGR2LAB).astype(np.float32)
    differ = np.linalg.norm(lab - paper, axis=2)
    mask = (differ > 28).astype(np.uint8)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    n, _, stats, _ = cv2.connectedComponentsWithStats(mask)
    boxes = []
    for x, y, w, h, area in stats[1:]:
        size = max(w, h) * mm_per_pixel
        if small <= size <= large and area > 0.2 * w * h:
            boxes.append((x, y, w, h))
    return boxes

def new_since(before, now, near=12):
    """Traps stay up for weeks, so only the new ones are news."""
    def seen(b):
        return any(abs(b[0] - a[0]) < near and abs(b[1] - a[1]) < near
                   for a in before)
    return [b for b in now if not seen(b)]
