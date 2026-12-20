# Version 2 release build

The manuscript source is pinned to `77fff8c07da93ff14089935d2d1c3b58895a7052`.
Theorem 2.1 and its hypotheses are unchanged. The new argument in Section 3.1
shows the scales of both numerator terms, accounts separately for non-unit
barycentric sums, and retains the vanishing-defect condition. Section 8
distinguishes the certified truncation bound from the floating-point norm ratio.

The original W4 and Stage D records are unchanged. The Stage D log containing a
local home-directory path remains excluded, as recorded in `EXCLUDED.txt`.

## Portable W4 replay

The archive's W4 outward-rounding audit was originally run with Python 3.11.15,
NumPy 1.26.4 and python-flint 0.9.0. A Windows replay of that same program used
Python 3.12.10, NumPy 1.26.4, SciPy 1.15.3 and python-flint 0.9.0.
Its separate receipt is `W4-PACKAGE-REPLAY.json`.

| Quantity | Archived outward audit | Windows packaging replay |
| --- | --- | --- |
| Level-0 truncation lower | 4.479798084697171e-6 | 4.479798084104068e-6 |
| Level-0 truncation upper | 4.479798548694872e-6 | 4.4797985492879755e-6 |
| Level-1 maximum lower | 1.2801802120879952e-7 | 1.280180212087995e-7 |
| Level-1 maximum upper | 1.280180424402863e-7 | 1.2801804244028632e-7 |
| Binary64 departure upper | 9.842814910613686e-16 | 7.31777119683585e-16 |

The two triangulations and the sample indices match the original receipt;
the 100 sample comparisons, action check, all controls and P1--P3 pass.
The certified intervals overlap and lie within the paper's rounded bounds.
The final binary64 rule hashes differ:

- Original: `ea613c3131b6a01885043a59b7729ac9f4fc74b079aea5058b59ada79b45e1f1`.
- Windows: `1b94ae334f0a7215fb8aa7a93c3efdcea7f0e02e319db33c4e5d8067c687b432`.

The smaller local rounding bound is for the locally regenerated rule only.
It does not replace the original bound or certify the identical binary64
nodes and weights on this machine. The archived evidence for the original
rule retains its pinned blob and hash. The builder records the distinction in
the manifest, and does not change any of the registered gates. I separately
checked that the build gate rejects a changed mesh hash, a changed sample,
a failed prediction, and an enclosure outside the published bounds.

For portability, the builder reads canonical Git bytes, captures scorer
output in UTF-8 with LF, and hashes the V2w recipe files as canonical LF text.
On Windows it provides an import-only placeholder for the POSIX memory-logging
module, required by an imported geometry module but never called in these
replays. No memory measurements are fabricated and no original log is edited.

These are packaging replays, not new spectrum or research experiments.

## Final release checks

| Check | Result |
| --- | --- |
| Evidence index | All 377 pinned Git blobs verified before exclusion |
| Archive membership | 376 indexed evidence files, one omitted log, two dependency modules; both archives pass CRC and home-path checks |
| LaTeX from the archive | Two passes, 21 pages, no warnings |
| Three archived scorers | Byte-identical outputs |
| V2w seed certificate | Pass; both canonical text fingerprints reproduced |
| Quadrature prototype | 10/10 tests; all exact receipt fields reproduced |
| W4 outward audit | Published bounds, original meshes and sample, P1--P3 and controls pass |

The PDF and LaTeX archive matched the preceding build byte for byte.
An independent reserialization of the final code archive also matched it
byte for byte. The final package builder reported `built:`.

| Payload | SHA-256 |
| --- | --- |
| `when-lattice-earns-spectrum.pdf` | `f46d264ee3bd5170f32e6907daff09915a63b2f2a1023938025d9e8285cb1f19` |
| `when-lattice-earns-spectrum-latex.zip` | `3c75c941d45ea7af39b706475c01c2f3604c30a0271a58a39c7a1ab9356d9512` |
| `when-lattice-earns-spectrum-code-and-data.zip` | `94cdc37ddfd8a50e6a9d179ac85ba0348a4bda8db15894faa67f9eb941547935` |

The four upload files, including the generated manifest, are ready for
manuscript review before publication as a new version of the existing record.
