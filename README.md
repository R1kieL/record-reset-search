# When should a Brownian searcher turn back?

You have checked one unit to the left. Your particle reaches two on the right. It can jump home, but it cannot steer. **Would you turn back now?**

<p align="center"><a href="reading/output/pdf/guide.pdf"><img src="reading/frontispiece.svg" width="495" alt="A stylized path in green with a staircase marking the farthest point reached." /></a></p>

**[Replay a search path online](https://r1kiel.github.io/record-reset-search/)** · [Download offline HTML](https://github.com/R1kieL/record-reset-search/releases/download/v0.1/experiment.html) · [Recompute the return line](reading/reproduce.md)

[8-page illustrated guide](reading/output/pdf/guide.pdf) · [Guide PDF](https://github.com/R1kieL/record-reset-search/releases/download/v0.1/guide.pdf) · [Full project ZIP](https://github.com/R1kieL/record-reset-search/releases/download/v0.1/record-reset-search-v0.1.zip) · [Release v0.1](https://github.com/R1kieL/record-reset-search/releases/tag/v0.1)

Keep going. With the simple rule and scale one, wait for a retreat to **1.113**. If the particle sets a new record first, update the line.

| Farthest point so far | Jump home at | Allowed retreat |
| ---: | ---: | ---: |
| 2 | 1.113 | 44.36% |
| 3 | 2.280 | 24% |
| 5 | 4.500 | 10% |

## Follow a single path

[Rewind path 174](https://r1kiel.github.io/record-reset-search/#start) or [pause at the first switch](https://r1kiel.github.io/record-reset-search/#switch). The first scale is about 0.695. At the first switch the particle leaves from about 1.255, yet its next destination is **1.80 to the left**. The previous maximum sets that distance. The replay samples discrete records and places no target. A real search stops at first contact.

The [complete rule](output/pdf/records.pdf#page=3) includes an initial random scale and repeated short returns on the wrong side. Check its arithmetic with Python 3.12 and the standard library.

```sh
python -I -S -B reading/demo.py
```

## What is guaranteed?

A target is fixed at an unknown signed position $a$ with $|a|\ge L>0$. Free motion has variance $2Dt$. A single policy minimizes the worst ratio of mean search time to $a^2/D$. With continuous observation, free instant returns and finitely many resets in any bounded time interval, the optimum is **0.95628897649** to eleven decimal places. The rational rule comes within 0.0000014.

[Why no policy does better](output/pdf/records.pdf#page=4) · [Why the first scale is random](output/pdf/records.pdf#page=6) · [What the certified digits mean](output/pdf/records.pdf#page=11) · [What a delay changes](output/pdf/records.pdf#page=14)

## Working papers

- [How much does memory save in Brownian search? The minimax cost of resetting at stopping times](output/pdf/records.pdf) · 15 pages · [LaTeX](paper/records.tex)

[Full result and reproduction](RESEARCH.md) · [Review map](REVIEW.md) · [Manuscript source](paper/records.tex) · [Guide sources and build](reading/BUILD.md) · [File checksums](SHA256SUMS)

An unsigned working paper developed with OpenAI Codex. Independent human peer review is pending.

## Citation and reuse

[Paper citations](CITATION.bib) · [Software citation](CITATION.cff) · [License](LICENSE) · [Research portfolio](https://github.com/R1kieL) · [![Reproduction checks](https://github.com/R1kieL/record-reset-search/actions/workflows/reproduce.yml/badge.svg?branch=main)](https://github.com/R1kieL/record-reset-search/actions/workflows/reproduce.yml?query=branch%3Amain)

Cite the manuscripts by title. The original papers, guide and figures use CC BY 4.0 with attribution to R1kieL. The code uses MIT. The bundled typefaces retain their [own terms](reading/BUILD.md#type).

The [download checksums](https://github.com/R1kieL/record-reset-search/releases/download/v0.1/SHA256SUMS) cover the release assets. The [repository manifest](SHA256SUMS) covers the current checkout. The complete ZIP carries its own manifest. To reproduce those downloads, check out `v0.1` and run `python -I -S -B release.py`. The experiment in the project uses relative links. The single-file download links to the same documents at v0.1 on GitHub. Both run offline.
