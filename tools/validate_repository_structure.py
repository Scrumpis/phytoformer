"""Verify portable relocated files; optionally verify retained local artifacts too."""
import argparse
import hashlib
import json
from pathlib import Path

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
    approved_exclusions = {
        'archive/deprecated/artwork/publication_figures_20261004_fig3a_metadata_heatmap_v1/Fig3_heatmap_candidate.pdf',
        'audit/fig3c_annotation_enrichment_layout_20261110/attempts/initial_layout/figures/Fig3_A.pdf',
    } if public_export else set()
    checked = external = caches = excluded = 0
    for row in rows:
        target = root/row['new_path']
        if row['new_path'] in approved_exclusions and not target.exists():
            excluded += 1
            continue
        if target.suffix == '.pyc':
            caches += 1
            continue
        if policy[row['new_path']] == 'local_external' and not include_local_artifacts:
            external += 1
            continue
        assert target.is_file(), f'Missing required file: {target}'
        assert digest(target) == expected_content(root, row), f'Changed content: {target}'
        assert (root/row['old_path']).resolve() == target.resolve(), row['old_path']
        checked += 1
    for rel in ['finetune/finetune_enformer.py', 'zero_shot/run_zero_shot.py',
                'revalidation/evaluate_publication_checkpoint.py',
                'manuscript/figure3_candidate_v16/code/build.py',
                'research/experiments/h2az_only/prepare.py']:
        assert (root/rel).is_file(), rel
    print(f'PASS: {checked} relocated files hashed; {external} declared local artifacts not requested; {caches} regenerable caches excluded')
    if public_export:
        print(f'Public export: {excluded} documented historical artwork holds excluded; source hashes remain enforced')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--include-local-artifacts', action='store_true', help='Also hash retained ignored scientific artifacts/logs; requires full local worktree')
    ap.add_argument('--public-export', action='store_true', help='Permit only the two documented historical PDF holds to be absent; all other source checks remain enforced')
    args = ap.parse_args()
    validate(args.include_local_artifacts, public_export=args.public_export)
