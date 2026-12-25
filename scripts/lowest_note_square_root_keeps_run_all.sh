#!/bin/sh
# Regenerates every log in research/square-root-keeps-20261225/ from the lowest_note_* check scripts.
# Needs Python 3 with numpy, scipy, sympy and mpmath. Each script runs in isolated mode (-I).
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$ROOT/research/square-root-keeps-20261225"
PY="${PYTHON:-python3}"
mkdir -p "$OUT"
for s in projection_checks berger_blocks_isolation splitting_algebra ruler_theorem41 ruler_ratio_monotone \
         ruler_prop51 ruler_weighted_roundtrip square_root_exact_states; do
  echo "running lowest_note_$s"; "$PY" -I "$ROOT/scripts/lowest_note_$s.py" > "$OUT/lowest_note_$s.log"
done
echo "running lowest_note_square_root_fock_pt2"; : > "$OUT/lowest_note_square_root_fock_pt2.log"
for t in 1.5 3 4.5 7; do "$PY" -I "$ROOT/scripts/lowest_note_square_root_fock_pt2.py" "$t" >> "$OUT/lowest_note_square_root_fock_pt2.log"; done
