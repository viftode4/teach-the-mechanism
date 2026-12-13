# A first visit, from selection to scoring

From the repository root, use Python 3.9 or later.

```sh
python3 -B field/rehearse.py
```

This creates a temporary fictional inventory, draws one case, assigns
nine practice tickets, takes the key file away before scoring, then
rejoins the locked scores to the original assignments. Expect one pass,
five failures, one unresolved interruption, one missing record and one
unused slot. No actual instruction files, learners or outcomes are involved.
The rehearsal also checks mismatched draws, missing and duplicate tickets,
a late success, skipped assignment, changed outcome bytes, score digest
and key. The temporary files disappear on exit.

## Before enrollment

Use the [selection procedure](../selection/README.md), the [private case
sheet](../host-case.md) and the [protocol](../PROTOCOL.md). Arrange local
approval, consent, data handling and a way to stop safely. Check eligibility
before assignment. Keep personal details out of these files.

The evaluator checks the committed frame, independent seed and reproduced
draw. Keep the draw file digest separate from the frame digest. On a
private machine, make a folder named `source` outside this checkout.
Copy the following files into it under these exact names. Preserve original
bytes, including when removing file extensions from copies. For multiple
files, freeze one agreed archive per entry. Keep originals for playback.

| Filename | Contents |
| --- | --- |
| draw.json | Exact selection receipt |
| case | Completed private case sheet, production and receipt evidence |
| scoring | Prompt, first-attempt boundary, endpoint, move codes, stop and assistance rules |
| analysis | Enrollment target, allocation plan, missing data rules and statistical plan |
| learner_view, side_view | Two original recordings, one file each |
| start | Reset reference |
| slime, manufacturer, independent | Three exact participant-facing materials, one file each |

The keeper runs the command below from the repository root. Replace the
paths, codes, planned capacity and final digest with the witnessed values.
The case must be in the selected list. This version does not issue reserves.
Use a positive multiple of three within each site and case. Nine is an
example, not a sample-size recommendation.

```sh
python3 field/visit.py issue PRIVATE/source PRIVATE/run site01 c01 9 DRAW_SHA256
```

Have an independent witness retain the printed **plan digest** before
enrollment. The keeper checks the file hashes in `keeper/key.json` against
the approved materials. The key commits to the materials and order. The
software checks byte identity of the two clips and rejects identical files.
People must verify distinct recordings, correct content, fair resources,
consent and genuine resets. A digest cannot establish any of these.

## At the site

Only the keeper may see `PRIVATE/run/keeper/key.json`. Store it separately.
Give the scorer a **copy of the scorer folder only**, the scoring rules
and the witnessed plan digest. Use separate custodians and storage.
The directory layout alone cannot enforce blinding.

The keeper uses the assignments list from top to bottom. After eligibility
and consent, take the next ticket, record its issue in the private enrollment
log and deliver only the corresponding material. The random ticket serves
as the participant code. Give the scorer that code without the assignment
or issue order. The scorer sees the attempt with the material out of view.
The roster is sorted by random ticket. Do not assign in roster order.

Enter one row per ticket in `visits.csv`. Keep the header unchanged.
Use lowercase codes of up to 64 characters with letters, digits, hyphens
or underscores. Never put names or free-text explanations in the sheet.

| Field | Entry |
| --- | --- |
| reset | yes after verifying the prescribed start. If invalid, stop and preserve the deviation for review. |
| first_move | Frozen case code, including a code for no movement |
| endpoint | success, failed, abandoned, timeout, stop, interrupted, missing or unused |
| elapsed_ms | Integer milliseconds from permission to touch to the end of the first attempt, maximum 90000 |
| wrong_moves | Nonnegative integer per the frozen rules |
| assisted | yes or no |
| reason | Coded reason required except for success and timeout |

Success at 90000 ms counts if observed by the limit and unaided. Timeout
requires 90000 ms. Stop, abandonment, failure and assisted completion fail.
Record any subsequent recovery separately. Interruption stays unresolved
for the prespecified missing-data procedure. For missing (issued without
an observation) or unused (never assigned), enter only ticket, endpoint
and reason. Unused slots must form the tail of the keeper's list. Retain
withdrawals in the enrollment accounting subject to consent. Never replace
a participant because an outcome is missing.

## Lock first, then join

The scorer checks all records and locks them **without the key**.

```sh
python3 field/visit.py lock BLIND/scorer PLAN_SHA256
```

An independent witness retains the printed **score digest** and timestamp
before the scorer returns the folder. The evaluator brings the locked
copy and key together privately.

```sh
python3 field/visit.py reveal BLIND/scorer PLAN_SHA256 SCORE_SHA256 PRIVATE/run/keeper/key.json PRIVATE/rows.json
```

The evaluator verifies the issue log against the joined rows and audits
any deviation. On a mismatch preserve all files for review. Do not
regenerate the order or silently edit a locked sheet. Files are created
once. The output contains private ticket codes, raw observations and
assignments. Do not post it. Produce a separately reviewed anonymized
release with the frozen analysis, including failure and missingness counts.
This tool computes no pooled effect, confidence interval or eligibility
certification. Development cases remain ineligible.

Made by SLIME
