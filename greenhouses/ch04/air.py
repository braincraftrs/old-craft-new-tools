"""Everything you need to know about damp air, in five functions."""
from math import exp, log

def es(t):
    """Saturation vapour pressure in kPa at t degrees C (Tetens)."""
    return 0.6108 * exp(17.27 * t / (t + 237.3))

def vpd(t, rh, leaf=None):
    """Vapour pressure deficit in kPa. Pass leaf temperature if known."""
    return es(t if leaf is None else leaf) - es(t) * rh / 100

def dew_point(t, rh):
    """Temperature at which this air starts to drip."""
    g = log(rh / 100) + 17.27 * t / (t + 237.3)
    return 237.3 * g / (17.27 - g)

def water(t, rh):
    """Grams of water vapour in a cubic metre of this air."""
    return 2166.8 * es(t) * rh / 100 / (t + 273.15)

def rh_at(t_new, t, rh):
    """Same water, new temperature: what does RH become?"""
    return min(100.0, rh * es(t) / es(t_new))

if __name__ == "__main__":
    for t in (20, 28):
        print(f"{t} C at 80% RH: VPD {vpd(t, 80):.2f} kPa, "
              f"dew point {dew_point(t, 80):.1f} C, "
              f"{water(t, 80):.1f} g/m3")
    print(f"16 C at 95%, heated by 2 C: {rh_at(18, 16, 95):.0f}%")
    print(f"5 C at 95% from outside, warmed to 16 C: "
          f"{rh_at(16, 5, 95):.0f}%")
