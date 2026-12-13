# A companion page for *When the Symmetry Yields*

Bee Rosa Davis · 13 December 2026 · research note (a proposal, not a result)

The paper is careful and dense. Every number in it is certified, every certificate has a receipt, and two runs
that failed are part of the record. A reader who opens the PDF sees all of that as text. A companion page could let
the same reader **see the crossing yield**, and **check any number in two clicks**. This note sets out what I think
that page should be, and the rules it must keep so that it never says more than the paper does.

## What the page is for

1. **Intuition.** Make the avoided crossing something you can move, not just a formula.
2. **Verification.** Put every number next to its grade, its receipt, its commit and its replay command.
3. **Honesty about coverage.** Show plainly where the certificates reach and where they don't.

## Four sections

### 1. The crossing, live

A plot of the three tied levels against the detuning x, with a slider for the split e.
- **The model layer:** curves from the leading-order model, the twist pair, the rival and, for e ≠ 0, the avoided
  pair with the odd level between them, in the same colours as the paper's schematic. At e = 0 they cross; as e
  grows the gap opens like 2|κ|e².
- **The certified layer:** drawn as boxes, never as curves, and only where a certificate exists. These are the three
  level enclosures and both gaps at e = 0.005 on the recentered slab; the gap bands across the wider slab; the
  even-pair minimum bracket and the location bracket of its minimizers; and, for small e, the band
  (0.334476365696 ± 24627.3 e²) e² from Proposition 3.
- **The rule:** the two layers have separate toggles and separate legends, and they never blend. Between certified
  points the page shows the plain words *not certified here*. The slider runs past e = 0.005 only with the model
  layer, which is labelled *leading-order model, not a bound*.

### 2. Who can talk to whom

An interactive version of the selection rules.
- **Nodes:** the three tied modes, at charges −4, 0 and +4, and the intermediate channels at ±2.
- **Edges:** the split, which moves charge by ±2.
- **What a click shows:**
  - why one insertion of the split cannot connect the cluster, so nothing happens at first order;
  - which two-step paths exist at second order;
  - why the −4 and +4 lines cannot couple to each other (that would take a change of 8);
  - how the half-turn sorts the twist pair into t₊ and t₋, and why only t₊ reaches the rival.
- **The quarter-turn:** a toggle colours each channel by its phase i^q, which shows directly why the odd powers of e
  vanish.

### 3. Every number has a receipt

A table with one row per number in the paper.

| Number | Grade | Statement | Receipt file | SHA-256 (prefix) | Commit | Replay |
| --- | --- | --- | --- | --- | --- | --- |
| … | exact / certified / computed | Proposition n | `research/.../receipt.json` | `…` | `…` | command |

- **The refusals have their own rows,** the implementation refusal and the first wider-slab run, marked *refused, kept*,
  with one line each on why. They are part of how the result was earned.
- **Filters:** a filter by grade lets a skeptical reader see only the certified rows, or only the computed checks.

### 4. Replay it yourself

The commands from each directory's `RESULTS.md`, copyable. Beside them: the expected verdict, a rough time, and
the one external input some replays need, the *By Enough* v2 code-and-data archive, with its DOI and SHA-256.

A short **"In plain words"** box sits at the top of the page, for readers new to the programme:
- rooms (sectors), the twist, the rival and the handoff;
- what breaking the symmetry means;
- why "the symmetry yields, but only partly" is the result.

## Rules the page must keep

1. **No retyped numbers.** A build script reads the committed receipts and writes the page's data file. A check fails
   the build if any number on the page differs from its receipt field. That is the same discipline as the Zenodo
   builder.
2. **Schematic is labelled schematic.** The model curves are always captioned as leading-order. Certified data is
   only ever drawn as an enclosure.
3. **Coverage is visible.** Regions without a certificate are marked, not left to look continuous.
4. **Static and self-contained.** No server is needed. It works from the published files, renders on a phone, and
   has a text-only view for screen readers.
5. **Pinned.** The page states the release tag it reads (`symmetry-yields-v1`) and, once minted, the Zenodo DOI.

## Where it lives

My site's research notebook, next to *Reading the Curve: Notes on a Method*, linked from the Zenodo record's
description (as a related identifier, relation "isDocumentedBy"), and back again.

## Build plan

| Step | What | Size |
| --- | --- | --- |
| 1 | Receipt-to-data script and its check (the page's source of truth) | small |
| 2 | Section 3, the claims table, and Section 4, replay. The static parts, most useful first | small |
| 3 | Section 1, the crossing plot, model and certified layers with separate toggles | medium |
| 4 | Section 2, the selection-rule diagram | medium |
| 5 | "In plain words" box; accessibility and mobile pass | small |

Steps 1 and 2 alone already make the paper easier to trust. Steps 3 and 4 make it easier to understand.

## What it does not do

It adds no claim beyond the paper. It does not interpolate certificates. It does not certify anything itself, and it
says so.
