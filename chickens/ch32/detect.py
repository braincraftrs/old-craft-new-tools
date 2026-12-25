"""Finds things in a picture with EfficientDet-Lite0, a small ready-made model.

Runs on a Raspberry Pi or a laptop. It needs the packages ai-edge-litert,
numpy and pillow, and the model file named in MODEL (see README.md).
"""
import zipfile
import numpy as np
from PIL import Image
from ai_edge_litert.interpreter import Interpreter

MODEL = "efficientdet_lite0.tflite"


class Detector:
    def __init__(self, path=MODEL):
        self.net = Interpreter(model_path=path)
        self.net.allocate_tensors()
        self.inp = self.net.get_input_details()[0]["index"]
        self.out = [o["index"] for o in self.net.get_output_details()]
        names = zipfile.ZipFile(path).read("labelmap.txt").decode()
        self.names = names.split("\n")   # the 80 things the model knows

    def find(self, picture, least=0.3):
        """A list of (name, score, box), box = (left, top, right, bottom)
        as parts of the picture, from 0 to 1."""
        im = Image.open(picture) if isinstance(picture, str) else picture
        small = im.convert("RGB").resize((320, 320))
        self.net.set_tensor(self.inp, np.asarray(small)[None])
        self.net.invoke()
        boxes, kinds, scores, n = [self.net.get_tensor(i) for i in self.out]
        found = []
        for i in range(int(n[0])):
            if scores[0][i] >= least:
                top, left, bottom, right = [float(v) for v in boxes[0][i]]
                name = self.names[int(kinds[0][i])]
                found.append((name, float(scores[0][i]),
                              (left, top, right, bottom)))
        return found


if __name__ == "__main__":
    import sys
    for name, score, box in Detector().find(sys.argv[1]):
        print("%-12s %.2f" % (name, score), [round(v, 2) for v in box])
