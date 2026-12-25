"""Works out a coop and a run from the number of hens."""

INSIDE = 0.37        # square metres of floor a hen, with a run (4 sq ft)
SHUT_IN = 0.93       # the same when they can't go out (10 sq ft)
RUN = 0.93           # square metres of run a hen (10 sq ft)
PERCH = 25           # centimetres of perch a hen (10 in)
PER_NEST = 4         # hens that share a nest box
FEEDER = 8           # centimetres of trough a hen (3 in)
FT2, INCH = 10.764, 2.54


def coop(hens):
    nests = max(2, -(-hens // PER_NEST))         # rounded up, two at least
    return {"floor": hens * INSIDE, "floor shut in": hens * SHUT_IN,
            "run": hens * RUN, "perch": hens * PERCH, "nests": nests,
            "feeder": hens * FEEDER}


if __name__ == "__main__":
    for hens in (3, 6, 12):
        c = coop(hens)
        print("%d hens" % hens)
        print("  floor   %4.1f m2 (%3.0f sq ft), and %4.1f m2 (%3.0f sq ft)"
              % (c["floor"], c["floor"] * FT2, c["floor shut in"],
                 c["floor shut in"] * FT2))
        print("          if they must stay in for weeks")
        print("  run     %4.1f m2 (%3.0f sq ft)" % (c["run"], c["run"] * FT2))
        print("  perch   %4d cm (%.0f in), nest boxes %d, trough %d cm"
              % (c["perch"], c["perch"] / INCH, c["nests"], c["feeder"]))
