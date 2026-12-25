"""Will the last plant get as much water as the first?"""
from math import pi

def friction(litres_h, length, inner_mm):
    """Pressure lost in a smooth plastic pipe, in metres of water."""
    q = litres_h / 3.6e6                                # m3 per second
    d = inner_mm / 1000
    v = q / (pi * d * d / 4)
    re = max(1.0, v * d / 1.0e-6)
    f = 64 / re if re < 2300 else 0.316 / re ** 0.25    # Blasius
    return f * length / d * v * v / (2 * 9.81)

def drip_line(plants, spacing, litres_h=2.0, inner_mm=13.6):
    """Flow shrinks along the line, so add up the loss plant by plant."""
    loss = 0.0
    for beyond in range(plants, 0, -1):
        loss += friction(beyond * litres_h, spacing, inner_mm)
    return loss

if __name__ == "__main__":
    rows, plants = 6, 24
    flow = rows * plants * 2.0
    print(f"{rows * plants} drippers of 2 l/h: {flow:.0f} l/h in all")
    print(f"along one 12 m drip line: {drip_line(plants, 0.5):.2f} m lost")
    for mm in (13.6, 20.4, 28.0):
        print(f"40 m of main pipe, {mm} mm inside: "
              f"{friction(flow, 40, mm):5.2f} m lost")
    for name, day in [("April", 1.5), ("July, hot", 6.0)]:
        litres = day * 47
        print(f"{name}: {litres:.0f} litres a day, "
              f"{60 * litres / flow:.0f} minutes of dripping")
