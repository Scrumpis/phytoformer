"""Verify portable relocated files; optionally verify retained local artifacts too."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from legacy_paths import canonical_path, check_aliases

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def expected_content(root, row):
    expected = row['sha256']
    for manifest in ['docs/reorganization/content_changes.json', 'docs/integration_audit/changes.json']:
        path = root / manifest
        if not path.exists():
            continue
        for change in json.loads(path.read_text()):
            if change['path'] != row['new_path']:
                continue
            assert change['before_sha256'] == expected, f'Broken repair chain: {row["new_path"]}'
            assert digest(root/change['original_preserved']) == expected, change['original_preserved']
            expected = change['after_sha256']
    return expected


def validate(include_local_artifacts=False, root=ROOT, public_export=False):
    rows = json.loads((root/'docs/reorganization/moves.json').read_text())
    policy = {r['path']: r['disposition'] for r in json.loads((root/'docs/integration_audit/artifact_policy.json').read_text())}
    assert set(policy) == {r['new_path'] for r in rows}, 'Artifact policy does not cover every move'
    aliases = check_aliases(root)
    relocations = root/'docs/reorganization/retired_root_aliases.json'
    if relocations.exists():
        for row in json.loads(relocations.read_text()).get('moved_documents', []):
            assert digest(root/row['new_path']) == row['sha256'], row['new_path']
    checked = external = caches = excluded = 0
    for row in rows:
        target = root/row['new_path']
        if target.suffix == '.pyc':
            caches += 1
            continue
        if policy[row['new_path']] == 'local_external' and not include_local_artifacts:
            external += 1
            continue
        assert target.is_file(), f'Missing required file: {target}'
        assert digest(target) == expected_content(root, row), f'Changed content: {target}'
        assert canonical_path(root, row['old_path'], aliases=aliases).resolve() == target.resolve(), row['old_path']
        checked += 1
    for rel in ['finetune/finetune_enformer.py', 'zero_shot/run_zero_shot.py',
                'revalidation/evaluate_publication_checkpoint.py',
                'manuscript/figure3_candidate_v16/code/build.py',
                'research/experiments/h2az_only/prepare.py']:
        assert (root/rel).is_file(), rel
    print(f'PASS: {checked} relocated files hashed; {external} declared local artifacts not requested; {caches} regenerable caches excluded')
    if public_export:
        print('Public source: all required scientific targets enforced; retired aliases are optional')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--include-local-artifacts', action='store_true', help='Also hash retained ignored scientific artifacts/logs; requires full local worktree')
    ap.add_argument('--public-export', action='store_true', help='Compatibility flag for public-source validation; no scientific target exclusions')
    args = ap.parse_args()
    validate(args.include_local_artifacts, public_export=args.public_export)
