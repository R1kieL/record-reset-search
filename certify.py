"""Exact interval for the adaptive Brownian search constant. Standard library only.

The polynomial is a trial policy. Its residual gives BOTH bounds. No
accuracy claim about the original floating-point fit is needed.
"""

from fractions import Fraction as F
from pathlib import Path
from math import comb
import sys

HERE = Path(__file__).resolve().parent
LOW = F("0.95628897648570")
HIGH = F("0.95628897648574")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def plus(*terms):
    z = [F(0)] * max(map(len, terms))
    for t in terms:
        for i, a in enumerate(t):
            z[i] += a
    return z


def scale(a, p):
    return [a * x for x in p]


def times(p, q, *tail):
    """Multiply expansions in T_i(2x-1) using cos(i t) cos(j t)."""
    z = [F(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            c = a * b * F(1, 2)
            z[i + j] += c
            z[abs(i - j)] += c
    return times(z, *tail) if tail else z


def dx(p):
    # d T_j(2x-1)/dx = 2 j U_{j-1}(2x-1)
    z = [F(0)] * (len(p) - 1)
    for j in range(1, len(p)):
        for i in range(j - 1, -1, -2):
            z[i] += (2 if i == 0 else 4) * j * p[j]
    return z


def lower(p):
    return p[0] - sum(map(abs, p[1:]))


def check_policy(w):
    """Bound H/4 on the entire interval by a residual norm."""
    x = [F(1, 2), F(1, 2)]
    d = plus([F(1)], x)
    dw = dx(w)
    require(sum(w) == 2, "wrong initial drawdown")
    require(lower(w) > 0, "width may vanish")
    require(lower(plus(w, times(x, dw))) > 1, "width may exceed record")
    center = (LOW + HIGH) / 2
    r = plus(
        times(d, d, plus([1 - 4 * center], w)),
        times(x, w, w),
        scale(2, times(x, x, d, w, dw)),
    )
    error = sum(map(abs, r)) / 4
    require(LOW < center - error <= center + error < HIGH, "residual bound too large")
    return error


def skew_bounds():
    x = [F(1, 2), F(1, 2)]
    intervals = []
    for fname, kappa, eta, weight in [
        ("half", F(1, 2), F("1.010029427709"), F("3.417615401215")),
        ("twice", F(2), F("3.417615401215"), F("1.010029427709")),
    ]:
        w = read_policy(HERE / (fname + ".txt"))
        d = plus([kappa], x)
        dw = dx(w)
        require(sum(w) == 1 + kappa and lower(w) > 0, "bad skew width")
        require(lower(plus(w, times(x, dw))) > 1, "skew rule crosses home")
        r = plus(
            times(d, d, plus([-1 - eta], w)),
            scale(kappa, times(x, w, w)),
            scale(2, times(x, x, d, w, dw)),
        )
        e = sum(map(abs, r)) / (kappa * kappa)
        require(e < F(1, 10**10), "skew residual too large")
        intervals.append((weight * (eta - e), weight * (eta + e)))
    wsum = F("4.427644828924")
    lo = F(1, 2) + min(t[0] for t in intervals) / (2 * wsum)
    hi = F(1, 2) + max(t[1] for t in intervals) / (2 * wsum)
    require(F("0.889811317437") < lo <= hi < F("0.889811317439"), "directional bounds")
    return lo, hi


def bernstein(p, a, b):
    """Power coefficients of P(a + (b-a)u) to Bernstein coefficients."""
    n = len(p) - 1
    y = [
        sum(p[i] * comb(i, j) * a ** (i - j) for i in range(j, n + 1)) * (b - a) ** j
        for j in range(n + 1)
    ]
    return [
        sum(y[j] * F(comb(i, j), comb(n, j)) for j in range(i + 1))
        for i in range(n + 1)
    ]


def small_policy():
    # Verify polynomial identities for the low-complexity rule at six
    # different points, then check signs on rational subintervals.
    p = [9, -50, -127, 1960]
    q = [1, -13, 426, 966, -7515, 8183]
    for j in range(6):
        x = F(j, 5)
        w = 2 + F(4, 5) * (1 - x) / (1 + 7 * x)
        dw = -F(32, 5) / (1 + 7 * x) ** 2
        h = (1 + w + x * w**2 / (1 + x) ** 2 + 2 * x**2 * w * dw / (1 + x)) / 4
        denom = (1 + x) ** 2 * (1 + 7 * x) ** 3
        require(
            (h - F(19, 20)) * 25 * denom
            == x * (1 - x) * sum(c * x**i for i, c in enumerate(p)),
            "lower identity",
        )
        require(
            (F(24, 25) - h) * 100 * denom == sum(c * x**i for i, c in enumerate(q)),
            "upper identity",
        )
    for poly in [p, q]:
        for j in range(32):
            require(min(bernstein(poly, F(j, 32), F(j + 1, 32))) > 0, "Bernstein sign")


def check_simple_cost(z):
    """Bound the integrated cost of the rational rule by a linear residual."""
    require(sum(z) == 4, "bad initial value in the evaluation polynomial")
    c = F("0.95629036158234")
    x = [F(1, 2), F(1, 2)]
    d = plus([F(1)], x)
    num = plus([14], scale(66, x))
    den = plus([5], scale(35, x))
    r = plus(
        scale(2 - 8 * c, times(num, den, d, d)),
        times(num, num, d, d),
        times(z, den, den, d, d),
        scale(2, times(x, z, num, den)),
        scale(2, times(x, x, d, dx(z), num, den)),
    )
    # The denominator in the cost residual is 8*num*den*d^2 >= 560.
    error = sum(map(abs, r)) / 560
    require(error < F(1, 10**12), "cost residual too large")
    return error


def read_policy(path=HERE / "policy.txt"):
    return [F(s) for s in path.read_text(encoding="ascii").split()]


def main():
    small_policy()
    lo, hi = skew_bounds()
    print(
        "Directional example, normalized weighted value (rounded):",
        float(lo),
        float(hi),
    )
    cost_err = check_simple_cost(read_policy(HERE / "evaluation.txt"))
    w = read_policy(Path(sys.argv[1])) if len(sys.argv) > 1 else read_policy()
    err = check_policy(w)
    print("Rational policy: 19/20 <= H/4 < 24/25 on [0,1].")
    print(f"Degree {len(w) - 1}, exact residual majorant {err}.")
    print("Certified: 0.95628897648570 < C* < 0.95628897648574.")
    print(f"Simple policy cost error bound {cost_err}.")
    print("Certified: simple rule ratio 0.95629036158234 +/- 1e-12.")


if __name__ == "__main__":
    main()
