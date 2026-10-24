"""Materialize proposed git-add contents without changing the index or following aliases.

This is a source/review snapshot, not an actual commit. Ignored local artifacts remain
excluded. Output must not exist; no Git metadata or external data are copied.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def proposed_paths(root=ROOT):
    raw = subprocess.check_output(['git', 'ls-files', '--cached', '--others', '--exclude-standard', '-z'], cwd=root)
    paths = []
    for rel in sorted(set(raw.decode().split('\0')) - {''}):
        p = root / rel
        if not p.exists() and not p.is_symlink():
            continue
        # git-add replaces tracked children of a relocated directory with its alias.
        if any(parent.is_symlink() for parent in p.parents if parent != root and root in parent.parents):
            continue
        paths.append(rel)
    return paths


def materialize(destination, root=ROOT):
    if destination.exists():
        raise FileExistsError(destination)
    paths = proposed_paths(root)
    destination.mkdir(parents=True)
    symlinks = []
    for rel in paths:
        src, dst = root / rel, destination / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.is_symlink():
            dst.symlink_to(os.readlink(src))
            symlinks.append(rel)
        else:
            shutil.copy2(src, dst)
    broken = [p for p in symlinks if not (destination / p).exists()]
    return {'files': len(paths), 'bytes_regular': sum((root/p).stat().st_size for p in paths if not (root/p).is_symlink()),
            'paths': paths, 'symlinks': symlinks, 'broken_symlinks': broken, 'destination': str(destination)}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--destination', type=Path, required=True)
    ap.add_argument('--report', type=Path, required=True)
    args = ap.parse_args()
    result = materialize(args.destination.resolve())
    args.report.write_text(json.dumps(result, indent=2)+'\n')
    print(f"Proposed contents: {result['files']} paths, {result['bytes_regular']} bytes, {len(result['broken_symlinks'])} dangling aliases")
