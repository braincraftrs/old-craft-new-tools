"""Makes marker.pdf, an A4 page with a black square of exactly 50 mm.
Print it at 100%, not "fit to page", then check it with a ruler."""
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

PIXELS_PER_MM = 12
SIDE_MM = 50

def page(number=0):
    mm = PIXELS_PER_MM
    sheet = np.full((297 * mm, 210 * mm), 255, np.uint8)
    kinds = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
    square = cv2.aruco.generateImageMarker(kinds, number, SIDE_MM * mm)
    sheet[60 * mm:110 * mm, 80 * mm:130 * mm] = square
    for tick in range(11):                      # a ruler of 100 mm
        x = (55 + 10 * tick) * mm
        sheet[140 * mm:146 * mm, x - 2:x + 2] = 0
    sheet[146 * mm:146 * mm + 4, 55 * mm - 2:155 * mm + 2] = 0
    return sheet

if __name__ == "__main__":
    path = Path(__file__).with_name("marker.pdf")
    Image.fromarray(page()).convert("1").save(
        path, resolution=PIXELS_PER_MM * 25.4)
    print("wrote", path.name, "with a square of", SIDE_MM, "mm")
