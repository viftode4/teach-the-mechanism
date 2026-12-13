# Can seeing the next move give away a mistake?

Consider two attachments of the same kinds of parts, one correct and one
mistaken. If the person immediately removes something after only one of
them, which attachment was wrong?

In 328 Assembly101 sequences we found 178 groups containing both a mistake
and a correct attachment of the same unordered part labels within one
recording. Of 392 error–correct comparisons, a detach followed only the
error 185 times, only the correct action 25 times, and both or neither
182 times. Counting a tie as half and weighting each group equally gives
72.86% concordance. The analogous preceding action gives 37.09%.

Errors often came first. Among the 55 comparisons where the error came
later, the next action favored the error 20 times and the correct action
10 times with 25 ties. A second check matches across recordings on toy
ID, unordered parts, occurrence number and whether the preceding verb
was detach. Among 124 mixed groups the next action gives 74.70%
concordance. Requiring a nonoverlapping action before and after each
attachment leaves 109 groups and 75.60%.

These are dependent comparisons selected for mixed outcomes. A repeated
label can refer to a different physical part, such as another wheel.
The second check can involve different people. This exploratory result
describes annotations. It establishes neither a fault in an existing
model nor a human teaching benefit. For live decisions, freeze the
judgment before watching what happens next.

## Reproduce

Run from this directory with Git and Python 3.9 or later.

```sh
git clone https://github.com/assembly-101/assembly101-mistake-detection.git official
git -C official checkout --detach 6f3a953267ffb86cdeabf6751af05a75a011a4f8
python3 matched.py | diff -u matched.txt -
```

All 3,251 correct or mistaken attachments are candidates. A missing
neighbor counts as no detach in the full analysis. Occurrence counts
include earlier attachment corrections. Each mixed group contributes
every error–correct pair. The script prints raw pair counts and the
unweighted mean of group concordances.

Derived counts from Sener et al., Assembly101 (CVPR 2022), and
[Ding et al., Every Mistake Counts in Assembly](https://arxiv.org/abs/2307.16453).
[Source annotations](https://github.com/assembly-101/assembly101-mistake-detection)
are [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
No videos or annotation files are included.

Made by SLIME
