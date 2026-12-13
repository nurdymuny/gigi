# Draft: both adjacent gaps on the wider detuning slab

**Certified** at $e=0.005$, $t=3$, $y=3/2$, $j=4$. On the exact
rational slab of width $2\,10^{-6}$ in [SPEC.md](SPEC.md), all three
lowest physical levels are separated, with half-turn parities $(+,-,+)$.
The outward decimal endpoints of the x slab are
-0.351577988506366029 and -0.351575988506366028. The exact endpoints
and outward enclosures below are in [receipt.json](receipt.json).

| Same-x physical gap | Uniform lower bound | Uniform upper bound |
| --- | ---: | ---: |
| Second level minus first | 0.000001363804265620 | 0.000012770390898987 |
| Third level minus second | 0.000001363834806131 | 0.000012770675889164 |

These are enclosures over the slab, not the locations or values of the
minimum gaps. They do not assert anything outside this slab or at other
amplitudes.

## Why the offset is zero in the model

Let $T$ be the two normalized charge -4 and +4 twist lines, and $J$ the
direct sum of the signed charge -2 and +2 complementary channels. With
$A=J^*B_0J$, $W=J^*B_1T$, and $C=T^*B_2T$, the twist restriction of the
model is $e^2(C-W^*A^{-1}W)$. The unsplit term vanishes on $T$.

The charge rules send each twist only to its own signed channel in $J$,
and $A$ does not mix the channels. Hence $W^*A^{-1}W$ is diagonal in the
signed twist basis. The half-turn swaps the two twist lines, possibly
with a phase. Since $A$ commutes with the half-turn on $J$ and $W$
intertwines the two actions, the diagonal virtual response commutes with
that swap. Its two entries are therefore equal. The direct matrix $C$ is
also scalar. This proves equality of the two twist diagonals in the
half-turn basis, conditional on invertibility of $A$.

The verifier checked these identities in exact polynomial arithmetic.
Each signed channel and each half-turn complement has dimension eight.
Both half-turn complement inverses passed on the whole x interval, and
the folded bases were checked against the signed channels. The offset is
therefore exactly zero throughout the slab **in the reduced model**.
Independent subtraction of the twist-level hulls still gives
$\pm1.2554260104\,10^{-8}$ as before; it is not the same-x difference.

This does not cancel the full finite Schur remainder. The even and odd
norm bounds, respectively 3.244081442e-9 and 3.01770577e-10, both enter
the certified gaps. The four complement negative counts (4, 3, 4, 4)
sum to 15, the verified gauge rank. The three ordered local Weyl windows
stay inside the relative spectral box; their physical negative counts at
the endpoints are 0/1, 1/2, and 2/3.

## Replay

The original [refusal](../by-enough-detuning-slab-20261213/receipt.json)
is unchanged. The new tests were red on the missing module, then five
new and six inherited controls passed. Two new and two inherited
mechanism removals failed their designated tests; both suites passed
again after restoration. The new receipt came from a single slab, not a
sweep, with no tuning of the gates.

Use Python 3.12, python-flint 0.9.0, NumPy 2.4.0, and SymPy 1.14.0.
Run from this directory with existing output filenames left untouched:

```text
python -B verify_symmetry_controls.py --output replay-controls.json
python -B run_symmetry_slab.py --controls replay-controls.json --output replay-receipt.json
```

[Control receipt](controls.json). No manuscript, engine, branch tip, or
public deposit was changed.
