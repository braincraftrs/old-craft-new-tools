"""How much light will my plants get? Latitude in, mol/m2/day out."""
from math import sin, cos, tan, acos, asin, radians, exp, pi

DAYS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
NAMES = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
# Share of clear-sky light that gets past the clouds, by month.
# Fitted to PVGIS averages for eastern Serbia; use your own place.
SKY = [.61, .64, .65, .65, .65, .67, .74, .75, .72, .69, .62, .56]

def declination(day):
    return radians(23.45) * sin(2 * pi * (284 + day) / 365)

def daylength(lat, day):
    x = -tan(radians(lat)) * tan(declination(day))
    return 24 / pi * acos(max(-1.0, min(1.0, x)))

def elevation(lat, day, hour):
    """Height of the sun in radians, at solar time."""
    f, d, h = radians(lat), declination(day), radians(15 * (hour - 12))
    return asin(sin(f) * sin(d) + cos(f) * cos(d) * cos(h))

def clear_watts(elev):
    """Clear-sky sunlight on flat ground in W/m2 (Haurwitz)."""
    s = sin(elev)
    return 1098 * s * exp(-0.057 / s) if s > 0.01 else 0.0

def dli(lat, day, sky=1.0, cover=1.0):
    """Watts to photons: 2.04 umol of plant light per joule."""
    joules = sum(clear_watts(elevation(lat, day, q / 6)) * 600
                 for q in range(144))
    return joules * 2.04e-6 * sky * cover

def year(lat, cover):
    start = 0
    for m, n in enumerate(DAYS):
        mid = start + n // 2
        yield (NAMES[m], daylength(lat, mid), dli(lat, mid, SKY[m]),
               dli(lat, mid, SKY[m], cover))
        start += n

if __name__ == "__main__":
    print("45 N      day   outside   under double film (60%)")
    for name, hours, out, inside in year(45, 0.60):
        print(f"{name}    {hours:5.1f} h {out:7.1f} {inside:9.1f}  "
              + "#" * round(inside))
