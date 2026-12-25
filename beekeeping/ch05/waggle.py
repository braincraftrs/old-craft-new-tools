"""Decode a waggle dance into a direction and a distance."""

def distance_km(seconds):
    """Segmented calibration from Kohl and Rutschmann (2021)."""
    near = (seconds - 0.2917) / 1.4282
    if near <= 1.0328:
        return max(0.0, near)
    return (seconds - 1.0767) / 0.6683

def bearing(dance_angle, sun_azimuth):
    """Angle from vertical, clockwise, plus the sun's compass bearing."""
    return (dance_angle + sun_azimuth) % 360

def compass(degrees):
    names = ["north", "north-east", "east", "south-east",
             "south", "south-west", "west", "north-west"]
    return names[round(degrees / 45) % 8]

if __name__ == "__main__":
    dances = [(40, 180, 0.6), (40, 180, 1.7), (-95, 135, 2.2)]
    for angle, sun, waggle in dances:
        b = bearing(angle, sun)
        print(f"{angle:4}° from vertical, {waggle} s: "
              f"{distance_km(waggle):.1f} km to the {compass(b)} ({b:.0f}°)")
