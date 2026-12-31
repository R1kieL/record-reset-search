"""Rebuild the illustrated guide and the repository plate. Run with Python 3.12."""

import csv

from demo import width
from edition import ITALIC, ROOT, B, Book, D, Edition, F, M, R, S, mix
from experiment import publish
from plate import plate

META = Edition(
    *[
        5,
        "Optimal stopping",
        "When to turn back",
        "#1b5b48",
        "#b24722",
        "#113c32",
        "#a4d2b5",
        "#faf8f0",
        "#e8efe5",
        "#16483b",
        "#bf461d",
        "When should a searcher turn back?",
        "Follow a Brownian particle as a moving retreat threshold signals when to return home and change sides.",
        {"records": 15},
        "When to turn back",
    ]
)


def turn(b):
    b.leaf(
        "A decision",
        "You reach two. Turn back?",
        "A hidden point waits on the line. A Brownian particle can jump home, but it cannot steer. You have searched one unit to the left. On the right you just reached two.",
    )
    b.cap(M, 228, "On the right   /   distance from home")

    def x(a):
        return 63 + a * 87

    for i, r in enumerate([2, 3, 5]):
        y = 283 + 67 * i
        g = r * (1 - width(1 / r**2))
        b.line([(x(0), y), (x(5), y)], b.faint, 0.95)
        for v in range(6):
            b.line([(x(v), y - 3), (x(v), y + 3)], b.gray, 0.56)
        b.line([(x(g), y), (x(r), y)], mix(b.bg, b.a, 0.18), 0.65)
        b.dot(x(r), y, 5.6, b.bg, b.a, 1.55)
        b.dot(x(g), y, 4.6, b.b)
        b.mid(x(g), y - 14, f"{g:.3f}", 13, F, b.b)
        b.mid(x(r), y - 14, str(r), 14, F, b.a)
        b.arrow(x(r) - 12, y, x(g) + 6, y, b.a, 1.8, 7.5)
    for v in range(6):
        b.mid(x(v), 445, v, 11.3, S, b.gray)
    b.dot(76, 478, 4.6, b.bg, b.a, 1.25)
    b.text(89, 482, "Farthest point reached", 11.8, S, b.ink)
    b.dot(303, 478, 4.3, b.b)
    b.text(315, 482, "Return at this distance", 11.8, S, b.ink)
    b.rule(508)
    b.heading(550, "Keep going")
    b.para(
        M,
        580,
        490,
        "With the simple rule, wait for a retreat to 306/275, about 1.113. A new record raises the return line. Reach three first and the line moves to 2.280. Reach five and it moves to 4.500.",
        limit=635,
    )
    b.para(
        M,
        666,
        490,
        "The scale is one in this example. A real search ends immediately at first contact, even if the rule would otherwise send the particle home.",
        12.75,
        S,
        b.gray,
        17,
        691,
    )
    b.finish("records", 3, "pp. 1-3   /   The rational retreat rule")


def walk(b):
    b.leaf(
        "The complete rule",
        "Reach, explore, switch",
        "Measure distance in units of the known minimum target distance. The point is fixed. You know neither its side nor its distance beyond this lower bound.",
    )
    steps = [
        (
            "Start once",
            "Toss a fair coin for the first side. Set destination M to 1. Independently draw the first scale m = exp(−A) as on page 5. Start the stage counter n at zero.",
        ),
        (
            "Reach M",
            "If the particle goes the wrong way by 0.01 / (2ⁿ M), return it to zero and try the same side again. Use the same cutoff until the particle reaches M.",
        ),
        (
            "Follow the record b",
            "Starting at M, track the farthest distance b reached in this exploration. Set x = (m/b)². Return home the first time the distance falls to b(1 − y), where",
        ),
        (
            "Switch sides",
            "The final record b becomes both the next destination and the next scale. Increase n by one and repeat from step 2. Jumps take no time and scan no points. Stop at first contact in any step.",
        ),
    ]
    for j, (top, (label, s)) in enumerate(zip([216, 313, 409, 586], steps)):
        b.rule(top - 15)
        b.text(M, top + 14, f"0{j + 1}", 23, D, b.b)
        b.heading(top + 10, label, 109, 420, 19.5)
        b.para(109, top + 35, 421, s, 12.9, B, b.ink, 17.65, top + 78)
    b.mid(308, 522, "y = x(14 + 66x) / [(1 + x)(5 + 35x)]", 20, D, b.a)
    b.link(109, 211, 420, 76, 5)
    b.finish("records", 3, "p. 3   /   Stage n starts at zero, in units with L = 1")


