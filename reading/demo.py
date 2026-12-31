"""Check the rational retreat rule and integrate its renewal law.

Run from the project root with python -I -S -B reading/demo.py.
The threshold and the two polynomial sign checks are rational. The
integrals are numerical diagnostics for the continuous observation rule.
"""

from fractions import Fraction as Q
from math import comb, exp, expm1, fsum, log1p


def require(ok):
    if not ok:
        raise ArithmeticError("The retreat-rule check failed.")


def width(x):
    """Allowed retreat divided by the record, with x = (scale/record)^2."""
    return x * (14 + 66 * x) / ((1 + x) * (5 + 35 * x))


def positive(poly):
    """Certify the polynomial on [0,1] by 32 Bernstein charts."""
    n = len(poly) - 1
    for j in range(32):
        # Substitute x=(j+s)/32, then change from powers of s to Bernstein.
        powers = [
            sum(Q(poly[i] * comb(i, k) * j ** (i - k), 32**i) for i in range(k, n + 1))
            for k in range(n + 1)
        ]
        for i in range(n + 1):
            b = sum(powers[k] * Q(comb(i, k), comb(n, k)) for k in range(i + 1))
            require(b > 0)


def statistics(panels):
    # Z is the log growth of a fresh exploration. The density is S/y.
    # At t = 3 the survival S is already less than 1e-32.
    dx = 3 / panels
    rows = []
    for j in range(panels + 1):
        t = j * dx
        d = expm1(2 * t)
        S = exp(-5 * d / 28 - 35 * t / 66 - (520 / 1617) * log1p(7 * d / 40))
        y = width(1 / (1 + d))
        weight = dx * (1 if j in (0, panels) else 4 if j % 2 else 2) / 3
        loss = S * (1 - y) ** 2 / y
        rows.append((weight * S, weight * loss, weight * loss * (1 + d)))
    mean, a, b = map(fsum, zip(*rows))
    return mean, a / (2 * mean), 0.5 + (a + b) / (8 * mean)


def main():
    print("Brownian search with continuous observation, D = L = 1.")
    c = 2 * (1 - width(Q(1, 4)))
    require(c == Q(306, 275))
    print(f"Scale 1 and record 2 give a return threshold of {c} = {float(c):.7f}.")

    # These two factors occur after clearing the positive denominators
    # in the short certificate on page 11 of records.pdf.
    positive((9, -50, -127, 1960))
    positive((1, -13, 426, 966, -7515, 8183))
    print("Exact sign checks passed for the elementary bounds 0.95 <= C* < 0.96.")
    a, b = statistics(4096), statistics(8192)
    require(max(abs(x - y) for x, y in zip(a, b)) < 2e-12)
    mean, credit, ratio = b
    require(credit > 0.02 and abs(ratio - 0.95629036158234) < 1e-12)
    print(f"Mean log growth {mean:.9f}. Initial credit {credit:.8f} exceeds 0.02.")
    print(f"Rational policy, worst-case coefficient by quadrature   {ratio:.11f}")
    print("Optimal coefficient, rounded from the paper's bounds   0.95628897649")
    print("See records.pdf, pages 3 and 6-12. Run certify.py for the tight bounds.")


if __name__ == "__main__":
    main()
