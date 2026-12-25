"""One list of rules that beats every clever idea above it."""

def safe(want, seen):
    """want: settings from the controller. seen: measurements.
    Returns safe settings and the list of rules that fired."""
    out, why = dict(want), []

    def rule(broken, text, **force):
        if broken:
            out.update(force)
            why.append(text)

    t = seen.get("t")
    rule(t is None, "no temperature: vents by thermostat only",
         heat=0, fog=0, co2=0)
    rule(seen.get("co2", 0) > 1500, "too much CO2", co2=0)
    rule(out.get("vent", 0) > 0.1, "vent open", co2=0, heat=0)
    rule(seen.get("wind", 0) > 14, "storm", vent=0.0)
    rule(t is not None and t > 38, "too hot", heat=0, lamps=0)
    rule(seen.get("rh", 0) > 90, "too damp for fog", fog=0)
    rule(seen.get("level", 1) < 0.1, "tank empty", pump=0, fog=0)
    # last rule wins, so people come last
    rule(seen.get("co", 0) > 30, "carbon monoxide: burner off, vents open",
         heat=0, co2=0, vent=1.0)
    return out, why

if __name__ == "__main__":
    want = {"heat": 1, "vent": 0.0, "co2": 1, "fog": 0, "pump": 1}
    for seen in [{"t": 14, "rh": 82, "level": 0.7},
                 {"t": 14, "rh": 82, "level": 0.05},
                 {"t": 15, "co": 45, "level": 0.7},
                 {"rh": 80, "level": 0.7}]:
        out, why = safe(want, seen)
        print(", ".join(why) or "all normal")
        print("   ", out)
