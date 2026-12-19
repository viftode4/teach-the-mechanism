# Do repairs tell us which step must come first?

**Do not teach a universal cabin prerequisite.** Read these three original
CSV excerpts by opening the files under ../official/annots matching each ID.

* 9051-c12a rows 2–5. Base onto chassis is marked wrong order. The person removes it, fits cabin to interior and puts the base back correctly.
* 9076-c06a rows 5–6. Cabin before base, both correct. An earlier light detachment is marked mistaken.
* 9033-c06a rows 3–6. Same toy code as the second example. Base before cabin, both correct, no intervening base removal. Every row is correct.

The second demonstration would support copying that order. The third directly
challenges saying it is necessary. A requirement for a completely clean donor
eliminates the second demonstration because of a different part. Seven targets
across the release have the correct reverse order with no recorded removal
between. Five lack any clean eligible donor. The other two have clean donors
that do not show cabin first. Zero such conflicts among issued cards therefore
does not validate the instruction. Same toy code does not establish identical
physical state, geometry or subassembly. Absence of a detach is annotation evidence only.

## Replay

From cards/ run Python 3.10+ on CPU. No third-party dependencies.

    python3 cards.py | diff results.txt -
    python3 check.py | diff check.txt -

The first regenerates decisions.csv. The second uses exact fractions, checks
the examples and lists the donors for the seven counterexamples. Source and
attribution in ../README.md and ../official, Assembly101 mistake detection
6f3a953267ffb86cdeabf6751af05a75a011a4f8, Sener et al. and Ding et al.,
CC BY-NC 4.0. Derived analysis and group assignments by SLIME. Research only.

## Rebuild the inputs

The repo does not contain the dataset or scores.csv. Both are rebuilt from the
public Assembly101 mistake-detection annotations (CC BY-NC 4.0, not
redistributed here). Needs curl, sha256sum and uv. From recovery/ run:

    ./fetch.sh

It downloads the annotation CSVs from the pinned commit
6f3a953267ffb86cdeabf6751af05a75a011a4f8 into recovery/official/annots/,
checks each against recovery/SHA256SUMS (stops on any mismatch, never
overwrites a differing file), then runs before.py to write recovery/scores.csv.
That last step is:

    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 uv run --no-project --python 3.13 --with scikit-learn==1.7.2 python before.py

Then replay from recovery/cards/ (cards.py reads ../scores.csv and
../official/annots relative to the current directory):

    python3 -I cards.py | diff results.txt -
    python3 check.py | diff check.txt -

Use -I for cards.py only. check.py imports cards.py from its own directory,
which -I would remove from the path. Both diffs should print nothing.

## Test

Choose one instruction A before B at setup, without seeing the target actions.
A and B are unordered part pairs. Try every other-actor demonstration of the
same toy with two ordered distinct correct attachments. For the main comparison
require every donor row labeled correct. Average uniformly over eligible
donor recordings within target, then sum across targets. The CSV weight
uses all donors, so recompute after filtering as check.py does. These are
expected counts, not independent samples. 330 clean pairings cover 216 of
328 targets. Actor is the code before the hyphen. Only fold columns are used
from ../scores.csv. Training excludes both held-out target groups and donor
actor. Same-toy demonstration is intentional. No raw video inference.

Count first explicit order errors only. For repair evidence require the next
operation on B to detach it and the following one to attach it correctly.
A must be a correct attachment in between with no earlier attach before the
error. There are 90 first errors, 46 with candidates, 36 with exactly one.
Score only the first B when A was not previously or concurrently attached.
An observed repair does not prove which part mattered. A correct B followed
by correct A is a conflict, split by intervening B removal. Correct B without
such a reverse pair stays separate, including missing A. No terminal success
or prevention measured.

| Choice from donor | Cards | Repair matches | Reverse with B retained | Reverse with B removed |
|---|---:|---:|---:|---:|
| Earliest B then nearest A |216|2|60.33|6.5|
| Most frequent first error B then earliest/nearest |216|8.17|36.17|9.5|
| Most repair support then preceding risk rule |216|9.5|32.5|6|
| Require at least three supporting recordings |59.33|6|0|2|
| Require support and veto any training reverse |34.5|1|2|0|
| Fixed cabin rule if shown |51.33|7|0|2|

The fixed rule was picked after inspecting the hits. All six three-support
matches were cabin cases and only two had a single repair candidate. The
fixed rule has three single-candidate matches. Counting correct attachments
even in flawed donors expands the fixed rule to 79.25 cards, 11 matches
and 2.5 retained reversals across 321 eligible targets. The populations
change. The veto checks reverse pairs among first correct attachments in
training, even when later removed. It loses most matches. All comparisons
are exploratory, with different abstention rates. No confirmed improvement
over an external method or human trial. A useful next test would hide variant
IDs and ask whether a visible obstruction distinguishes c12a from c06a.

Made by SLIME

## Gated donor check (retry-pairs, 13 Dec 2026, annotation evidence only)

Requiring donors to share the optional-part set {light, sound module} leaves
186 of 328 targets with a clean donor (216 ungated). For the seven reversals,
no gated cabin-first card is issued: five have no clean donor, two have donors
showing the target's own base-first order. The light/sound-module split between
c06a recordings exists but does not rescue a cabin-first rule. Script:
gate_count.py (reads cards.py and check.py).

## Per variant, leave-one-actor-out (byvariant.py, 14 Dec)
Fixed cabin-first rule per toy variant (clean other-actor donors only): 54 issued, 7 repair, 2 removed, 0 retained-reverse issued; 274 targets have no clean cabin-first donor.
Leave-one-actor-out per-variant rule (issue only where another actor's recording in that variant repaired with this pair): 15 issued, 6 repair, 0 harmful, 301 silent. Only four variants (a14, c09a, c12d, c01c) ever qualify; c01c's repair is lost because only that actor repaired there. The pair itself was picked after seeing repairs, so this is a post hoc lookup per variant, not a part-name rule. Annotation evidence only, no physical trial.
