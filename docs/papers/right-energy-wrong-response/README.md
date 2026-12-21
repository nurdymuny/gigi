# The Right Energy, the Wrong Response

**Version 1 manuscript and evidence.** This branch archives the manuscript,
its proof and source, original research receipts, and independent validation.
The registration was frozen locally before the first run; this GitHub commit
archives it afterward, not as an independent pre-run timestamp.

- [Read the approved version 1 manuscript](paper.pdf).
- [LaTeX source](paper.tex) and [figure](floor-response.pdf).
- [Original registration](REGISTRATION.md) and [first-run results](summary.json).
- [Mathematical audit, comparison with prior literature, and reproduction instructions](REVIEW.md).
- [Independent reconstructed panel and exact adjoint certificate](independent-audit.json),
  [exact load replay](load-replay.json), and [tail checks](tail-audit.json).

The unit penalty retrieves the exact sector floor in the 90 registered cases,
but only 4 meet the 1% worst-horizontal-work tolerance. The largest observed
case is independently enclosed by rational arithmetic. It is not a claimed
global maximum on the parameter box. The draft also proves a uniform tail
bound, conditional on the existing box floor and a fixed positive shift gap.

The original registration, logs and receipts are immutable evidence; do not rerun the
first-run script on this directory. Use a scratch copy for verification.
See [SHA256SUMS](SHA256SUMS) for the archived bytes.

The revision following independent review adds numerical scale to the
all-sector estimate, clarifies registration provenance and notation, and
expands the references. See REVIEW.md for the response. The author
confirmed no funding and no competing interests before deposit.
