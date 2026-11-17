"""Read-only syntax, duplication, artifact and reference inventory. No script execution."""
import ast
import argparse
from collections import defaultdict
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from legacy_paths import canonical_path

ROOT = Path(__file__).resolve().parents[1]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, default=ROOT/'docs/reorganization',
                        help='Report directory; use a new directory to preserve previous audit evidence')
    args = parser.parse_args()
    dest = args.output_dir.resolve()
    dest.mkdir(parents=True, exist_ok=True)
    os.chdir(ROOT)
    inventory = json.loads((ROOT / 'docs/reorganization/inventory.json').read_text())
    groups = defaultdict(list)
    for row in inventory:
        if Path(row['old_path']).suffix in {'.py', '.R', '.sh', '.sb', '.slurm'}:
            groups[row['sha256']].append(row['new_path'])
    duplicates = [v for v in groups.values() if len(v) > 1]
    (dest / 'duplicate_sources.json').write_text(json.dumps(duplicates, indent=2) + '\n')
    (dest / 'large_files.json').write_text(json.dumps([r for r in inventory if r['bytes'] >= 10_000_000], indent=2) + '\n')
    results = {'python_checked': 0, 'shell_checked': 0, 'python_errors': [], 'shell_errors': [], 'broken_symlinks': [], 'secret_pattern_paths': []}
    patterns = re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36}')
    for base, ds, fs in os.walk('.'):
        ds[:] = [d for d in ds if d not in {'.git', '.agents', '.aws', '.codex', '__pycache__', '.pytest_cache'} and not (Path(base) / d).is_symlink()]
        if any(Path(base).is_relative_to(p) for p in (
            Path('docs/reorganization/original_sources'),
            Path('docs/integration_audit/originals'),
        )):
            ds[:] = []
            continue
        for f in fs:
            p = Path(base) / f
            if p.is_symlink():
                if not p.exists(): results['broken_symlinks'].append(str(p))
                continue
            if p.suffix == '.py':
                results['python_checked'] += 1
                try: ast.parse(p.read_bytes(), filename=str(p))
                except (SyntaxError, ValueError) as exc: results['python_errors'].append({'path': str(p), 'error': str(exc)})
            if p.suffix in {'.sh', '.sb', '.slurm'}:
                results['shell_checked'] += 1
                r = subprocess.run(['bash', '-n', str(p)], text=True, capture_output=True)
                if r.returncode: results['shell_errors'].append({'path': str(p), 'error': r.stderr})
            if p.suffix in {'.py', '.sh', '.json', '.yaml', '.yml', '.md', '.txt'} and p.stat().st_size < 2_000_000:
                if patterns.search(p.read_text(errors='replace')): results['secret_pattern_paths'].append(str(p))
    # Directory symlinks are excluded from walk; check them explicitly.
    plan = json.loads((ROOT / 'docs/reorganization/move_plan.json').read_text())
    for old in plan:
        # Clones omit aliases for declared local-only logs/artifacts. Required
        # distributed paths/aliases are checked by validate_repository_structure.
        if Path(old).is_symlink() and not Path(old).exists():
            results['broken_symlinks'].append(old)
    (dest / 'static_checks.json').write_text(json.dumps(results, indent=2) + '\n')
    manifest = json.loads(canonical_path(ROOT, 'CANONICAL_SCIENTIFIC_MANIFEST.json').read_text())
    deps = {}
    def walk(value):
        if isinstance(value, dict):
            if isinstance(value.get('path'), str):
                s = value['path']; p = Path(s)
                recorded_absolute = p.is_absolute()
                if not recorded_absolute: p = canonical_path(ROOT, s)
                deps[s] = {'exists': p.exists(), 'absolute': recorded_absolute, 'recorded_sha256': value.get('sha256'), 'note': 'existence only; hash not reverified by availability check'}
            for v in value.values(): walk(v)
        elif isinstance(value, list):
            for v in value: walk(v)
    walk(manifest)
    (dest / 'dependency_availability.json').write_text(json.dumps(deps, indent=2) + '\n')
    print(json.dumps({k:v for k,v in results.items() if k not in ['secret_pattern_paths']}, indent=2))
    print('Duplicate source hash groups:', len(duplicates), '; manifest paths:', len(deps))
    if results['python_errors'] or results['shell_errors'] or results['broken_symlinks']:
        raise SystemExit(1)

if __name__ == '__main__': main()
