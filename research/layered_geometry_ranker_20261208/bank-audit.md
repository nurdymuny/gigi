# Independent label-blind tensor bank audit

The final bank contains 165,444 candidate graphs across 1,280 opened development queries.
No labels were read and no neural model or molecular ranking was fitted by this audit.

| Tensor item | Count |
| --- | ---: |
| Explanation nodes | 41,612,554 |
| Peaks, including unmatched peaks | 28,400,899 |
| Spectrum layers | 451,872 |
| Relation factors | 34,465,148 |
| Factor incidences | 82,947,094 |
| Recorded energy values | 669,904 |

Graphs are available for 940 queries / 112,934 candidates.
Assignment evidence is available for 862 queries / 98,358 candidates.
Unknown assignments remain explicitly unknown, with the same mask for all methods.

Every query receipt equals its frozen census entry, every tensor SHA matches the census,
all packed axes and cross-candidate boundaries are checked, and every selected assignment
obeys peak exclusivity. Final G/V/M and Voracity seed scores are independently reconstructed
from node weights, mismatch penalties, layer normalization and sparse min-factor relations.
The largest score replay discrepancy is 1.11e-15.

## Search movement under equal total proposal caps

Both methods use a 100,000 objective-proposal cap. All observed calls are charged, including
the initial empty assignment. Voracity's singleton and pair reserves are checked per candidate.
V improves its own budgeted seed on 24,929 candidates.

Compared with separate full-budget G, V improves the objective on **21,689** candidates,
worsens it on **3,044**, and ties on **73,625** at tolerance 1e-9.
The mean V-minus-G objective difference is 0.000416470012.
Selected assignments differ on 24,781 candidates; objective scores
change in 754 queries. This establishes search movement, not ranking superiority.

G uses 1,023,808,247 proposals total. V uses 1,206,264,661, including 147,809,230
singleton and 140,550,683 pair proposals, accepting 113,802 singleton
and 92,452 pair moves. V reaches a singleton quota on 3,719
candidates and a pair quota on 3,544; its seed hits its cap on 4,377.
The stored MILP comparator is matched to 1e-9 by G on 70,378
candidates and V on 86,159.

## Evidence limits

The producer census did not contain hashes for `.search.json.gz` receipts. This audit
binds their observed bytes in `bank-audit.json`, verifies their objective values independently,
and reconciles aggregate work/exhaustion with the already bound census. It does not claim
the detailed historical counters were originally prebound. MILP assignments are replayed;
no new optimization certificate is created here. Stronger assignment scores can still fail
to improve molecule identification, which the separate ranking experiment must measure.

Run `python -B bank_audit.py` from this directory after the complete census exists.
Use `--wait` to wait for census completion. Existing producer files are never modified.
