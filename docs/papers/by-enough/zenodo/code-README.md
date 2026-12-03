# By Enough, But Not Too Much: version 2 code and data

Start at the archive root. The historical version 1.1 scripts, registered
receipts and derivation guide are preserved. The version 2 additions are the
ladder figure builders and data, the projected positive-x bound checks, the
independent recomputation and the narrowly scoped revision audit.

    python -m pip install -r requirements.txt
    python docs/papers/by-enough/independent/audit_revision.py --repo . --out new-audit-revision.json

The audit does not write to the original inputs. See
docs/papers/by-enough/independent/README.md for the boundary between the
historical independent check and the new audit. For the original certified
domains and the registered computational protocols, use the derivation guide
and the claim ledger in the manuscript.

The standalone lean/ project archives the exact Edge.lean and Price.lean
files from commit b4933969de5b01e6f51ce65a289313a1f3fa2eb8. In that folder,
with Elan installed, use:

    lake exe cache get
    lake build

This builds only the two paper modules. Their scope is the algebraic
identities, not spectral comparisons or any certificate over a continuum.

The manuscript and figures are supplied separately in the LaTeX archive.
The version 1.1 README and requirements are preserved under archive-v1.1/.

On a slow Windows process launch, the historical
scripts/test_receipt_status.py fixture named fresh_pass can fail because
it creates the receipt before starting the child under test. On the
version 2 packaging machine the child began 1.21 seconds later, outside
the helper's one-second tolerance. A controlled check accepted a receipt
written after begin(), rejected the same receipt with a stale timestamp,
and the historical end-to-end proof run and flipped-flag control passed.
The prior scripts are left unchanged.
