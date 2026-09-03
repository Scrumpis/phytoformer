#!/usr/bin/env python3
"""Fail closed unless the frozen Nature Plants Figure 2 matches its contract."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path


REPO = Path(__file__).resolve().parents[2]
CONTRACT = Path(__file__).with_name("CANONICAL_NATURE_PLANTS_FIG2.json")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(8 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    contract = json.loads(CONTRACT.read_text())
    if not (contract.get("canonical") is True and contract.get("frozen") is True and
            contract.get("dataset_id") == "dataset_403c3e65774b1253"):
        raise ValueError("canonical Figure 2 identity failed")
    root = Path(contract["canonical_output_root"])
    for relative, expected in contract["canonical_artifacts"].items():
        path = root / relative
        if not path.is_file() or sha256(path) != expected:
            raise ValueError(f"canonical artifact mismatch: {path}")
    for relative, expected in contract["generation_code"].items():
        if "/" not in relative:
            continue
        path = REPO / relative
        if not path.is_file() or sha256(path) != expected:
            raise ValueError(f"canonical generation-code mismatch: {path}")
    audit_root = Path(__file__).with_name("results_numbers_audit_20260831")
    for name, expected in contract["results_audit_sources"].items():
        path = audit_root / name
        if not path.is_file() or sha256(path) != expected:
            raise ValueError(f"canonical Results-audit source mismatch: {path}")
    print(json.dumps({
        "status": "PASS",
        "canonical_output_root": str(root),
        "artifacts_verified": len(contract["canonical_artifacts"]),
        "dataset_id": contract["dataset_id"],
    }, indent=2))


if __name__ == "__main__":
    main()
