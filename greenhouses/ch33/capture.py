"""One comparable picture on a Raspberry Pi. Run it from cron.
Needs: sudo apt install python3-picamera2"""
import sys
import time
from pathlib import Path

FIXED = {"AeEnable": False, "AwbEnable": False,
         "ColourGains": (2.1, 1.8),        # find once with a grey card
         "AnalogueGain": 1.0}
EXPOSURES = (4000, 12000, 36000)           # microseconds
FOCUS = 1.4                                # dioptres: 1 / metres

def best(pictures):
    """The one with most detail in the middle of the brightness."""
    def useful(p):
        grey = p.mean(axis=2)
        return ((grey > 30) & (grey < 225)).mean()
    return max(pictures, key=useful)

def take():
    from picamera2 import Picamera2
    cam = Picamera2()
    cam.configure(cam.create_still_configuration({"format": "BGR888"}))
    cam.start()
    shots = []
    for exposure in EXPOSURES:
        cam.set_controls({**FIXED, "ExposureTime": exposure,
                          "AfMode": 0, "LensPosition": FOCUS})
        time.sleep(1.0)                    # let the setting arrive
        shots.append(cam.capture_array())
    cam.stop()
    return best(shots)

def main(folder, name):
    from PIL import Image
    stamp = time.strftime("%Y-%m-%d_%H%M")
    path = Path(folder) / f"{name}_{stamp}.jpg"
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(take()).save(path, quality=95)
    print(path)

if __name__ == "__main__":
    main(*sys.argv[1:])
