#!/usr/bin/env python3
"""Second, independent audit of the geometry problems.

verify.py's sympy checks follow each problem's own solution method. This script recomputes the
geometry answers a *different* way, straight from the problem statement: explicit coordinates,
the shoelace formula, brute-force searches, and numeric integration on a fine grid or by random
sampling. Each result is compared with answerNumeric to a tolerance suited to the method.

Usage:  python3 scripts/audit_geometry.py
"""
import json
import math
import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MED = {p['id']: p for p in json.loads((ROOT / 'data/problems/medium.json').read_text())}
random.seed(1)


def shoelace(pts):
    return abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]))) / 2


def grid_area(inside, x0, x1, y0, y1, n=1500):
    """Midpoint-rule area of {inside(x, y)} on a fine grid."""
    dx, dy = (x1 - x0) / n, (y1 - y0) / n
    count = sum(inside(x0 + (i + 0.5) * dx, y0 + (j + 0.5) * dy) for i in range(n) for j in range(n))
    return count * dx * dy


def monte_carlo_volume(inside, box, n=400_000):
    (x0, x1), (y0, y1), (z0, z1) = box
    hits = sum(inside(random.uniform(x0, x1), random.uniform(y0, y1), random.uniform(z0, z1)) for _ in range(n))
    return hits / n * (x1 - x0) * (y1 - y0) * (z1 - z0)


def bisect(f, lo, hi, it=200):
    for _ in range(it):
        mid = (lo + hi) / 2
        if (f(lo) < 0) == (f(mid) < 0):
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def dist(p, q):
    return math.hypot(p[0] - q[0], p[1] - q[1])


AUDITS = {}


def audit(pid, tol):
    def deco(fn):
        AUDITS[pid] = (fn, tol)
        return fn
    return deco


@audit('m001', 2e-3)
def _():
    # Sphere radius 5 at the origin; cylinder axis = z, rims at z = ±4. A rim point (r, 0, 4)
    # lies on the sphere: find r numerically, then sample the cylinder's volume by Monte Carlo.
    r = bisect(lambda q: q * q + 16 - 25, 0, 5)
    return monte_carlo_volume(lambda x, y, z: x * x + y * y <= r * r and abs(z) <= 4, ((-r, r), (-r, r), (-4, 4)))


@audit('m002', 1e-9)
def _():
    # Lateral surface of a cone by integrating circumference along the slant: dA = 2π ρ ds.
    n, slant = 100_000, math.hypot(6, 8)
    lateral = sum(2 * math.pi * 6 * (i + 0.5) / n * slant / n for i in range(n))
    return lateral + math.pi * 36


@audit('m003', 2e-3)
def _():
    return grid_area(lambda x, y: x * x + y * y <= 100 and (x - 10) ** 2 + y * y <= 100, 0, 10, 0, 10)


@audit('m004', 1e-12)
def _():
    return bisect(lambda d: math.pi * d - 2 * 3 * 1.5, 0, 10)


@audit('m005', 5e-3)
def _():
    # Regular hexagon with side 4 centred at the origin; inscribed circle radius = apothem.
    verts = [(4 * math.cos(k * math.pi / 3), 4 * math.sin(k * math.pi / 3)) for k in range(6)]
    apothem = min(abs(x1 * y2 - x2 * y1) / dist((x1, y1), (x2, y2)) for (x1, y1), (x2, y2) in zip(verts, verts[1:] + verts[:1]))
    return shoelace(verts) - math.pi * apothem ** 2


@audit('m006', 3e-3)
def _():
    r = bisect(lambda q: 4 * math.pi * q * q - 144 * math.pi, 0, 20)
    s = 2 * r / math.sqrt(3)  # cube with half-diagonal r
    h = s / 2
    return monte_carlo_volume(lambda x, y, z: x * x + y * y + z * z <= r * r and not (abs(x) <= h and abs(y) <= h and abs(z) <= h),
                              ((-r, r), (-r, r), (-r, r)), n=600_000)


@audit('m007', 1e-12)
def _():
    over = (22 - 10) / 2
    height = math.sqrt(10 ** 2 - over ** 2)
    return dist((0, 0), (over + 10, height))  # bottom-left corner to the far top corner


