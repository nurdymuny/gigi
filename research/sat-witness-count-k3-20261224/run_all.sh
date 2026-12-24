#!/bin/sh
# Rebuilds every instance log of this folder (exploratory, unregistered; local CPU).
# Build: clang -O3 -march=native -o faces faces.c -lm
set -e
mkdir -p runs
for fam in random planted; do for n in 2000 4000; do for s in 1 2 3; do
  ./faces census $fam $n 4.2 $s 4e9 5 > runs/census_${fam}_${n}_$s.txt; done; done; done
for fam in random planted; do for n in 4000 8000; do for s in 1 2 3; do
  ./faces rotate $fam $n 4.2 $s 4e9 0.3 100 0 | grep -E "histogram|classes" | sed "s/^/$fam $n $s: /"; done; done; done > profiles.log
for n in 1000 2000 4000 8000; do for s in 1 2 3 4; do ./faces dclosure random $n 4.2 $s 4e9 400 > runs/dclosure_random_${n}_$s.txt; done; done
for n in 2000 4000; do for s in 1 2 3; do ./faces dclosure planted $n 4.2 $s 4e9 400 > runs/dclosure_planted_${n}_$s.txt; done; done
for n in 2000 4000 8000; do for s in 1 2 3; do
  GUIDED=1 ./faces rotate random $n 4.2 $s 4e9 0.4 $n 20000 > runs/rotate_random_${n}_$s.txt
  ./faces rotate random $n 4.2 $s 4e9 0.4 $n 20000 > runs/rotate_unguided_random_${n}_$s.txt; done; done
for n in 2000 4000; do for s in 1 2 3; do GUIDED=1 ./faces rotate planted $n 4.2 $s 4e9 0.4 $n 20000 > runs/rotate_planted_${n}_$s.txt; done; done
for n in 1000 2000 4000; do for s in 1 2 3; do ./faces rotwalk random $n 4.2 $s 4e9 16 > runs/rotwalk_random_${n}_$s.txt; done; done
DIAG=1 GUIDED=1 ./faces rotate random 2000 4.2 1 4e9 0.4 2000 300 > runs/rotate_diag_random_2000_1.txt
python3.11 -I witness_first_moment.py > witness_first_moment.log
python3.11 -I horn_structure.py > horn_structure.log
python3.11 -I summarize.py > instances_summary.log
