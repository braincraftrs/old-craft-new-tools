"""Pictures in, one row of 1280 numbers per picture out.
Needs: pip install tensorflow-cpu pillow
Usage: python features.py lab_folder field_folder features.npz
Each folder holds one folder per disease, with the same names."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

def corner_pixels(path):
    """Eight pixels from the edge of the picture. No leaf in there."""
    small = np.asarray(Image.open(path).convert("RGB").resize((256, 256)))
    spots = [(r, c) for r in (2, 128, 253) for c in (2, 128, 253)]
    return np.concatenate([small[p] for p in spots if p != (128, 128)])

def picture(path):
    im = Image.open(path).convert("RGB").resize((224, 224))
    return np.asarray(im, np.float32) / 127.5 - 1

def main(lab, field, out, limit=900):
    import tensorflow as tf
    net = tf.keras.applications.MobileNetV2(
        include_top=False, pooling="avg", input_shape=(224, 224, 3))
    names = sorted(p.name for p in Path(lab).iterdir())
    rng, rows = np.random.default_rng(0), []
    for where, root in enumerate((lab, field)):
        for kind, name in enumerate(names):
            files = sorted((Path(root) / name).iterdir())
            for i in rng.permutation(len(files))[:limit]:
                rows.append((files[i], kind, where))
    x = []
    for start in range(0, len(rows), 64):
        batch = np.stack([picture(r[0]) for r in rows[start:start + 64]])
        x.append(net(batch, training=False).numpy())
    np.savez(out, x=np.vstack(x), names=names,
             files=[str(r[0]) for r in rows],
             kind=[r[1] for r in rows], field=[r[2] for r in rows],
             corners=np.stack([corner_pixels(r[0]) for r in rows]))

if __name__ == "__main__":
    main(*sys.argv[1:])
