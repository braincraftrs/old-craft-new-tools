"""Leaf area from a photo taken straight down, with a printed marker
next to the plant so the program knows how big a millimetre is."""
import cv2
import numpy as np

MARKER_MM = 50.0                      # side of the black square

def find_scale(picture):
    """Flatten the picture and return it at 2 pixels per mm."""
    kinds = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
    how = cv2.aruco.DetectorParameters()
    how.cornerRefinementMethod = cv2.aruco.CORNER_REFINE_SUBPIX
    finder = cv2.aruco.ArucoDetector(kinds, how)
    corners, ids, _ = finder.detectMarkers(picture)
    if ids is None:
        raise ValueError("no marker in the picture")
    seen = corners[0][0].astype(np.float32)
    side = MARKER_MM * 2
    x, y = seen.mean(axis=0) - side / 2
    flat = np.float32([[x, y], [x + side, y], [x + side, y + side],
                       [x, y + side]])
    m = cv2.getPerspectiveTransform(seen, flat)
    h, w = picture.shape[:2]
    return cv2.warpPerspective(picture, m, (w, h)), 0.5

def green(picture):
    """Mask of plant pixels: greener than it is red or blue."""
    b, g, r = [picture[:, :, i].astype(np.float32) for i in range(3)]
    total = b + g + r + 1
    excess = np.clip((2 * g - r - b) / total, 0, 1)
    grey = (excess * 255).astype(np.uint8)
    level, _ = cv2.threshold(grey, 0, 255, cv2.THRESH_OTSU)
    mask = (grey > max(level, 13)).astype(np.uint8)      # 13: bare soil
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3)))
    return mask

def leaf_area_cm2(picture):
    flat, mm = find_scale(picture)
    return green(flat).sum() * mm * mm / 100
