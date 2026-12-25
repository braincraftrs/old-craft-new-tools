"""The solver against textbook answers."""

import sys

sys.path[:0] = ["ch08"]
import numpy as np
from frame import hoop, truss, solve
from loads import tube, snow, wind

I, A, W = tube(60.3, 2.0)
# 1. beam, both ends fixed, 6 m, 1 kN/m: moment wL2/12, sag wL4/384EI
pts = np.column_stack([np.linspace(0, 6, 13), np.zeros(13)])
bars = [(i, i + 1) for i in range(12)]
m, r, d = solve(pts, bars, lambda p, q: (0, -1.0), lambda b: (I, A), (0, 12))
assert (
    abs(max(m) - 3.0) < 1e-6
    and abs(-d[6, 1] - 6**4 / 384 / 2.1e8 / I) < 1e-6
    and abs(r[:, 1].sum() - 6) < 1e-9
)
# 2. portal frame, pinned-free check by energy: forces must balance on the braced hoop
pts, bars = hoop()
n = len(bars)
feet = (0, len(pts) - 1)
P2, extra = truss(pts)
for name, load in (("snow", snow(0.8, 1.5)), ("wind", wind(30, 1.5))):
    total = sum(
        np.array(load(pts[a], pts[b])) * np.hypot(*(pts[b] - pts[a]))
        for a, b in bars
    )
    for P_, B in ((pts, bars), (P2, bars + extra)):
        m, r, d = solve(P_, B, load, lambda b: (I, A), feet)
        assert np.allclose(r[:, :2].sum(0), -total, atol=1e-8)
# 3. semicircle, fixed ends, load on the plan: against a mesh 4 times finer


def arch(k):
    a = np.linspace(np.pi, 0, k + 1)
    p = np.column_stack([3 * np.cos(a), 3 * np.sin(a)])
    L = np.hypot(*(p[1] - p[0]))
    return max(
        solve(
            p,
            [(i, i + 1) for i in range(k)],
            lambda u, v: (0, -abs(v[0] - u[0]) / L),
            lambda b: (I, A),
            (0, k),
        )[0]
    )


assert abs(arch(24) / arch(96) - 1) < 0.02
print("frame solver agrees with the textbook")
