# R1: original-source oracle evaluator adapter

Bee Rosa Davis · 11 December 2026 · Recorded before scoring the frozen retrievals.

This adapter resumes the registered R1 evaluation using the original-SMILES oracle exported on the Mac. It does not repair or rerun retrieval, change relevance, or replace the failed catalog-reconstruction record. The original `run.py evaluate` remains unchanged and still refuses the 83-versus-85 reconstruction.

## Artifact and identity contract

- Private oracle SHA-256: `87fd19f4bcdb5fc3dd312b2637596d9b4fe83786141b75ce60785d66b378501c`.
- Original private freeze SHA-256: `b5547465a08b883a2c476018f022ba1af831dd83f0f313958488949ac8cc5176`.
- Exporter revision: `4d428ec9`. Verify the exporter and lattice against **exact Git blob bytes**, which match the Mac's LF source. Windows CRLF checkout hashes are a separate representation, not a reason to bypass verification.
- Require all five exporter input hashes to equal the locally verified pool, fingerprint, fingerprint-bit, chemistry and NP-split assets.
- Match the source-training SHA-256 to the existing 7 December download/checksum receipt, itself pinned at `5f6201bd618311da0cd50faa6169b84d71b08ba77a035e84ba2fd229493ffdaf`. Do not reopen the raw training table. This authenticates agreement with the archived checksum; it does not independently rerun the Mac exporter.
- Require the exact 250 opaque IDs, unique sorted source keys within the 265 excluded NP-fold identities, and all 250 official canonical identities to match the hash-pinned Tier 0 labels. Independently canonicalize each Tier 0 truth catalog structure. Source keys need not equal tautomer-canonical official keys.
- Require sorted, unique integer relevant PIDs within the allowed 248,439-row library; require the unchanged 235 usable / 85 feasible census, Tanimoto 0.7, and two transformation steps. The 235 count is authenticated exporter metadata; the 85 count is independently recounted from the supplied relevant sets.

## Scoring remains registered

`evaluate_mac_oracle.py` is a separate adapter importing the original interval and retrieval-validation primitives. Its scoring block preserves the original evaluator's six reported methods: predicted logits, soft Tanimoto, mass only, the mean of the 32 frozen random rankings, exact random hit probability, and mismatched predictions. No rankings are generated here.

K remains 1, 5, 25 and 100; 25 is primary. Empty pools remain misses among all 250. Feasible-query rates and mean relevant-parent recall use all 85 feasible queries, including measured-pool misses. Bootstrap resampling remains 10,000 paired query resamples with seed 20261210; the two primary contrasts retain two-sided 97.5% percentile intervals, and individual rates and descriptive contrasts retain 95% intervals. Both primary lower bounds must exceed zero. A failure remains “not established.” No post-result method switching is permitted.

The output directory must be separate from the frozen directory. All frozen file hashes, frozen implementation hashes and the original registration hash are checked before scoring. A complete before/after file-hash inventory protects the frozen directory, including the old failure receipt. Scoring refuses an uncommitted adapter, tests, control runner or this note. Only the adapter and aggregate receipts belong in git; query identities, parent sets, logits and rankings remain private.

## Commands

From the repository root, with the same private `config.json` as the frozen run:

```powershell
python research/relative_retrieval_20261210/check_oracle_adapter.py
python research/relative_retrieval_20261210/evaluate_mac_oracle.py verify --config C:/private/config.json --frozen C:/private/run-v1 --oracle C:/private/np-relative-oracle.json --source-manifest C:/private/source-manifest.json --out C:/private/oracle-verification
# Commit this adapter, its tests, controls and this note before the next command.
python research/relative_retrieval_20261210/evaluate_mac_oracle.py score --config C:/private/config.json --frozen C:/private/run-v1 --oracle C:/private/np-relative-oracle.json --source-manifest C:/private/source-manifest.json --out C:/private/oracle-evaluation
```

The verification stage reports identity/provenance checks only, with no retrieval performance. Synthetic controls must go red when identity binding, parent exclusion, hashes, census, output isolation, frozen-file protection, random averaging or interval adjustment is removed. The fresh holdout stays sealed. No fitting, encoder inference, GIGI server call or Kaggle action is part of this evaluation.

Windows reproduction note: the first verification attempt stopped before reading labels because Git's checkout converted the original `core.py`, `run.py` and registration to CRLF. Restoring their exact `913c1ac5` Git blob bytes reproduced all three frozen hashes, with no Git content diff. This was an isolated source-checkout correction; no byte in the frozen run was changed, and no hash check was relaxed. Preserve LF bytes when checking out these pinned source files for reproduction.
