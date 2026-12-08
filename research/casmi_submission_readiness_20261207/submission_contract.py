"""Local draft: strict CASMI CSV packaging checks, not a ranking model.

The official metric permits some malformed coverage to score zero. This
preflight deliberately requires exact molecule coverage and valid, unique
canonical guesses so accidental missing rows or wasted ranks cannot ship.
No network, training-data, test-data or model access occurs on import.
"""
from __future__ import annotations

import csv
import os
import tempfile
from collections.abc import Callable, Iterable, Mapping
from pathlib import Path


class ContractError(ValueError):
    pass


def require_ready(config: Mapping) -> None:
    if config.get("ready") is not True:
        raise ContractError("INCOMPLETE: inference adapter, frozen model and offline validation are missing")
    if not config.get("adapter_module"):
        raise ContractError("inference adapter module is required")
    digest = config.get("model_manifest_sha256", "")
    if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
        raise ContractError("frozen model manifest SHA-256 is required")


def validate_rows(
    rows: Iterable[Mapping[str, str]],
    expected_ids: Iterable[str],
    canonical_identity: Callable[[str], str],
) -> list[dict[str, str]]:
    """Validate without reordering predictions or silently dropping guesses.

Pass the verified official RDKit 2026.03.3 tautomer-canonical IK14 function.
Tests use an explicit synthetic canonicalizer; they do not claim RDKit parity.
"""
    expected = list(expected_ids)
    if not expected or any(not isinstance(i, str) or not i for i in expected):
        raise ContractError("expected molecule IDs must be nonempty strings")
    if len(set(expected)) != len(expected):
        raise ContractError("expected molecule IDs must be unique")
    if not callable(canonical_identity):
        raise ContractError("official-compatible canonicalizer is required")
    checked = []
    seen = set()
    for row in rows:
        if set(row) != {"molecule_id", "smiles"}:
            raise ContractError("exact columns molecule_id,smiles are required")
        mid, raw = row["molecule_id"], row["smiles"]
        if not isinstance(mid, str) or not mid:
            raise ContractError("molecule_id must be a nonempty string")
        if mid in seen:
            raise ContractError("duplicate molecule_id")
        seen.add(mid)
        if not isinstance(raw, str) or not raw.strip():
            raise ContractError("each molecule needs at least one SMILES guess")
        guesses = raw.split(";")
        if not 1 <= len(guesses) <= 25:
            raise ContractError("one to 25 semicolon-separated guesses are required")
        identities = set()
        for guess in guesses:
            if not guess or guess != guess.strip():
                raise ContractError("empty or untrimmed SMILES guess")
            identity = canonical_identity(guess)
            if not isinstance(identity, str) or not identity:
                raise ContractError("unparseable SMILES guess")
            if identity in identities:
                raise ContractError("duplicate canonical guess wastes a rank")
            identities.add(identity)
        checked.append({"molecule_id": mid, "smiles": raw})
    if seen != set(expected):
        raise ContractError("prediction molecule IDs do not exactly cover the inference input")
    return checked


def write_submission(
    destination: str | Path,
    rows: Iterable[Mapping[str, str]],
    expected_ids: Iterable[str],
    canonical_identity: Callable[[str], str],
) -> None:
    """Validate first, then atomically replace only the requested CSV."""
    checked = validate_rows(rows, expected_ids, canonical_identity)
    destination = Path(destination)
    if destination.name != "submission.csv":
        raise ContractError("Kaggle output filename must be submission.csv")
    handle, temporary = tempfile.mkstemp(prefix=".submission-", suffix=".csv", dir=destination.parent)
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=["molecule_id", "smiles"], lineterminator="\n")
            writer.writeheader()
            writer.writerows(checked)
        os.replace(temporary, destination)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