def path(b):
    b.leaf(
        "One simulated path",
        "Watch the line move",
        "This is the first outward exploration of path 174 in the offline experiment. The run has no target, so we can follow every decision the rule would make.",
        True,
    )
    with (ROOT / "path-174.csv").open(encoding="utf-8") as src:
        rows = [tuple(map(float, r)) for r in list(csv.reader(src))[1:]]
    if not all(abs(g - r * (1 - width((m / r) ** 2))) < 3e-8 for t, z, r, m, g in rows):
        raise ArithmeticError("Wrong return curve")
    t0 = rows[0][0]
    t1, z1, r1, m1, g1 = rows[-1]

    def x(t):
        return 76 + 433 * (t - t0) / (t1 - t0)

    def y(v):
        return 472 - 137 * (v - 0.2)

    b.cap(M, 224, "Distance")
    for d in [0.4, 0.8, 1.2, 1.6]:
        b.rule(y(d), 76, 509)
        b.right(65, y(d) + 4, f"{d:.1f}", 11.3, S, b.gray)
    for j, (col, lw) in enumerate([(b.ink, 0.72), (b.a, 1.55), (b.b, 1.5)]):
        line = []
        for r in rows:
            yy = y(r[[1, 2, 4][j]])
            if line and j and yy != line[-1][1]:
                line.append((x(r[0]), line[-1][1]))
            line.append((x(r[0]), yy))
        b.line(line, col, lw, [4, 3] if j == 2 else None)
    b.dot(x(t1), y(z1), 4.85, b.b, b.bg, 0.9)
    b.right(509, 235, f"Record  {r1:.2f}", 12.35, F, b.a)
    b.right(509, 358, f"Return  {g1:.3f}", 12.25, F, b.b)
    for t in [0.92, 1.0, 1.1, 1.2]:
        b.mid(x(t), 490, f"{t:.2f}", 11.1, S, b.gray)
    b.mid(286, 514, "Time since launch, with D = 1", 11.5, S, b.gray)
    for j, (lab, c) in enumerate(
        [("Position", b.ink), ("Record", b.a), ("Return line", b.b)]
    ):
        v = 79 + 147 * j
        b.line([(v, 551), (v + 22, 551)], c, 1.45, [4, 3] if j == 2 else None)
        b.text(v + 29, 555, lab, 12, S, b.ink)
    b.rule(581)
    b.para(
        M,
        613,
        490,
        "The first scale is about 0.695. At the last dot the particle jumps home. Its next destination is 1.80 to the left. That number comes from the high point, even though the jump started much closer in.",
        limit=664,
    )
    b.text(
        M,
        690,
        "Simulated path with record steps of 1/40. The theorem uses continuous observation.",
        11.55,
        S,
        b.a,
        limit=490,
    )
    b.finish("records", 6, "pp. 6-8   /   From a drawdown to the next record")


