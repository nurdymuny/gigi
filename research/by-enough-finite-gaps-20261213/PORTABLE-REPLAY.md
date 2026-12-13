# Portable replay of the two sector-4 gaps

This guide is for the fixed split $e=1/200$ on the single recentered
slab. Start with [the result](RESULTS.md), [the frozen specification](SPEC.md)
and [the archived receipt](receipt.json). The verifier uses the neighboring
[transverse certificate directory](../by-enough-transverse-certificate-20261212/);
keep the original directory layout. This replay does not require Git or
network access once the files and dependencies are present.

## Replay

From this directory, with Python, python-flint, NumPy, SciPy, and SymPy
installed:

    python -B -m unittest -v
    python -B verify_controls.py --output replay-controls.json
    python -B run_finite_gaps.py --controls replay-controls.json --output replay-receipt.json
    python -B fingerprint_certified.py receipt.json replay-receipt.json

Use fresh output filenames. The original environment used python-flint 0.9.0,
NumPy 2.4.0, SciPy 1.16.3, and SymPy 1.14.0. If Python's safe-path setting
prevents importing the local verifier modules, add the current directory
to PYTHONPATH for the replay shell (use the command for your shell):

    $env:PYTHONPATH = (Get-Location).Path

    export PYTHONPATH="$PWD"

The portable replay is for this fixed-split certificate only. The older
root and quadratic-coupling drivers may still expect pinned Git objects or
the published Code/Data archive. Their saved receipts can be read without
running them; some older drivers write receipts in place.

## What the fingerprint compares

The full receipt SHA-256 identifies the original archived artifact. It is
not a cross-build reproduction requirement: a different NumPy build can
propose a different candidate basis and change the verified proof margins
without changing the certified outputs.

[fingerprint_certified.py](fingerprint_certified.py) hashes a canonical JSON
projection of the fixed problem, exact domain and spectral endpoints,
detuning and remainder bounds, parity, and inertia counts. It excludes
software versions and basis-dependent proof margins. The reference is
[certified-output.json](certified-output.json), with SHA-256:

    89aae841c517939842074f4e8c7bbf7ea3a7ed627a2665eb00f1647d0756640c

A match means exact agreement of these outputs, not an audit of the
omitted evidence. A different interval arithmetic build or precision
could also change valid outward bounds. In that case inspect the
enclosures and verifier status rather than treating the hash as a
validity test. No original receipt or proof specification is replaced.
