# Minimax constants for the spin memory and the first shear moment: receipts

[Registration](../../docs/research/celestial-minimax-registration-2026-12-28.md) |
[Results](../../docs/research/celestial-minimax-results-2026-12-28.md) |
[Sharpening note](../../docs/research/celestial-memory-sharpening-2026-12-28.md)

The registration was pushed at c2cba6b21b7a1502d46cee15a68f189cbc3ac560, before any solver code
existed.

- **gates.txt** holds the gate runs in order: the first stopped at G3 on an indexing error; the
  second recorded G3 failing as registered; the third added the edge-resolved G3.
- **solve.txt** holds all three executions, with the implementation faults and fixes recorded between
  them. Only the third execution is scored.
- **Bounds are numerical certificates in floating point.** The lower bound is an admissible packet:
  its norm comes from the exact quadratic form validated by G1, and its tails are checked on 50 points
  per cell. The upper bound is the exact E(W) of a piecewise-linear window: closed-form bias
  integration plus the same validated form.

## Files

| file | SHA-256 |
| --- | --- |
| [celestial_minimax.py](../../scripts/celestial_minimax.py) | `6806df72881a98aa0e13a7548dbea46702b0455794e83f4238afcd81b3011cd9` |
| [celestial_minimax_score.py](../../scripts/celestial_minimax_score.py) | `33c0b8d9a51677b627d69c48165a5d292add234a92098d637fc1099394d991ec` |
| [celestial_minimax_plot.py](../../scripts/celestial_minimax_plot.py) | `07f333d86fe4d239e5011040993bb246b21d94f88303c2c4ea4b205e924f09fb` |
| [gates.txt](gates.txt) | `af4d1d89edb3c67d10ca95f2f51d91a382bfb015465201831ed40695b835fb34` |
| [gates.json](gates.json) | `96e33b30e176d57eec29dc6707cf2e185d76cb7fd6f49d7adc8ee260c53bf2f3` |
| [solve.txt](solve.txt) | `39775c6dc5e0dd1050456dfa6e37e8e5f6a04bd8c7cd8952ac34ce35580cf2c0` |
| [constants.json](constants.json) | `9de8eb5dcf7eaade06c32ec7d0f2fcaa1dee8069903cb489c827df6fccb4e228` |
| [score.txt](score.txt) | `8a2e26a588d26af29c612fcb8049688d896a4cd3ce24c2cf1dda8732252defb2` |
| [score.json](score.json) | `a24a3dd60ed1977dfb4dc5c5bbd4dfbd3a596292ec14e0cf9e201040304d93d8` |
| [minimax.png](minimax.png) | `2aa4520538f508276dd1da71c772bdf07c0f46bd61f56189ece984c210049f91` |

The per-cell tables are named by target n, tail exponent p and mesh m (12 or 24 nodes per decade):
- **packet_*.csv** is the admissible worst-case packet (u, c), even for n = 0 and odd for n = 1.
- **window_*.csv** is the best window found (u, W).
- **tail_*.csv** is τ(U)·U^p at the nodes and quarter points; it equals 1 where the tail bound binds.

## Replay

From the repository root, with Python, NumPy and SciPy (Matplotlib for the figure):

```text
python -I -B scripts/celestial_minimax.py gates OUT
python -I -B scripts/celestial_minimax.py solve OUT
python -I -B scripts/celestial_minimax_score.py
python -I -B scripts/celestial_minimax_plot.py
```

The archived run used Python 3.11.15, NumPy 1.26.4 and SciPy 1.10.1 on macOS (x86_64), and took about
ten minutes in all. Compare against the stated tolerances, not byte identity: optimizer paths can
differ across library versions, and every bound is re-scored from its own packet or window. The
scorer and the plot read the archived files here.
