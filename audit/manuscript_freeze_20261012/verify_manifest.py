"""Check the authority graph, panel completeness and its bound small artifacts.

Large-artifact evidence is explicit in the manifest; collect.py already hashes
the final checkpoint. This check never regenerates results or changes files.
"""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[2]
manifest = json.loads((ROOT / 'CANONICAL_SCIENTIFIC_MANIFEST.json').read_text())
assert manifest['submission_target'] == 'Nature Genetics'
assert set(manifest['panels']) == {'1a', '1b', '1c', '1d', '2a', '2b', '2c', '3a', '3b', '3c'}
assert manifest['final_model_training']['selected_epoch_one_based'] == 66
assert manifest['final_model_training']['training_stopped_epoch_one_based'] == 74
for p in ['CANONICAL_MANUSCRIPT_FIG1.json', 'CANONICAL_MANUSCRIPT_EXTENDED_DATA_FIG2.json',
          'revalidation/figure2_publication/CANONICAL_NATURE_PLANTS_FIG2.json']:
    authority = json.loads((ROOT / p).read_text())
    assert authority['scientific_authority'] == 'CANONICAL_SCIENTIFIC_MANIFEST.json'
    assert authority['submission_target'] == manifest['submission_target']
checked = 0
for record in manifest['artifact_inventory'].values():
    p = ROOT / record['path']
    assert p.exists() and p.stat().st_size == record['bytes'], p
    if record['bytes'] <= 10_000_000:
        assert hashlib.sha256(p.read_bytes()).hexdigest() == record['sha256'], p
        checked += 1
model = manifest['final_model_training']['checkpoint']
for name in ['2a', '2c', '3a', '3b', '3c']:
    assert manifest['panels'][name]['model']['sha256'] == model['sha256']
assert len(manifest['panels']['2b']['model']) == 42
assert len(manifest['panels']['3c']['statistics']) == 24
assert manifest['current_manuscript']['path'] is None
verification = json.loads((ROOT / manifest['verification']).read_text())
assert verification['status'] == 'PASS'
assert verification['coverage']['all_frozen_test_windows_used']
assert verification['coverage']['full_input_overlap_pairs'] == 0
print(f'PASS: all ten panels, authority graph, model66/74, 42subset runs, 24thresholds; '
      f'{checked} small artifact hashes and all artifact sizes; current manuscript limitation explicit')
