# How much does memory save in Brownian search?

One target waits at an unknown point on the line. You know only that its distance is at least one. You can observe your Brownian particle and jump home at stopping times.

**When a search on one side has reached twice the distance already checked on the other side, keep going until the particle retreats to about 1.113 times that earlier distance.** A rule of this form comes within 0.0000014 of the best possible worst-case coefficient. The simple version uses a rational function.

[Read the paper](output/pdf/records.pdf) · [Use the rule on page 3](output/pdf/records.pdf#page=3) · [Check the certificates](certify.py) · [Recompute the constants](policy.py)

## The guarantee

The sharp value of the minimum over policies of the supremum over signed targets of diffusivity times mean hitting time divided by squared distance is in

**(0.95628897648570, 0.95628897648574).**

This is an attainable value with continuous observation, instantaneous free returns and a strictly positive known distance floor. It holds for arbitrary fixed targets, without a prior or feedback from the hidden target. There are only finitely many resets in any finite time interval. The first search scale uses an equilibrium age distribution in log distance. A stage consists of reaching the previous scale, tracking a running maximum and returning after a specified retreat. Then the direction switches. Resetting from a short distance on the wrong side implements each approach. These steps and the initial law matter to the guarantee.

A rate that uses only current position has no finite uniform quadratic coefficient in both directions. For independent timeouts drawn from the same law on each attempt, the best worst-case coefficient is 4, as shown in an earlier [working paper on renewal resetting](https://github.com/R1kieL/brownian-renewal-resetting/blob/v0.1/output/pdf/robust_resetting.pdf). A searcher with history can use much more information. Different intervention costs change the problem.

| What to check | Where |
| --- | --- |
| Can some other use of the history beat the rule? | [Lower bound for arbitrary policies, pp. 4–5](output/pdf/records.pdf#page=4) |
| How is the first exploration initialized? | [Drawdown law and logarithmic renewal, pp. 6–8](output/pdf/records.pdf#page=6) |
| How can one favor a direction? | [Critical trajectory and directional example, pp. 9–10](output/pdf/records.pdf#page=9) |
| Is the decimal just an ODE fit? | [Polynomial bounds valid on the whole interval, pp. 11–12](output/pdf/records.pdf#page=11) |
| Do the conclusions survive a reset delay? | [Static rates and a small-delay bound, pp. 13–14](output/pdf/records.pdf#page=13) |

## Reproduction

Python 3.12 needs no external packages for these checks.

~~~sh
python -B certify.py
python -B replay.py
python -B policy.py
python -B fit.py
~~~

- [certify.py](certify.py) verifies the high-accuracy symmetric bounds and an unequal-priority example with exact fractions. It also verifies the short rational-rule inequality and the integrated cost of that rule.
- [replay.py](replay.py) converts the symmetric witnesses to integer power polynomials. It checks the signs by a separate Bernstein subdivision method, then requires a deliberately corrupted sign claim to fail.
- [policy.py](policy.py) gives reset thresholds at selected records and integrates the renewal law numerically. It does not simulate time-discretized Brownian paths.
- [fit.py](fit.py) regenerates the four text files by decimal collocation. The default invocation compares them with the supplied witnesses. Pass two arguments, --out and an output directory, to write new files. The proofs of the bounds do not require the polynomial fit to be accurate in any unstated norm.

For a concrete threshold, evaluated on the side where a record is currently being extended, use

~~~python
from policy import threshold
print(threshold(record=2, scale=1, simple=True))  # 1.1127272727...
~~~

To regenerate the two figures and [manuscript](paper/records.tex), use the following commands in PowerShell with Tectonic 0.17.0. A first compilation may need to populate its package cache.

~~~powershell
python -m pip install -r requirements.txt
python -B figures.py
$env:SOURCE_DATE_EPOCH = '1798675200'
New-Item -ItemType Directory -Force output/pdf
tectonic --outdir output/pdf paper/records.tex
~~~

## Status and limits

This is an unsigned working paper developed with OpenAI Codex. [Review notes](REVIEW.md) identify the proof steps requiring independent scrutiny. The exact code checks are internal. No independent human peer review or formal proof verification is claimed. The sharp no-delay theorem assumes perfect monitoring. The positive-delay result is an upper bound, not an exact value at finite delay.
