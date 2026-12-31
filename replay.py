"""Second certificate audit, independent of certify.py and its arithmetic.

Lift the decimal data to integer polynomials in x. Prove pointwise signs
with adaptive Bernstein subdivision. No Chebyshev coefficient norm is used.
"""

from math import comb, lcm
from pathlib import Path
from fractions import Fraction
from dataclasses import dataclass

HERE = Path(__file__).resolve().parent
SCALE = 10**24


@dataclass(frozen=True)
class P:
    c: tuple

    def __add__(self, b):
        if not isinstance(b, P):
            b = P((b,))
        z = [0] * max(len(self.c), len(b.c))
        for p in (self, b):
            for i, a in enumerate(p.c):
                z[i] += a
        return P(tuple(z))

    __radd__ = __add__

    def __mul__(self, b):
        if not isinstance(b, P):
            b = P((b,))
        z = [0] * (len(self.c) + len(b.c) - 1)
        for i, a in enumerate(self.c):
            for j, c in enumerate(b.c):
                z[i + j] += a * c
        return P(tuple(z))

    __rmul__ = __mul__

    def __sub__(self, b):
        return self + (-1) * b

    def diff(self):
        return P(tuple(i * self.c[i] for i in range(1, len(self.c))))


X = P((0, 1))
D = X + 1


def power(name, endpoint):
    f = HERE / f"{name}.txt"
    a = [Fraction(t) * SCALE for t in f.read_text(encoding="ascii").split()]
    if (
        len(a) != 121
        or any(v.denominator != 1 for v in a)
        or sum(a) != endpoint * SCALE
    ):
        raise ArithmeticError("Invalid input")
    s = X * 2 - 1
    v0, v1 = P((1,)), s
    total = v0 * int(a[0]) + v1 * int(a[1])
    for ai in a[2:]:
        v0, v1 = v1, 2 * s * v1 - v0
        total += int(ai) * v1
    return total


def prove(p):
    n = len(p.c) - 1
    choose = [comb(n, j) for j in range(n + 1)]
    den = lcm(*choose)
    a = [x * (den // c) for x, c in zip(p.c, choose)]
    coeff = [sum(a[j] * comb(i, j) for j in range(i + 1)) for i in range(n + 1)]
    stack = [(coeff, 0)]
    count = depth = 0
    while stack:
        b, d = stack.pop()
        if min(b) > 0:
            count += 1
            depth = max(depth, d)
            continue
        if min(b[0], b[-1]) <= 0 or d >= 20:
            raise ArithmeticError(f"Could not certify positivity at depth {d}")
        left, right = [], []
        for k in range(n, -1, -1):
            left.append(b[0] << k)
            right.append(b[-1] << k)
            b = [a + c for a, c in zip(b, b[1:])]
        stack.extend([(left, d + 1), (right[::-1], d + 1)])
    return count, depth


def main():
    w = power("policy", 2)
    z = power("evaluation", 4)
    s = SCALE
    # Width and upper bound after division by 1-x.
    factors = [w]
    coeff = []
    c = 0
    for v in (s * D - X * w).c:
        c += v
        coeff.append(c)
    if coeff.pop() != 0:
        raise ArithmeticError("width at x=1")
    factors.append(P(tuple(coeff)))
    f = s * D * D * (s + w) + X * w * w + 2 * X * X * D * w * w.diff()
    g = 4 * s * s * D * D
    factors.extend([10**14 * f - 95628897648570 * g, 95628897648574 * g - 10**14 * f])
    num = 14 + 66 * X
    den = 5 + 35 * X
    # Rational rule cost. The sign tests are for the ratio itself.
    f = (
        s * D * D * (2 * num * den + num * num)
        + D * D * z * den * den
        + 2 * X * num * den * (z + X * D * z.diff())
    )
    g = 8 * s * D * D * num * den
    factors.extend([10**14 * f - 95629036158134 * g, 95629036158334 * g - 10**14 * f])
    for name, p in zip(
        (
            "positive",
            "below record",
            "optimum lower",
            "optimum upper",
            "rule lower",
            "rule upper",
        ),
        factors,
    ):
        cells, levels = prove(p)
        print(f"{name}: {cells} interval(s), max depth {levels}")
    try:
        prove(factors[2] - 10**3 * g * g)
    except ArithmeticError:
        print("Deliberate sign fault correctly rejected.")
    else:
        raise ValueError("Missed sign fault")


if __name__ == "__main__":
    main()
