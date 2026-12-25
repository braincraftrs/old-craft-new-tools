"""A very small structural solver for one hoop (2D frame, metres, kN)."""
import numpy as np

def hoop(width=6.0, wall=1.6, ridge=3.4, n=12):
    """Gothic hoop: straight walls, two arcs that meet at a point."""
    half, rise = width / 2, ridge - wall
    bulge = 0.10 * np.hypot(half, rise)
    s = np.linspace(0, 1, n + 1)
    side = np.column_stack([s * half, wall + s * rise])
    normal = np.array([-rise, half]) / np.hypot(rise, half)
    side = side + np.outer(4 * s * (1 - s) * bulge, normal)
    leg = np.column_stack([np.zeros(5), np.linspace(0, wall, 6)[:-1]])
    left = np.vstack([leg, side])
    right = left[:-1][::-1] * [-1, 1] + [width, 0]
    pts = np.vstack([left, right])
    return pts, [(i, i + 1) for i in range(len(pts) - 1)]

def truss(pts):
    """Extra bars: a tie above head height and two struts to the roof."""
    last, side, roof = len(pts) - 1, 7, 12
    mid = len(pts)
    pts = np.vstack([pts, [(pts[side] + pts[last - side]) / 2]])
    return pts, [(side, mid), (mid, last - side), (mid, roof),
                 (mid, last - roof)]

def solve(pts, bars, load, tube_of, feet, e=2.1e8):
    """load(p, q) gives kN/m on bar p-q as (x, y); tube_of(bar) gives
    (I, area). Returns moments per bar, foot forces and movement."""
    n = 3 * len(pts)
    K, F, parts = np.zeros((n, n)), np.zeros(n), []
    for bar in bars:
        p, q = pts[bar[0]], pts[bar[1]]
        L = np.hypot(*(q - p))
        c, s = (q - p) / L
        inertia, area = tube_of(bar)
        a, b = e * area / L, e * inertia / L ** 3
        B = np.array([[12*b, 6*b*L, -12*b, 6*b*L],
                      [6*b*L, 4*b*L*L, -6*b*L, 2*b*L*L],
                      [-12*b, -6*b*L, 12*b, -6*b*L],
                      [6*b*L, 2*b*L*L, -6*b*L, 4*b*L*L]])
        k = np.zeros((6, 6))
        k[np.ix_([1, 2, 4, 5], [1, 2, 4, 5])] = B     # bending
        k[np.ix_([0, 3], [0, 3])] = [[a, -a], [-a, a]]  # stretching
        R = np.eye(6)
        R[0:2, 0:2] = R[3:5, 3:5] = [[c, s], [-s, c]]
        wx, wy = load(p, q) if abs(bar[0] - bar[1]) == 1 else (0, 0)
        u, v = c * wx + s * wy, c * wy - s * wx       # along, across
        f = L / 2 * np.array([u, v, v * L / 6, u, v, -v * L / 6])
        ix = [3 * j + m for j in bar for m in range(3)]
        K[np.ix_(ix, ix)] += R.T @ k @ R
        F[ix] += R.T @ f
        parts.append((ix, k @ R, f))
    fixed = [3 * j + m for j in feet for m in range(3)]
    free = np.setdiff1d(np.arange(n), fixed)
    d = np.zeros(n)
    d[free] = np.linalg.solve(K[np.ix_(free, free)], F[free])
    ends = [k @ d[ix] - f for ix, k, f in parts]
    moment = [max(abs(x[2]), abs(x[5])) for x in ends]
    react = (K @ d - F).reshape(-1, 3)
    return moment, react[list(feet)], d.reshape(-1, 3)
