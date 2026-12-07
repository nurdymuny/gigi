# Source record for What Voracity has to preserve

This directory accompanies Bee Rosa Davis's 7 December 2026 research reflection.
It records inspected local sources, not a new experiment or a source redistribution.

`sources.json` contains 38 reference IDs, absolute local paths, line numbers,
anchor text, file-byte hashes, repository revisions and working-file status.
Some biochar material is local work outside its main-branch commit. GIGI feature
implementations are in separate worktrees. The manifest distinguishes these
from the CASMI workbench's committed source at `61c4a8f`.

The note links to files on this machine using the editor's `path:line` convention.
These are local discovery links, not public URLs. A recipient needs the cited
checkouts or approved exports to follow them. A file hash identifies evidence
but does not make that evidence available. No competition arrays are copied here.

`build_sources.py` locates each declared anchor, verifies that it is unique,
checks that every note reference has a definition, regenerates the local links,
and writes the file hashes. Run from the GIGI checkout with Python 3.12:

```powershell
py -3.12 docs/research/evidence/voracity-reflection-20261207/build_sources.py
```

Rerunning updates the source record to the current local files. Preserve the
original manifest when reviewing later versions; do not use a refreshed hash
as evidence that an older file was unchanged. The script performs no numerical
training, encoder inference, evaluation, engine calls or holdout access.

The drafting check verified source links/anchors and compared the reported
benchmark quantities with their archived reports. Existing research notes were
read for structure and voice. No code or dataset was changed, and no scientific
experiment was rerun for this writing task.
