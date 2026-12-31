"""A topographic interpretation of a seeded running maximum."""

from math import sin
from random import Random

from edition import mix


def silhouette():
    rng = Random(343)
    values = [0.0]
    for j in range(640):
        values.append(values[-1] + rng.gauss(0.0, 1.0))
    return [v - (values[-1] - 13) * i / 640 for i, v in enumerate(values)]


def plate(p):
    bg, fg, c = p.bg, p.fg, p.mark
    v = silhouette()
    idx = v.index(max(v))

    def y(q, x):
        j = max(0, min(round(x + 32), 640))
        return (
            295
            - 6.7 * v[j]
            + q * (72 + 5.7 * v[j])
            + q * (1 - q) * 91 * sin(x * 0.025 + q * 8)
        )

    for i in range(40):
        x = i * 15
        p.line([(x, 26), (x, 354)], mix(bg, fg, 0.12), 0.45)
    for i in range(12):
        p.line([(0, 26 + 30 * i), (576, 26 + 30 * i)], mix(bg, fg, 0.12), 0.45)
    X = idx - 32
    Y = y(0, X)
    # A moving height record is always a step above the current trail.
    for j in range(58):
        t = j / 57
        pts = [(x, y(t, x)) for x in range(-2, 579)]
        p.line(
            pts + [(578, 390), (-2, 390)], fill=mix(fg, bg, 0.82 - t * 0.57), close=True
        )
        p.line(pts, mix(bg, fg, 0.94 - t * 0.29), 0.42)
    p.line([(x, y(0, x)) for x in range(-2, 579)], fg, 1.25)
    up = []
    m = 500
    for x in range(577):
        here = y(0, x)
        if here < m:
            if up:
                up.append((x, m))
            m = here
            up.append((x, m))
    p.line(up + [(577, m)], c, 1.55)
    p.line([(X, 28), (X, 357)], c, 0.8)
    p.dot(X, Y, 8, bg, c, 0.85)
    p.dot(X, Y, 4.2, c)
    for i in range(4):
        p.dot(X + 11 + i * 8, m - 10, 0.88, c)
