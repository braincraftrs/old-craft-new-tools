"""Remove temperature drift, using a week with a constant load."""
from calibrate import fit

def learn(rows):
    """rows: (temp, kg) while the true weight never changed."""
    grams_per_degree, _ = fit(rows)
    return grams_per_degree            # in kg per °C

def correct(kg, temp, k, reference=20.0):
    return kg - k * (temp - reference)
