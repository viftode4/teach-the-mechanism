# Held-out mechanism selection

The [current protocol](../PROTOCOL.md) records who chose a case and when.
Use this intake to show the full candidate list and how a case was picked
before either maker saw the item. For a first visit, draw one case. A
single eligible case has no reserve. Record why the inventory contained
only that case. The evaluator still reviews eligibility and scope.

For a fictional run from selection through blinded scoring, use the
[one-case rehearsal](../field/README.md). For real records, follow the
steps below. An independent evaluator must review the selection before
a case enters the held-out series.

## Host and evaluator

1. The outside host defines the actual inventory they can make available
   and records its source, capture time, inclusion boundary and trial
   window. Export it once. Account for each entry in scope, including
   exclusions, duplicates and unavailable items.
2. On eligible items, specify one reversible, low-risk task with an
   observable endpoint. In `evidence` cite a private case record with
   confirmed availability, exact item and revision, a reset check,
   the best matched official instructions and evidence it is held out.
   Group duplicate or equivalent mechanisms under the same family. Keep
   one eligible row for each family and explain the others as exclusions.
   The outside evaluator reviews the boundaries and the exclusions.
3. Before any materials go to makers, freeze the frame, cohort and draw
   size. Replace `PRIVATE_DIR` below with the path to your private folder outside the repository. The outside evaluator records the printed SHA-256, frame code
   and receipt time independently. Keep the actual inventory and case
   identities away from both makers.

   ```sh
   python3 draw.py freeze PRIVATE_DIR/inventory.csv PRIVATE_DIR/frame.json --frame-id site01-a \
     --cohort primary --scope "Site 01 loan inventory export and scheduled cases for January" --count 1
   ```

4. After the commitment, the evaluator generates 32 random bytes once,
   records the time with the commitment and supplies their hex value.
   Give the draw command the commitment from the evaluator's record.

   ```sh
   python3 -c 'import secrets; print(secrets.token_hex(32))'
   python3 draw.py draw PRIVATE_DIR/frame.json FRAME_SHA256 ENTROPY_HEX PRIVATE_DIR/draw.json
   ```

5. The evaluator records the SHA-256 of the resulting draw.json independently. Run the command below on the witnessed receipt.

   ```sh
   python3 -c 'import hashlib, pathlib, sys; print(hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest())' PRIVATE_DIR/draw.json
   ```

   File the result before giving either maker the two matching
   demonstration clips. Keep the entire ranked reserve order private.
   If a selected case becomes unavailable before input release, the
   evaluator records the cause and evidence and moves to the next
   existing reserve. After makers see inputs, preserve any withdrawal as
   attrition in its original cohort. Never redraw based on the quality
   of either maker's work. Publish a deidentified selection and
   attrition trail with the eventual result.

The evaluator checks mechanism families against the other operators'
coded records. The replication evaluator freezes and draws fresh
families in a separate cohort. The script commits what the host wrote
and reproduces the order. The outside audit establishes whether the
inventory was complete, eligibility was honestly coded, and the seed
arrived after commitment.

## Files and requirements

Use Python 3.9 or later from this directory. Copy
[inventory-template.csv](inventory-template.csv) into a private folder.
Give every case and family a lowercase code. Fill all columns. Use
`eligible` or `excluded` for the primary and replication cohorts.
Only a development rehearsal can include `provisional` rows.
Use fresh output paths for each draw and keep real records outside
the public checkout. Run `python3 test_draw.py` for a fictional rehearsal.

Made by SLIME
