"""Pin local evidence bytes without rerunning a scientific computation."""
import hashlib
from common import HERE,sha

names=["REGISTRATION.md","RESULTS.md","README.md","common.py","baselines.py","helike_replay.py",
       "freeze.py","screens.py","study.py","audit.py","manifest.py","baseline-receipt.json",
       "helike-replay.json","panel.json","controls.json","results.json","statevectors-trotter.npz",
       "statevectors-exact.npz","independent-audit.json","first-run.log","audit.log",
       "engine/Cargo.toml","engine/Cargo.lock","engine/src/main.rs","engine/src/walks_original.rs"]
manifest=HERE/"SHA256SUMS"
expected="".join(f"{sha(HERE/name)}  {name}\n" for name in sorted(names))
if manifest.exists():
    assert manifest.read_text(encoding="utf-8")==expected
    print(f"PASS {len(names)} files")
else:
    manifest.write_text(expected,encoding="utf-8",newline="\n")
    print(f"PINNED {len(names)} files")
