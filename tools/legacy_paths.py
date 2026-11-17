"""Resolve recorded legacy paths; optionally restore aliases in a reproduction copy.

Default operation is read-only. The registry is a location crosswalk, not a new
scientific authority; frozen manifests and executable sources remain unchanged.
"""

import argparse
import json
import os
from pathlib import Path, PurePosixPath
import subprocess

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = Path('docs/reorganization/retired_root_aliases.json')


def load_aliases(root):
    root = Path(root).resolve()
    path = root / REGISTRY
    if not path.exists():
        return {}
    doc = json.loads(path.read_text())
    if doc.get('schema_version') != 1:
        raise ValueError('Unsupported legacy-path registry schema')
    aliases = {}
    for row in doc['aliases']:
        name, target = row['name'], row['target']
        old, new = PurePosixPath(name), PurePosixPath(target)
        if (len(old.parts) != 1 or old.is_absolute() or old.parts[0] in {'.', '..'}
                or new.is_absolute() or not new.parts or '..' in new.parts
                or new.parts[0] == name or name in aliases
                or any(p in {'.git', '.aws', '.agents', '.codex'} for p in new.parts)):
            raise ValueError(f'Unsafe or duplicate legacy path: {name}')
        if not (root / target).resolve().is_relative_to(root):
            raise ValueError(f'Legacy target escapes the checkout: {name}')
        aliases[name] = target
    return aliases


def canonical_path(root, relative, *, aliases=None):
    root = Path(root).resolve()
    path = PurePosixPath(relative)
    if path.is_absolute() or '..' in path.parts or not path.parts:
        raise ValueError('Expected a nonempty repository-relative path')
    aliases = load_aliases(root) if aliases is None else aliases
    target = PurePosixPath(aliases.get(path.parts[0], path.parts[0]))
    result = root.joinpath(target, *path.parts[1:])
    if not result.resolve().is_relative_to(root):
        raise ValueError('Resolved path escapes the checkout')
    return result


def check_aliases(root, require_targets=True):
    root = Path(root).resolve()
    aliases = load_aliases(root)
    for name, target in aliases.items():
        old, new = root / name, root / target
        if require_targets and not new.exists():
            raise FileNotFoundError(f'Legacy target unavailable: {target}')
        if os.path.lexists(old):
            if not old.is_symlink() or old.readlink() != Path(target):
                raise FileExistsError(f'Existing path is not the declared alias: {name}')
    return aliases


def restore_aliases(root):
    root = Path(root).resolve()
    aliases = check_aliases(root)
    if (root / '.git').exists() and aliases:
        tracked = subprocess.check_output(
            ['git', 'ls-files', '-z', '--', *aliases], cwd=root).decode().split('\0')
        if any(tracked):
            raise ValueError('Legacy names are still tracked. Use a clean post-migration clone or source copy.')
    created = []
    try:
        for name, target in aliases.items():
            path = root / name
            if not os.path.lexists(path):
                path.symlink_to(target)
                created.append(path)
    except Exception:
        # Remove only aliases created by this invocation, never preexisting files.
        for path in reversed(created):
            if path.is_symlink() and path.readlink() == Path(aliases[path.name]):
                path.unlink()
        raise
    return [p.name for p in created]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--resolve', metavar='LEGACY_PATH', help='Print its current physical path; do not create links')
    group.add_argument('--restore', action='store_true', help='Explicitly restore legacy root links in a disposable reproduction copy')
    args = parser.parse_args()
    try:
        if args.resolve:
            print(canonical_path(args.root, args.resolve))
        elif args.restore:
            print(f'Restored {len(restore_aliases(args.root))} aliases; existing targets and scientific bytes unchanged.')
        else:
            aliases = check_aliases(args.root)
            for name, target in aliases.items():
                print(f'{name} -> {target}')
            print(f'{len(aliases)} declared legacy paths; read-only check, no links created.')
    except (ValueError, OSError, KeyError) as exc:
        parser.exit(2, f'Legacy path error: {exc}\n')


if __name__ == '__main__':
    main()
