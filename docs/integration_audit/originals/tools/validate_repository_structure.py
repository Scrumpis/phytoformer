"""Check original-to-current byte accounting, aliases and essential workflow paths."""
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

def validate():
    evidence = ROOT / 'docs/reorganization'
    changes = {r['path']: r for r in json.loads((evidence / 'content_changes.json').read_text())}
    regenerated = []
    rows = json.loads((evidence / 'moves.json').read_text())
    for r in rows:
        target = ROOT / r['new_path']
        assert target.is_file(), f'Missing moved file: {target}'
        if target.suffix == '.pyc':
            regenerated.append(r['new_path'])
            continue  # Import caches are regenerable, not scientific artifacts.
        change = changes.get(r['new_path'])
        expected = change['after_sha256'] if change else r['sha256']
        assert digest(target) == expected, f'Changed content: {target}'
        assert (ROOT / r['old_path']).resolve() == target.resolve(), r['old_path']
        if change:
            assert digest(ROOT / change['original_preserved']) == r['sha256'], r['new_path']
    for rel in ['finetune/finetune_enformer.py', 'zero_shot/run_zero_shot.py',
                'revalidation/evaluate_publication_checkpoint.py',
                'manuscript/figure3_candidate_v16/code/build.py',
                'research/experiments/h2az_only/prepare.py']:
        assert (ROOT / rel).is_file(), rel
    print(f'PASS: {len(rows)} moved files accounted for; {len(regenerated)} regenerable caches excluded from post-test hashes; {len(changes)} preserved path repairs')

if __name__ == '__main__':
    validate()
