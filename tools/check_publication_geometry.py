"""Read-only independent interval/split check on named publication BEDs; no inference."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def inspect(bed, targets):
    rows = []
    for line in bed.read_text().splitlines():
        chrom, start, end, split = line.split()[:4]
        start, end = int(start), int(end)
        assert end-start == 114688, (chrom, start, end)
        rows.append((chrom, start-40960, end+40960, split))
    overlaps = []
    for i, a in enumerate(rows):
        for b in rows[i+1:]:
            if a[0] == b[0] and a[3] != b[3] and max(a[1], b[1]) < min(a[2], b[2]):
                overlaps.append({'a': a, 'b': b, 'overlap_bp': min(a[2], b[2])-max(a[1], b[1])})
    tracks = list(csv.DictReader(targets.open(), delimiter='\t'))
    assert [int(x['index']) for x in tracks] == list(range(len(tracks)))
    assert len({x['identifier'] for x in tracks}) == len(tracks)
    return {'bed': str(bed), 'bed_sha256': hashlib.sha256(bed.read_bytes()).hexdigest(),
            'targets': str(targets), 'targets_sha256': hashlib.sha256(targets.read_bytes()).hexdigest(),
            'counts': dict(Counter(x[3] for x in rows)), 'full_input_bp': 196608,
            'target_bp': 114688, 'inputs_extending_left_of_reference': sum(x[1] < 0 for x in rows),
            'padding_note': 'Negative context starts require reader padding; this interval check does not verify padded sequence bytes', 'cross_split_input_overlaps': overlaps,
            'ordered_unique_target_channels': len(tracks), 'chromosomes': sorted({x[0] for x in rows})}

if __name__ == '__main__':
    manifest = json.loads((ROOT/'CANONICAL_SCIENTIFIC_MANIFEST.json').read_text())
    ath = Path(manifest['panels']['1a']['dataset']['dataset_manifest']['sequences.bed']['path']).parent
    aly = Path(manifest['panels']['3a']['dataset']['dataset_files'][2]['path']).parent
    results = {name: inspect(base/'sequences.bed', base/'targets.txt') for name, base in [('athaliana', ath), ('alyrata', aly)]}
    (ROOT/'docs/reorganization/real_data_geometry_check.json').write_text(json.dumps(results, indent=2)+'\n')
    for name, result in results.items():
        print(name, result['counts'], 'tracks', result['ordered_unique_target_channels'], 'cross-split context overlaps', len(result['cross_split_input_overlaps']))
