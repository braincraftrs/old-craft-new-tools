"""Turn known weights into a scale factor. Run on your computer."""

def fit(points):
    """Least-squares line through (raw, kg) pairs."""
    n = len(points)
    mean_raw = sum(raw for raw, _ in points) / n
    mean_kg = sum(kg for _, kg in points) / n
    top = sum((r - mean_raw) * (kg - mean_kg) for r, kg in points)
    bottom = sum((r - mean_raw) ** 2 for r, _ in points)
    slope = top / bottom
    return slope, mean_kg - slope * mean_raw

if __name__ == "__main__":
    points = [(84_210, 0), (299_160, 10), (513_890, 20),
              (943_720, 40), (1_373_300, 60)]
    slope, offset = fit(points)
    print(f"{1 / slope / 1000:.2f} counts per gram")
    for raw, kg in points:
        error = (slope * raw + offset - kg) * 1000
        print(f"{kg:3} kg  error {error:+5.0f} g")
