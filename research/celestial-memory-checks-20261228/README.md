# Spin-memory note: independent checks and new constants

Receipt for [What the spin-memory note implies, and what the first study tested](../../docs/research/celestial-memory-sharpening-2026-12-28.md).
Exploratory and unregistered: no study endpoints are scored here.

| file | SHA-256 |
| --- | --- |
| [scripts/celestial_memory_checks.py](../../scripts/celestial_memory_checks.py) | `3d2bfb83c6b66f04a319d22f82e747281c145aaf0d3ca604237e90c850962ff6` |
| [checks.txt](checks.txt) | `ae8fff5894bc10838722c098b290d6438fdb5cfa9945ac0bad658fb06a28e4d7` |

Run `python -I -B scripts/celestial_memory_checks.py` from the repository root. It prints the receipt
to standard output in about three minutes. The run used Python 3.11.15 and mpmath 1.3.0 at 30
significant digits, on macOS.
- Sections 1–6 re-derive numbers stated in the note.
- Sections 7–12 compute the new window constants, the two-point profiles, the joint kernel of
  ratios 2 and 3, the first-moment noise constant, and the known controls of the
  [minimax registration](../../docs/research/celestial-minimax-registration-2026-12-28.md).

Agreement is to the quadrature precision shown, not a certified bound. Two printed values are limited
by quadrature, not by the formulas:
- the r = 1.5 noise constant agrees to 6e-7;
- the semicircle's 4∫J₁²/ω gives 1.99995, against the exact 2.