@audit('m008', 2e-3)
def _():
    r = math.hypot(10, 24) / 2
    return grid_area(lambda x, y: x * x + y * y <= r * r and not (abs(x) <= 12 and abs(y) <= 5), -r, r, -r, r)


@audit('m009', 1e-12)
def _():
    # Lamp at x = 0, person at x = 12 (height 6), shadow tip at x = 20. The light ray from the
    # lamp top passes the head: find the lamp height by requiring collinearity.
    return bisect(lambda hh: (6 - hh) / 12 - (0 - hh) / 20, 0, 100)


@audit('m010', 1e-12)
def _():
    A, B, C = (0, 0), (10, 0), (3, 7)  # any triangle with AB = 10 works for a ratio
    t = 4 / 10
    D, E = (A[0] + t * (B[0] - A[0]), A[1] + t * (B[1] - A[1])), (A[0] + t * (C[0] - A[0]), A[1] + t * (C[1] - A[1]))
    return shoelace([D, B, C, E]) / shoelace([A, D, E])


@audit('m011', 1e-12)
def _():
    C, A, B = (0, 0), (0, 6), (8, 0)
    ux, uy = (B[0] - A[0]) / 10, (B[1] - A[1]) / 10
    t = (C[0] - A[0]) * ux + (C[1] - A[1]) * uy  # projection of C onto AB, measured from A
    return min(t, 10 - t)


@audit('m012', 1e-12)
def _():
    # Tree at x = 0, mirror at x = 15, eye at (17, 1.6). Reflect the eye below ground: the line
    # from the treetop to the reflected eye passes through the mirror point.
    return bisect(lambda hh: (hh - (-1.6)) / (0 - 17) - (hh - 0) / (0 - 15), 0, 100)


@audit('m013', 1e-12)
def _():
    return 21 * math.sqrt(50 / 18)


@audit('m014', 1e-9)
def _():
    # Build the trapezoid in coordinates (height and offset chosen so that AC = 14), then
    # intersect the diagonals.
    hgt = 6.0
    off = math.sqrt(14 ** 2 - hgt ** 2) - 15  # D at (off, hgt), C at (off + 15, hgt); A=(0,0), B=(6,0)
    A, B, C, D = (0, 0), (6, 0), (off + 15, hgt), (off, hgt)
    def line(P, Q):
        return lambda s: (P[0] + s * (Q[0] - P[0]), P[1] + s * (Q[1] - P[1]))
    ac, bd = line(A, C), line(B, D)
    s = bisect(lambda s_: (ac(s_)[0] - B[0]) * (D[1] - B[1]) - (ac(s_)[1] - B[1]) * (D[0] - B[0]), 0, 1)
    return dist(A, ac(s))


@audit('m015', 1e-12)
def _():
    return bisect(lambda s: s / 8 + s / 6 - 1, 0, 6)


@audit('m016', 1e-12)
def _():
    return math.sqrt(625 - 49) - math.sqrt(625 - 225)


@audit('m017', 1e-6)
def _():
    # Brute force: shortest path on the surface between opposite corners of a 4×5×20 box. Every
    # geodesic between opposite corners crosses exactly two faces; try all edges it can cross and
    # all crossing points along that edge.
    dims = (4, 5, 20)
    best = math.inf
    for i in range(3):
        for j in range(3):
            if i == j:
                continue
            k = 3 - i - j
            a, b, c = dims[i], dims[j], dims[k]
            # unfold: the path crosses the edge of length c at height h; total = √(a²+h²) + √(b²+(c-h)²)
            n = 20000
            best = min(best, min(math.hypot(a, c * t / n) + math.hypot(b, c - c * t / n) for t in range(n + 1)))
    return best - math.sqrt(sum(d * d for d in dims))


@audit('m018', 1e-12)
def _():
    A, B, C = (-5, 0), (5, 0), (0, 12)
    a, b, c = dist(B, C), dist(A, C), dist(A, B)
    return shoelace([A, B, C]) / ((a + b + c) / 2)


@audit('m019', 1e-9)
def _():
    # Put A=(0,0), B=(w,0), C=(w,h), D=(0,h), P=(x,y). Pick w, solve for the rest, read PD.
    w = 6.0
    x = (9 - 16 + w * w) / (2 * w)  # from PA² - PB²
    y = math.sqrt(9 - x * x)
    hh = y + math.sqrt(25 - (w - x) ** 2)
    return math.hypot(x, hh - y)