def age(b):
    b.leaf(
        "The first move",
        "Why randomize the first scale?",
        "Later stages multiply the scale by a random factor. Take logarithms and these multiplications become steps along a ruler. Where should the first stage begin?",
        size=34.7,
    )
    b.cap(M, 230, "Log distance   /   an illustrative sequence")
    marks = [59, 129, 228, 377, 421, 518]
    # Split the first visible interval at log 1, illustrating a stationary age.
    for j, (a, d) in enumerate(zip(marks, marks[1:])):
        c = b.a if j % 2 == 0 else b.b
        b.box(a, 307, d - a - 1, 36, mix(b.bg, c, 0.13))
        b.line([(a, 341), (d - 1, 341)], c, 2.4)
        b.mid((a + d) / 2, 329, "R" if j % 2 == 0 else "L", 13, F, c)
    x = 294
    b.line([(x, 265), (x, 370)], b.ink, 1)
    b.mid(x, 256, "Distance 1", 12, F, b.ink)
    b.mid(x, 389, "log 1 = 0", 11.6, S, b.gray)
    b.line([(228, 288), (228, 301)], b.a, 0.72)
    b.arrow(x - 2, 294, 229, 294, b.a, 1.02, 5.1)
    b.mid(260, 285, "Age A", 11.75, F, b.a)
    b.right(232, 368, "log m = −A", 11.6, S, b.a)
    b.para(
        M,
        431,
        490,
        "Place zero at a typical point of this alternating sequence. A long interval is more likely to contain that point. The time already spent in it, measured along the log ruler, is the age A.",
        limit=486,
    )
    b.rule(507)
    b.heading(544, "A virtual past")
    b.para(
        M,
        571,
        490,
        "If Z is a fresh step length, draw A with density Pr(Z > a) / E[Z] at age a. Set m = exp(−A). No earlier search has to be performed. The first real destination remains one.",
        limit=631,
    )
    b.para(
        M,
        655,
        490,
        "This choice keeps the law unchanged when the log ruler slides. The omitted past leaves enough room in the time bound to pay for wrong-side approaches.",
        12.55,
        S,
        b.gray,
        16.8,
        695,
    )
    b.finish("records", 6, "pp. 6-8   /   Stationary renewal and the initial credit")


def optimum(b):
    b.leaf(
        "The guarantee",
        "What is the price of not knowing?",
        "Free motion has variance 2Dt. For each possible target a, divide the mean search time by a²/D. A policy’s score is the supremum of this ratio over both sides and all allowed distances.",
        size=32.6,
    )
    b.cap(M, 227, "Worst-case coefficient   /   smaller is better")
    for i, (name, val, c) in enumerate(
        [("Best possible", "0.95628897649", b.a), ("Simple rule", "0.95629036158", b.b)]
    ):
        y = 295 + 77 * i
        b.rule(y - 46)
        b.text(M, y, name, 16, D, b.gray)
        b.right(R, y, val, 33.4, D, c)
    b.rule(402)
    b.para(
        M,
        432,
        490,
        "The two scores differ by less than 0.0000014. The optimum is attained. Its retreat boundary comes from a differential equation.",
        limit=478,
    )
    b.heading(512, "Why no policy can do better")
    b.para(
        M,
        539,
        490,
        "Run without a target. The first visit to each point now gives its search time. A function of the position and the two records cannot increase at a reset. Tracking its expected growth gives a bound for every policy that uses only the past.",
        13.25,
        B,
        b.ink,
        18.5,
        604,
    )
    b.para(
        M,
        649,
        490,
        "For the matching strategy, each jump erases squared distance. The renewal calculation adds those losses. The same boundary makes the two estimates agree.",
        12.6,
        S,
        b.a,
        16.8,
        695,
    )
    b.finish("records", 4, "pp. 4-10   /   Lower bound and matching strategy")


