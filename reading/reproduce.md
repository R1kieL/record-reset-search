# Check the moving return line

Run these commands from the project root with Python 3.12. They need only the standard library.

~~~sh
python -I -S -B reading/demo.py
python -I -S -B certify.py
python -I -S -B replay.py
~~~

## A threshold and a cost

The [rule on page 3](../output/pdf/records.pdf#page=3) uses the scale $m$ and the current record distance $b$. With $r=(m/b)^2$, the permitted retreat is a fraction $y=r(14+66r)/[(1+r)(5+35r)]$ of the record. At $m=1$ and $b=2$ the return distance is $b(1-y)=306/275$, about 1.113.

[demo.py](demo.py) checks the two polynomial signs in the elementary $0.95\le C_*<0.96$ bound with exact fractions. It also integrates the renewal law numerically at two resolutions. Expect mean log growth near 0.567009, initial credit near 0.217722 and a worst-case coefficient near 0.95629036 for the rational policy.

[certify.py](../certify.py) verifies the narrower bounds for the optimum and evaluates the rational policy using polynomial witnesses. [replay.py](../replay.py) checks signs independently and rejects a deliberately corrupted bound. The stochastic arguments and the need for the initial age are in [pages 4–10](../output/pdf/records.pdf#page=4).

## Replay one path

Open [path 174](https://r1kiel.github.io/record-reset-search/#start) or select **Rewind** in the [offline copy](experiment.html). Path 174 starts to the right with a virtual scale about 0.695. At the first switch its record is 1.80. The next search goes left and uses 1.80 for both its destination distance and its scale. The path is generated without a target. In a real search, first contact ends the experiment.

The motion has variance $2t$. At each sampled position the program chooses a symmetric interval of half-width $h$ small enough to respect the next wall. It draws an independent fair exit sign and numerically inverts the survival function for the time $T$ to leave that interval,

$$
\Pr(T>t)=\frac{4}{\pi}\sum_{k=0}^\infty
\frac{(-1)^k}{2k+1}\exp\!\left[-\frac{(2k+1)^2\pi^2t}{4h^2}\right].
$$

The record advances in increments of $M/40$ from the stage destination $M$. The drawing joins sampled positions by straight segments. These choices make the retreat visible and can change the return time relative to continuous monitoring. The rigorous constants refer to the full history-dependent policy with instantaneous returns and a positive distance floor. [Full reproduction instructions](../RESEARCH.md) include the paper and figures.

The first exploration in [the illustrated guide](output/pdf/guide.pdf#page=4) uses [1,007 recorded positions](path-174.csv) from the same sampler. The CSV is supplied, so rebuilding the PDF needs no JavaScript runtime. If Node.js is available, `node reading/path.cjs --check` compares the printed path to a fresh replay with seed 174. Dropping `--check` rewrites the CSV.
