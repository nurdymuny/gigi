# E2-i results: a third of unseen natural products are one or two biotransformations from a similar known molecule

Bee Rosa Davis · 10 December 2026 · Scored against [`REGISTRATION-LATTICE-E2i.md`](REGISTRATION-LATTICE-E2i.md)
(50f3d8fa), committed with its script before the run. Receipt:
[`lattice-e2i.json`](../../../research/geometric_ranker_20261208/lattice-e2i.json). Aggregates only; per-query
identities stay private.

**Reading, by the registered rule: worth building.**

**Follow-up boundary, 10 December:** this is oracle feasibility, using the known query's formula and fingerprint.
It does not demonstrate retrieval from a measured spectrum or successful product generation. Before building the
reaction generator, the next gate should retrieve relatives from measured mass and frozen-encoder predictions with
the answer fields withheld. See the [follow-up checks and draft protocol](FOLLOWUP-HYPOTHESIS-CHECKS.md#2-relatives-exist-retrieving-them-is-a-different-test).

## Inputs

- **Queries:** the 250 Enveda NP identities. 235 have formulas within C, H, N, O and S; the other 15 count as misses.
- **Library:** 248,439 training structures (19,577 distinct formulas), with the whole `np` fold excluded.

## Result

| | τ = 0.7 (primary) | τ = 0.5 |
| --- | ---: | ---: |
| (A) some similar known molecule, any formula | 109 (44%) | 207 (83%) |
| (B₁) similar **and** one step away | 51 (20%) | 104 (42%) |
| **(B₂) similar and at most two steps away** | **85 (34%)** | 161 (64%) |
| null B₂, 10 random transformation sets: mean (range) | 39.6 (13–57) | 90.4 (39–120) |

- **The primary result:** B₂ = 85 of 250 (34%), above the registered 25%, and above every one of the ten null sets
  (whose maximum is 57). **Worth building.**
- **Among queries with any similar known molecule at τ = 0.7,** 85 of 109 (78%) have one within two
  biotransformation steps on the formula lattice.

**The steps that connect them** (first connecting multiset per query, τ = 0.7):
- ±CH₂ (methylation) and ±O (hydroxylation) dominate, with 9, 8, 8 and 8 queries;
- then +H₂, the combination +H₂−O, double methylation, and sugar and acetyl losses.

This is the natural-product tailoring chemistry one expects.

## How I read it

- **Relatives are common, and not by chance.** The real transformations beat every random set of the same size and
  mass. The excess over the null mean (85 against 39.6) is the part attributable to chemistry rather than to formula
  coincidence.
- **The null is not small.** A random transformation set still finds up to 57. The lattice plus a similarity
  threshold makes many coincidental "relatives". Any analog channel must rank its products well (E2-ii), not merely
  generate them.
- **This is a necessary condition.** A similar molecule at the right formula distance does not prove the query *is*
  that molecule transformed.
- **These Enveda molecules are themselves in the catalog** (Tier 0). For them, analogs are not needed. The result is
  a proxy for the hidden test's novel natural products, which the leading public notebooks describe as reachable this
  way.

## What it means for the deadline

The analog channel is justified in principle. Building it means:
- reaction rules for the twelve steps, applied at every valid site of each relative;
- product featurisation (`chem` and `frag` reproduce the pool exactly, as Tier A's control C1 showed);
- insertion under a registered rule.

That is more than a day of careful work. It is a decision for after Tier A's A1 gate reads out, not before.
