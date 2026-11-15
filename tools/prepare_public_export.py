"""Create a font-filtered review tree without copying Git history or changing the index."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
FONT_SUFFIXES = {".ttf", ".otf", ".woff", ".woff2"}
FONT_SIGNATURES = {b"\x00\x01\x00\x00", b"OTTO", b"ttcf", b"wOFF", b"wOF2"}


def font_program(path):
    if path.suffix.lower() in FONT_SUFFIXES:
        return True
    if path.is_file():
        with path.open("rb") as handle:
            return handle.read(4) in FONT_SIGNATURES
    return False


def prepare(destination, policy_path, root=ROOT):
    root = root.resolve()
    destination = destination.resolve()
    if destination.exists() or destination.is_relative_to(root):
        raise ValueError("Destination must be new and outside the retained worktree")
    policy = json.loads(policy_path.read_text())
    tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=root).decode().split("\0")
    names = sorted((set(tracked) | set(policy["include_new"])) - {""})
    excluded_paths = set(policy["exclude_paths"])
    records, omitted = [], []
    destination.mkdir(parents=True)
    for name in names:
        relative = Path(name)
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError(f"Unsafe source path: {name}")
        if any(part in {".git", ".aws", ".codex", ".agents", ".venv", "__pycache__"} for part in relative.parts):
            raise ValueError(f"Protected/local path in source selection: {name}")
        if name.startswith(("logs/", "docs/release_preparation_20261114/local/")):
            raise ValueError(f"Private evidence in source selection: {name}")
        src, dst = root / name, destination / name
        if name in excluded_paths or font_program(src):
            omitted.append({"path": name, "reason": "font program or explicit artwork review hold"})
            continue
        if not src.exists() and not src.is_symlink():
            raise FileNotFoundError(src)
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.is_symlink():
            if not src.resolve().is_relative_to(root):
                raise ValueError(f"External source symlink: {name}")
            dst.symlink_to(src.readlink())
            records.append({"path": name, "symlink": str(src.readlink())})
        else:
            shutil.copy2(src, dst)
            digest = hashlib.sha256(src.read_bytes()).hexdigest()
            if hashlib.sha256(dst.read_bytes()).hexdigest() != digest:
                raise ValueError(f"Copy identity mismatch: {name}")
            records.append({"path": name, "sha256": digest, "bytes": src.stat().st_size})
    for row in records:
        target = destination / row["path"]
        if target.is_symlink() and (not target.exists() or not target.resolve().is_relative_to(destination)):
            raise ValueError(f"Unresolved export symlink: {row['path']}")
        if font_program(target):
            raise ValueError(f"Font program survived export: {row['path']}")
    report = {"status": "REVIEW_ONLY_NOT_APPROVED_FOR_PUBLICATION", "files": records,
              "omitted": omitted, "source_commit": subprocess.check_output(
                  ["git", "rev-parse", "HEAD"], cwd=root, text=True).strip(),
              "source_state": "Current tracked bytes plus explicit engineering additions; uncommitted author work still needs review",
              "history_copied": False, "index_changed": False,
              "privacy": "Historical audit/source content is retained for review; no blanket privacy/license clearance"}
    (destination / "PUBLIC_EXPORT_REVIEW.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination", type=Path, required=True)
    parser.add_argument("--policy", type=Path, default=ROOT / "reproducibility/manifests/public_export.json")
    args = parser.parse_args()
    result = prepare(args.destination, args.policy)
    print(f"Review export: {len(result['files'])} paths; {len(result['omitted'])} exclusions; no Git history/index change")
