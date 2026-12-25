"""Dates for one round of queen rearing, from the day you graft."""
from datetime import date, timedelta

STEPS = [(-1, "take the queen out of the starter colony"),
         (0, "graft larvae less than 24 hours old"),
         (1, "count the cells that were accepted"),
         (5, "cells are sealed: don't shake them"),
         (10, "set up the mating colonies"),
         (11, "give each one a sealed cell"),
         (12, "queens emerge"),
         (18, "first mating flights, if it's warm and calm"),
         (26, "look for eggs"),
         (35, "judge the first sealed brood")]

def plan(graft):
    return [(graft + timedelta(days=n), text) for n, text in STEPS]

if __name__ == "__main__":
    for day, text in plan(date(2027, 5, 15)):
        print(f"{day:%a %d %b}  {text}")
