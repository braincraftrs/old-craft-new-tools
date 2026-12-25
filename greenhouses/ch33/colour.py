"""Make Monday's green the same as Friday's green."""
import numpy as np

TARGET = np.array([            # sRGB values printed on the card, 0-255
    [243, 243, 242], [160, 160, 160], [52, 52, 52],
    [175, 54, 60], [70, 148, 73], [56, 61, 150]], float)

def linear(srgb):
    c = np.asarray(srgb, float) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

def back(lin):
    c = np.clip(lin, 0, 1)
    c = np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
    return np.round(c * 255)

def learn(seen, target=TARGET):
    """seen: the card's six colours as the camera saw them."""
    x = np.column_stack([linear(seen), np.ones(len(seen))])
    m, *_ = np.linalg.lstsq(x, linear(target), rcond=None)
    return m

def correct(rgb, m):
    flat = np.asarray(rgb, float).reshape(-1, 3)
    x = np.column_stack([linear(flat), np.ones(len(flat))])
    return back(x @ m).reshape(np.shape(rgb))

if __name__ == "__main__":
    leaf = np.array([[78, 122, 52]], float)
    for name, light in [("noon", [1.0, .98, .92]),
                        ("evening", [.62, .45, .28]),
                        ("pink lamp", [.80, .30, .75])]:
        see = lambda c: back(linear(c) * light)
        fixed = correct(see(leaf), learn(see(TARGET)))
        print(f"{name:<10} camera saw {see(leaf)[0].astype(int)}   "
              f"corrected {fixed[0].astype(int)}")
