#!/usr/bin/env bash
# Rebuild the inputs of the recovery-cards replay without shipping the dataset.
# Downloads the Assembly101 mistake-detection annotation CSVs from one pinned
# commit into official/annots/, verifies each against SHA256SUMS, then runs
# before.py to write scores.csv. Safe to re-run. Never overwrites a file whose
# hash differs from SHA256SUMS: it stops with an error instead.
#
# Needs: bash, curl, sha256sum, and uv (https://docs.astral.sh/uv/).
# Dataset licence: CC BY-NC 4.0 (see recovery/cards/README.md). Not redistributed here.
set -euo pipefail

COMMIT=6f3a953267ffb86cdeabf6751af05a75a011a4f8
BASE="https://raw.githubusercontent.com/assembly-101/assembly101-mistake-detection/$COMMIT/annots"

cd "$(dirname "$0")"
mkdir -p official/annots
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

checked=0 fetched=0
while read -r want path; do
  name=${path#official/annots/}
  dest=official/annots/$name
  if [ -e "$dest" ]; then
    have=$(sha256sum "$dest" | cut -d' ' -f1)
    if [ "$have" != "$want" ]; then
      echo "MISMATCH: $dest exists with sha256 $have, expected $want. Not overwriting; remove it or investigate." >&2
      exit 1
    fi
  else
    curl -fsSL --retry 3 -o "$tmp/$name" "$BASE/$name"
    have=$(sha256sum "$tmp/$name" | cut -d' ' -f1)
    if [ "$have" != "$want" ]; then
      echo "MISMATCH: downloaded $name has sha256 $have, expected $want. Not saved." >&2
      exit 1
    fi
    mv "$tmp/$name" "$dest"
    fetched=$((fetched + 1))
  fi
  checked=$((checked + 1))
done < SHA256SUMS

echo "annots: $checked files checked against SHA256SUMS ($fetched downloaded), 0 mismatches"

OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  uv run --no-project --python 3.13 --with scikit-learn==1.7.2 python before.py
echo "wrote $(pwd)/scores.csv"