@audit('m020', 1e-6)
def _():
    n = 20000
    return min(math.hypot(2, 2 * t / n) + math.hypot(2, 2 - 2 * t / n) for t in range(n + 1))


@audit('m021', 1e-9)
def _():
    a = bisect(lambda q: q * q + (q + 14) ** 2 - 676, 0, 26)
    return a * (a + 14) / 2


@audit('m022', 1e-12)
def _():
    A, B, C = (0, 0), (6, 0), (3, 3 * math.sqrt(3))
    G = ((A[0] + B[0] + C[0]) / 3, (A[1] + B[1] + C[1]) / 3)
    return dist(G, A)


@audit('m023', 1e-12)
def _():
    r = math.hypot(8, 6)
    return 2 * math.sqrt(r * r - 64)


@audit('m024', 1e-9)
def _():
    O, P = (0, 0), (13, 0)
    ang = math.acos(5 / 13)
    A, B = (5 * math.cos(ang), 5 * math.sin(ang)), (5 * math.cos(ang), -5 * math.sin(ang))
    return shoelace([P, A, O, B])


@audit('m025', 2e-3)
def _():
    a = math.radians(135) / 2
    cx = 8 * math.cos(a)  # the chord is the vertical line x = cx; the segment is the part beyond it
    return grid_area(lambda x, y: x * x + y * y <= 64 and x >= cx, -8, 8, -8, 8)


@audit('m026', 1e-12)
def _():
    # Find the circle from three of its points: solve x²+y²-6x+8y-11=0 along y = -4.
    xs = [3 + math.sqrt(11 + 9 + 16), 3 - math.sqrt(11 + 9 + 16)]
    return math.pi * ((xs[0] - xs[1]) / 2) ** 2


@audit('m027', 1e-9)
def _():
    # Centres (0,0) and (13,0). External tangent y = m x + q touching both: distance conditions.
    # Distance from (0,0) is 9 and from (13,0) is 4, both circles below the line:
    # q = 9·√(1+m²) and 13m + q = 4·√(1+m²)  ⇒  13m + 5·√(1+m²) = 0.
    m = bisect(lambda mm: 13 * mm + 5 * math.sqrt(1 + mm * mm), -5, 0)
    q = 9 * math.sqrt(1 + m * m)
    foot = lambda cx, cy: ((cx + m * (cy - q)) / (1 + m * m), (m * cx + m * m * cy + q) / (1 + m * m))  # noqa: E731
    return dist(foot(0, 0), foot(13, 0))


@audit('m028', 1e-12)
def _():
    k = bisect(lambda kk: 4 * kk * 9 * kk - 4 * 9, 0, 10)
    return 13 * k


@audit('m029', 1e-12)
def _():
    return 100 / 30


@audit('m030', 1e-9)
def _():
    A, B, C = (0, 0), (12, 0), (0, 9)
    a, b, c = dist(B, C), dist(A, C), dist(A, B)
    r = shoelace([A, B, C]) / ((a + b + c) / 2)
    return math.pi * r * r


@audit('m099', 1e-9)
def _():
    R = 2 / (2 * math.sin(math.pi / 8))  # circumradius of a regular octagon with side 2
    return shoelace([(R * math.cos(k * math.pi / 4), R * math.sin(k * math.pi / 4)) for k in range(8)])


@audit('m100', 1e-9)
def _():
    A, B = (0, 0), (8, 0)
    C = (7 * math.cos(math.pi / 3), 7 * math.sin(math.pi / 3))
    # circumcentre: x = 4 (perpendicular bisector of AB); equidistant from A and C
    y = bisect(lambda yy: math.hypot(4, yy) - math.hypot(4 - C[0], yy - C[1]), -20, 20)
    return math.hypot(4, y)


def main():
    bad = 0
    for pid, (fn, tol) in AUDITS.items():
        want = MED[pid]['answerNumeric']
        got = fn()
        ok = abs(got - want) <= tol * max(1, abs(want))
        bad += not ok
        print(f'{"ok " if ok else "BAD"} {pid}: independent {got:.6f}  stored {want:.6f}')
    print(f'\n{len(AUDITS) - bad} of {len(AUDITS)} geometry answers confirmed independently.')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
