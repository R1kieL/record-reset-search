"""Optional regeneration of the trial and integration polynomials.

Use decimal collocation only to discover witnesses. certify.py does not
import this module. With no arguments, compare to the two supplied files.
"""

import argparse
from decimal import Decimal as D, localcontext
from math import cos, pi
from pathlib import Path

N = 120


def row(x):
    v, der = [D(1), 2 * x - 1], [D(0), D(2)]
    for _ in range(N):
        v.append((4 * x - 2) * v[-1] - v[-2])
        der.append((4 * x - 2) * der[-1] - der[-2] + 4 * v[-2])
    return v, der


def nodes():
    for j in range(N + 1):
        x = D((1 + cos(pi * (j + 0.5) / (N + 1))) / 2)
        for _ in range(3):
            v, der = row(x)
            x -= v[-1] / der[-1]
        v, der = row(x)
        yield x, v[:-1], der[:-1]


def solve(matrix):
    """Solve an augmented system with partial pivoting."""
    a = matrix
    n = len(a)
    for i in range(n):
        k = max(range(i, n), key=lambda j: abs(a[j][i]))
        a[i], a[k] = a[k], a[i]
        tail = a[i][i + 1 :]
        for j in range(i + 1, n):
            f = a[j][i] / a[i][i]
            a[j][i + 1 :] = [u - f * v for u, v in zip(a[j][i + 1 :], tail)]
    c = [D(0)] * n
    for i in reversed(range(n)):
        c[i] = (a[i][-1] - sum(x * y for x, y in zip(a[i][i + 1 : n], c[i + 1 :]))) / a[
            i
        ][i]
    return c


def update(c, grid, linear=False, kappa=D(1)):
    a = []
    for x, v, d in grid:
        b = kappa * x / (kappa + x) ** 2
        g = x**2 / (kappa + x)
        if linear:
            w = 2 + D(4) * (1 - x) / (5 * (1 + 7 * x))
            j = b + 1 / (2 * w)
            k = g
            rhs = -1 - w / 2
        else:
            w = sum(s * t for s, t in zip(c, v))
            dw = sum(s * t for s, t in zip(c, d))
            j = 1 + 2 * b * w + 2 * g * dw
            k = 2 * g * w
            rhs = -1 + b * w * w + 2 * g * w * dw
        a.append([j * s + k * t for s, t in zip(v, d)] + [D(-1), rhs])
    a.append([D(1)] * (N + 1) + [D(0), D(4 if linear else 1 + kappa)])
    return solve(a)[:-1]


def encode(c, total):
    nums = [a.quantize(D("1e-24")) for a in c]
    nums[0] = total - sum(nums[1:])
    return "".join(f"{x:.24f}\n" for x in nums).encode("ascii")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="Write regenerated files here")
    args = parser.parse_args()
    with localcontext() as ctx:
        ctx.prec = 44
        grid = list(nodes())
        files = []
        for name, kappa in [("policy", D(1)), ("half", D(".5")), ("twice", D(2))]:
            c = [1 + kappa] + [D(0)] * N
            for _ in range(9):
                old, c = c, update(c, grid, kappa=kappa)
                if max(abs(a - b) for a, b in zip(c, old)) < D("1e-32"):
                    break
            files.append((name + ".txt", encode(c, 1 + kappa)))
        z = update([], grid, linear=True)
        files.append(("evaluation.txt", encode(z, 4)))
        for filename, blob in files:
            if args.out:
                args.out.mkdir(exist_ok=True, parents=True)
                (args.out / filename).write_bytes(blob)
                print("Wrote", filename)
            else:
                if blob != Path(__file__).with_name(filename).read_bytes().replace(
                    b"\r\n", b"\n"
                ):
                    raise ValueError(f"Different witness in {filename}")
                print("Reproduced", filename)


if __name__ == "__main__":
    main()
