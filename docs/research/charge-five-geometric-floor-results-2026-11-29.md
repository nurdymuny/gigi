# Step 4: the same geometric floor clears charge five

I kept the Hamiltonian, the five couplings and the neutral ceilings fixed.
The [charge-six proof](charge-six-geometric-floor-proof-2026-11-29.md)
counts the kinetic cost across a superpotential level set and the cost
of turning along it. Both directions still enter the same form estimate
at charge five. In the reduced colour-singlet SU(2) model at t = 3, s = 1,
the exact lower bound on both charge-five sectors is

\[
 E_{0,\pm5}\ \ge\ \sqrt{\sigma^2+25/3}=\sqrt{325/12}.
\]

The same integer-square-root checker encloses this bound in
`[5.2041649986, 5.2041649987]`. These are bounds on the radical, not an
enclosure of the eigenvalue. The lower endpoint clears every unchanged
neutral ceiling:

| g^2 | Neutral ceiling | Charge-five lower margin | Charge-six lower margin |
| ---: | ---: | ---: | ---: |
| 0.002 | 5.12221 | 0.0819549986 | 0.4230582532 |
| 0.004 | 5.12196 | 0.0822049986 | 0.4233082532 |
| 0.03 | 5.11796 | 0.0862049986 | 0.4273082532 |
| 0.05 | 5.11395 | 0.0902149986 | 0.4313182532 |
| 0.07 | 5.11399 | 0.0901749986 | 0.4312782532 |

This excludes both signs of charges five and six from carrying the
lowest excitation at the five controls. With the original barrier for
higher charges, only magnitudes one through four still need floors.
This does not close H8.

## Gate evidence

- The [charge-five spec](charge-five-geometric-floor-spec-2026-11-29.md)
  preceded the implementation. The CLI test went red even when the new
  option parsed: the old path called the bound with -6 and +6, not -5 and
  +5. The final contract also rejects a relabelled charge-six radicand.
- Exact oscillator tests verify the singlet, the charge of the two
  polynomial conjugates, the excitation, and both derivative pairings.
  Removing either projection, using T7 alone, tying a ceiling, or
  making the sign bounds disagree does not pass.
- All 17 focused tests and the two existing origin-splitting checks
  passed. The [charge-six receipt](../../research/h8-charge-six-geometric-20261129/receipt.json)
  replayed byte-for-byte. The [charge-five receipt](../../research/h8-charge-five-geometric-20261129/receipt.json)
  is separate; both reference the same pinned T8 source. No eigensolve or
  grid was run.

```powershell
python -B -m unittest discover -s scripts -p 'test_h8_geometric_charge_floor.py' -v
python -B scripts/check_h8_geometric_charge_floor.py --charge 5
python -B scripts/check_h8_geometric_charge_floor.py --charge 6
```
