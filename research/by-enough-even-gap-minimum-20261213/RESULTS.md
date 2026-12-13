# Draft: where the even-pair gap is smallest

**Certified** for the same wider detuning slab of width $2\,10^{-6}$,
at $e=1/200$, $t=3$, $y=3/2$, $j=4$. The target was the gap
$g=\lambda_3-\lambda_1$ between the two half-turn-even levels, not
either adjacent gap. The existing certificate supplies their ordering.

Every global minimizer on the slab satisfies
$|x-x_c|<5\,10^{-8}$. This bracket is twenty times narrower than the
input slab. Its outward decimal endpoints are
[-0.35157703850636602803, -0.35157693850636602802].
The exact rational center and endpoints are in [receipt.json](receipt.json).
The minimum itself obeys

    0.00000835541005498685 <= min_X g <= 0.00000836210000000000.

These are bounds for the global minimum. They do not resolve a unique
minimizer, its precise shift from the center, or the minimum outside
the frozen slab.

## The comparison

| Quantity | Certified enclosure or bound |
| --- | --- |
| Even gap at the sole x witness, the exact center | [8.362020, 8.362100] e-6 |
| Model detuning derivative throughout the wider slab | [-11.3877522429051726, -11.3877504937710781] |
| Model coupling derivative magnitude throughout the slab | at most 3.02749234891431e-6 |
| Magnitude of model detuning on either exterior tail, including the fence endpoints | at least 5.6922950779783e-7 |
| True even gap on either exterior tail | at least 8.36789516386811e-6 |
| Exterior lower bound minus center upper bound | at least 5.79516386811e-9 |

I took the exact x derivative of the even Schur model with the
same two field-normalized chart columns fixed at the center. The
derivative includes the change of the verified complement inverse.
The negative slope makes the two exterior tails detune away from
zero. Combining this with the global lower bound on the coupling
gives a lower bound on the model's even-pair gap there. The earlier
same-slab Weyl bound allows for a finite even-gap error of at most
6.48816488276e-9, including padding. I use the even remainder twice
because both levels in this gap are even.

The center comparison is on the **full finite bordered block**:
at four fixed spectral endpoints its negative counts are 3, 4, 4,
5, with zero nullity. Removing the three gauge directions gives
0, 1, 1, 2 and verifies the two level brackets. The gap is continuous
by the previously verified rank and eigenvalue separation. The
uniform exterior lower bound beats this center upper bound, so any
global minimizer must be strictly inside the stated bracket.
Inside that bracket the derivative bound controls how much coupling
can be lost from the center; this gives the lower bound on the global
minimum after subtracting the same finite Weyl error.

## Registration and replay

The preceding symmetry retry was registered **after** its refusal,
with the same slab and threshold; that
[refusal](../by-enough-detuning-slab-20261213/receipt.json) and
[certificate](../by-enough-detuning-symmetry-20261213/receipt.json)
are unchanged. For this new square, [SPEC.md](SPEC.md) was committed
separately with only its folder attributes, at local commit
`dec836fadc23eb4376310e0e7cf225a3486ce283`, before the test or proof
code. Six planted controls passed; both designated removals (inverse
derivative and center offset) failed by assertion and the restored
suite passed again. See [controls.json](controls.json).

Run from this directory in a Git checkout containing the specification
commit, using Python 3.12, python-flint 0.9.0, NumPy 2.4.0 and SymPy 1.14.0:

```text
python -B verify_minimum_controls.py --output replay-controls.json
python -B run_minimum.py --controls replay-controls.json --output replay-receipt.json
```

One slab and one x witness, no sweep or minimizer search. The certificate
run itself did not edit the manuscript or publish anything.
