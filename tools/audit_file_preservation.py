"""Independently hash every original inventory entry without changing scientific files.

Require a new report path. Repair chains require both before/after hashes and
preserved originals. Other changed documentation is accountable only if exact
original bytes are found in an explicit original-backup namespace.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(4194304), b''):
            h.update(block)
    return h.hexdigest()


def audit(output):
    if output.exists():
        raise FileExistsError(output)
    inventory = json.loads((ROOT/'docs/reorganization/inventory.json').read_text())
    backups = defaultdict(list)
    for directory in ['docs/reorganization', 'docs/integration_audit/originals']:
        for path in (ROOT/directory).rglob('*'):
            if path.is_file() and 'original' in str(path.relative_to(ROOT)):
                backups[sha(path)].append(str(path.relative_to(ROOT)))
    changes = []
    for rel in ['docs/reorganization/content_changes.json', 'docs/integration_audit/changes.json']:
        changes.extend(json.loads((ROOT/rel).read_text()))
    results = []
    for row in inventory:
        path = ROOT/row['new_path']
        result = {'old_path': row['old_path'], 'new_path': row['new_path'], 'classification': row['classification']}
        assert row['classification'] and row['evidence'], row['old_path']
        if not path.is_file():
            result['status'] = 'MISSING'
        else:
            expected = row['sha256']
            for change in changes:
                if change['path'] == row['new_path']:
                    assert change['before_sha256'] == expected, change['path']
                    assert sha(ROOT/change['original_preserved']) == expected, change['path']
                    expected = change['after_sha256']
            actual = sha(path)
            result['current_sha256'] = actual
            if actual == row['sha256']:
                result['status'] = 'identical'
            elif actual == expected:
                result['status'] = 'documented_repair_with_preserved_original'
            elif path.suffix == '.pyc' or '.pytest_cache/' in str(path):
                result['status'] = 'regenerated_cache'
            elif row['sha256'] in backups:
                result['status'] = 'changed_with_original_backup'
                result['original_backups'] = backups[row['sha256']]
            else:
                result['status'] = 'UNEXPLAINED_CHANGE'
        if row['old_path'] != row['new_path']:
            assert (ROOT/row['old_path']).resolve() == path.resolve(), row['old_path']
        results.append(result)
    counts = dict(Counter(r['status'] for r in results))
    output.write_text(json.dumps({'inventoried_files': len(inventory), 'counts': counts, 'results': results}, indent=2)+'\n')
    print(json.dumps(counts))
    if counts.get('MISSING', 0) or counts.get('UNEXPLAINED_CHANGE', 0):
        raise SystemExit(1)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output', type=Path, required=True)
    audit(ap.parse_args().output)
