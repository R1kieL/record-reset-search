"""Boundary and cycle statistics for two-sided Brownian search.

Only standard Python is needed. Numbers here help use and inspect the rules.
For exact bounds on both sides of the minimax problem, run certify.py.
"""

from functools import lru_cache
from math import exp, expm1, isfinite, log, log1p
from pathlib import Path
from typing import NamedTuple


@lru_cache(maxsize=1)
def coefficients():
    return tuple(map(float, Path(__file__).with_name("policy.txt").read_text().split()))


def chebyshev_w(x, c=None):
    """Evaluate sum_j a_j T_j(2x-1) by Clenshaw's algorithm."""
    c = coefficients() if c is None else c
    a = b = 0.0
    for v in reversed(c[1:]):
        a, b = (4 * x - 2) * a - b + v, a
    return (2 * x - 1) * a - b + c[0]


def width(t, simple=False):
    """Allowed drawdown divided by current record, t = log(record / scale)."""
    if not isfinite(t) or t < 0:
        raise ValueError("The log record ratio must be finite and nonnegative")
    if t == 0:
        return 1.0
    x = exp(-2 * t)
    w = 2 + 0.8 * (1 - x) / (1 + 7 * x) if simple else chebyshev_w(x)
    return min(1.0, x * w / (1 + x))


def threshold(record, scale, simple=False):
    """Return home on retreat to this distance on the selected side."""
    if not (0 < scale <= record < float("inf")):
        raise ValueError("Require 0 < scale <= record < infinity")
    return record * (1 - width(log(record) - log(scale), simple))


def survival_simple(t):
    """Exact formula for the simple rule's log increment survival."""
    if not isfinite(t) or t < 0:
        raise ValueError("Require a nonnegative finite t")
    if t > 6:
        return 0.0  # Below binary64 resolution
    d = expm1(2 * t)
    return exp(-5 * d / 28 - (520 / 1617) * log1p(7 * d / 40) - (35 / 66) * t)


class Cycle(NamedTuple):
    mean_log_gain: float
    mean_fraction_lost: float
    mean_scaled_loss: float
    ratio: float
    startup_allowance: float


def statistics(simple=False, n=4096, width_function=None):
    """Independent quadrature from the survival law. No SDE time stepping.

    Integrate the hazard by Simpson on each [left, right] and also on its
    first half. Use the resulting survivals for the three cycle integrals.
    The cutoff at t=4 is strictly for numerical reporting.
    """
    if not isinstance(n, int) or n <= 0:
        raise ValueError("Require a positive integer panel count")
    dt = 4 / n
    z = a = b = hazard = 0.0
    for i in range(n):
        t = i * dt
        get_width = width_function or (lambda t: width(t, simple))
        h0, h1, h2, h4 = (1 / get_width(t + dt * j / 4) for j in (0, 1, 2, 4))
        ha = hazard + dt * (h0 + 4 * h1 + h2) / 12
        hb = hazard + dt * (h0 + 4 * h2 + h4) / 6
        for s, hz, h, mult in (
            (t, hazard, h0, 1),
            (t + dt / 2, ha, h2, 4),
            (t + dt, hb, h4, 1),
        ):
            surv = survival_simple(s) if simple else exp(-hz)
            w = mult * dt * surv / 6
            contribution = w * h * (1 - 1 / h) ** 2
            z += w
            a += contribution
            b += exp(2 * s) * contribution
        hazard = hb
    return Cycle(z, a, b, 0.5 + (a + b) / (8 * z), a / (2 * z))


def directional(n=4096):
    """Evaluate the directional example. The weighted interval is certified separately."""

    def integrals(name, kappa):
        coeff = tuple(
            map(float, Path(__file__).with_name(name + ".txt").read_text().split())
        )

        def trial(t):
            x = exp(-2 * t)
            return x * chebyshev_w(x, coeff) / (x + kappa)

        return statistics(n=n, width_function=trial)

    a = integrals("half", 0.5)
    b = integrals("twice", 2.0)
    d2 = 0.5 * 3.417615401215 / 1.010029427709
    ell = a.mean_log_gain + b.mean_log_gain
    plus = 0.5 + (a.mean_fraction_lost + b.mean_scaled_loss / d2) / (4 * ell)
    minus = 0.5 + (b.mean_fraction_lost + d2 * a.mean_scaled_loss) / (4 * ell)
    return (
        plus,
        minus,
        (3.417615401215 * plus + 1.010029427709 * minus) / 4.427644828924,
    )


if __name__ == "__main__":
    print("Directional example (+, -, weighted):", directional())
    for simple in [True, False]:
        v = statistics(simple)
        print("Rational rule" if simple else "Polynomial rule")
        print("  E[log R]         %.11f" % v.mean_log_gain)
        print("  Limiting ratio   %.13f" % v.ratio)
        print("  Past loss credit %.11f" % v.startup_allowance)
        for r in [1.0, 1.25, 1.5, 2.0, 3.0, 5.0]:
            print(
                "  Record %4.2f -> return on retreat to %.7f"
                % (r, threshold(r, 1, simple))
            )