def models(b):
    b.leaf(
        "Information and cost",
        "What changes the answer?",
        "A searcher can have a clock, its current position, or the entire path so far. These give different choices even if all jumps are free.",
    )
    rows = [
        (
            "Side known",
            "1/2",
            "The searcher knows which way to try. Repeatedly resetting just across the origin approaches this benchmark.",
        ),
        (
            "Path observed",
            "0.9562889…",
            "The running maximum records where the particle has already been. A new stage can use that information.",
        ),
        (
            "Fresh clock",
            "4",
            "With a fresh independent timeout from one fixed law on every attempt, the earlier renewal study gives the larger optimum shown here.",
        ),
        (
            "Position alone",
            "∞",
            "A continuous rate that is always the same function of position cannot keep the quadratic ratio bounded on both sides.",
        ),
    ]
    for j, (lab, val, s) in enumerate(rows):
        y = 224 + 84 * j
        b.rule(y - 16)
        b.text(M, y + 5, lab, 13.05, F, b.gray)
        b.text(M, y + 44, val, 24.4, D, b.a if j != 3 else b.b)
        b.para(220, y + 3, 311, s, 12.35, S, b.ink, 16.5, y + 55)
    b.rule(542)
    b.heading(581, "A return can cost time")
    b.para(
        M,
        608,
        490,
        "The replay can show hundreds of short failed approaches. Free returns make this viable. With a small delay per jump, use a fixed wrong-side cutoff instead.",
        limit=656,
    )
    b.para(
        M,
        676,
        490,
        "The added cost is at most linear in the scaled delay near zero. The sharp value at positive delay remains open.",
        12.15,
        S,
        b.gray,
        16,
        696,
    )
    b.finish("records", 13, "pp. 13-14   /   Position-dependent rates and delay")


def sources(b):
    b.leaf(
        "Further reading",
        "From a path to a proof",
        "Rewind path 174 in reading/experiment.html. Stop at the first switch. The next scale comes from the last record. The particle now tries the other side.",
    )
    b.routes(
        [
            (2, "How far may the particle retreat?", "records", 3, "p. 3"),
            (3, "How do failed approaches work?", "records", 7, "pp. 7-8"),
            (5, "Where does the age law come from?", "records", 6, "pp. 6-7"),
            (6, "How tight are the decimals?", "records", 11, "pp. 11-12"),
            (7, "What if jumps take time?", "records", 14, "p. 14"),
        ],
        212,
        40,
    )
    b.heading(461, "Recheck the numbers")
    b.text(M, 493, "python -I -S -B reading/demo.py", 14.3, F, b.a)
    b.para(
        M,
        518,
        490,
        "Run from the project root for the exact retreat at two and a numerical integral. Run certify.py and replay.py for two checks of the tight interval.",
        12.4,
        S,
        b.ink,
        16.25,
        557,
    )
    b.cap(M, 585, "Interval for the optimum")
    b.text(
        M, 615, "0.95628897648570  <  C*  <  0.95628897648574", 20, D, b.a, limit=490
    )
    b.references(
        [
            (
                "Carraro, El Karoui and Obłój  ·  The drawdown equation",
                "https://arxiv.org/abs/0902.1328",
            ),
            (
                "Kao, Reif and Tate  ·  Randomized search on a line",
                "https://doi.org/10.1006/inco.1996.0092",
            ),
            (
                "Brownian search with renewal resetting  ·  Earlier working manuscript, v0.1",
                "https://github.com/R1kieL/brownian-renewal-resetting/blob/v0.1/output/pdf/robust_resetting.pdf",
            ),
        ],
        650,
    )
    b.finish()


def build():
    b = Book(META)
    b.cover(
        plate,
        [("When to", D), ("turn back", ITALIC)],
        "A Brownian searcher cannot steer. It can remember the ground it has covered and decide when to jump home.",
        "A stylized random trace and its ascending record. Each new high changes the decision to return.",
        57,
    )
    for page in (turn, walk, path, age, optimum, models, sources):
        page(b)
    b.end(8)
    publish(
        META,
        "records",
        3,
        "The script checks the return distance 306/275 at scale one and record two, then integrates the growth law at two resolutions. The rigorous bounds on the optimal coefficient use the separate certificates in the project.",
    )


if __name__ == "__main__":
    build()
