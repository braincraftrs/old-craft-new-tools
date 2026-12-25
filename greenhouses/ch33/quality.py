"""Throw away useless pictures before anyone, or anything, looks."""
import cv2
import numpy as np

def check(picture):
    """picture: BGR array. Returns a list of complaints."""
    grey = cv2.cvtColor(picture, cv2.COLOR_BGR2GRAY)
    grey = cv2.resize(grey, (800, 800 * grey.shape[0] // grey.shape[1]))
    complaints = []
    if grey.mean() < 40:
        complaints.append("too dark")
    if (grey > 250).mean() > 0.15:
        complaints.append("burnt out by the sun")
    sharp = cv2.Laplacian(grey, cv2.CV_64F).var()
    if sharp < 60:
        complaints.append("blurred, or water on the lens")
    return complaints

def same_scene(picture, reference, least=0.25):
    """Did somebody knock the camera? Compare edges, not colours."""
    def edges(p):
        g = cv2.cvtColor(cv2.resize(p, (320, 240)), cv2.COLOR_BGR2GRAY)
        g = cv2.GaussianBlur(cv2.Canny(g, 60, 160), (0, 0), 4)
        return (g - g.mean()) / (g.std() + 1e-6)
    return float((edges(picture) * edges(reference)).mean()) > least
