"""Apply the two approved Figure 3 style changes without rebuilding scientific panels."""
from pathlib import Path
import csv
import hashlib
import json
import re
import shutil
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
PARENT = REPO / 'manuscript/figure3_candidate_v17'
HEATMAP = REPO / 'manuscript/figure3_candidate_v16'
NEGATIVE, NEUTRAL, POSITIVE = '#D98C86', '#F7F7F4', '#72B7AD'
sys.dont_write_bytecode = True
sys.path.insert(0, str(PARENT / 'code'))
from render import export

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def color(value, limit):
    a = tuple(int(NEUTRAL[i:i+2], 16) for i in (1, 3, 5))
    endpoint = NEGATIVE if value < 0 else POSITIVE
    b = tuple(int(endpoint[i:i+2], 16) for i in (1, 3, 5))
    fraction = abs(value) / limit
    assert 0 <= fraction <= 1
    return '#' + ''.join(f'{round(x + fraction * (y-x)):02X}' for x, y in zip(a, b))

def recolor(svg, values, limit):
    counts = {'cells': 0, 'colorbar': 0}
    edits = []
    def replace(match):
        original = match.group()
        element = ET.fromstring(original)
        if element.get('class') == 'correlation-cell':
            key = (int(element.get('data-track-index')), element.get('data-target'))
            fill = color(values[key], limit)
            counts['cells'] += 1
        elif all(element.get(k) == v for k, v in [('y','12'),('height','4'),('width','0.465')]):
            j = counts['colorbar']
            fill = color(-limit + 2 * limit * j / 199, limit)
            counts['colorbar'] += 1
        else:
            return original
        changed, n = re.subn(r'fill="#[0-9a-fA-F]{6}"', f'fill="{fill}"', original)
        assert n == 1
        edits.append((original, changed))
        return changed
    changed = re.sub(r'<rect\b[^>]+/>', replace, svg)
    assert counts == {'cells': 352, 'colorbar': 200}, counts
    return changed, edits

def main():
    assert not (ROOT / 'Fig3_v18.svg').exists(), 'Use a new package for another style revision.'
    source_paths = [p for p in PARENT.rglob('*') if p.is_file() and '__pycache__' not in p.parts]
    source_paths += [HEATMAP / name for name in ['rows.tsv', 'Fig3a_heatmap.svg', 'provenance.json']]
    protected = {str(p): sha(p) for p in source_paths}
    rows = list(csv.DictReader((HEATMAP / 'rows.tsv').open(), delimiter='\t'))
    values = {(int(r['track_index']), mark): float(r[mark + '_correlation'])
              for r in rows for mark in ['H3K4me3', 'H3K27me3']}
    assert len(values) == 352
    limit = max(abs(v) for v in values.values())
    assert [-limit, limit] == json.loads((HEATMAP / 'provenance.json').read_text())['limits']
    original = (PARENT / 'Fig3_v17.svg').read_text()
    updated, edits = recolor(original, values, limit)
    labels = re.findall(r'<text\b[^>]*>Observed</text>', updated)
    assert len(labels) == 2
    for label in labels:
        node = ET.fromstring(label)
        assert node.get('x') == '43.58' and node.get('y') in ['315.57', '437.07']
        changed = label.replace('>Observed<', '>Measured<')
        changed = re.sub(r" (?:textLength|lengthAdjust)=(?:'[^']*'|\"[^\"]*\")", '', changed)
        assert updated.count(label) == 1
        updated = updated.replace(label, changed)
        edits.append((label, changed))
    # Only the552 color fills and two requested label edits are permitted.
    restored = updated
    for before, after in reversed(edits):
        assert restored.count(after) == 1
        restored = restored.replace(after, before)
    assert restored == original
    a_original = (HEATMAP / 'Fig3a_heatmap.svg').read_text()
    panel_a, _ = recolor(a_original, values, limit)
    panel_b = ('<svg xmlns="http://www.w3.org/2000/svg" width="354pt" height="330.55pt" '
               'viewBox="0 140 354 330.55">' + updated + '</svg>')
    for stem, content, width, height in [
        ('Fig3_v18', updated, 510.24, 470.55),
        ('Fig3a_v18', panel_a, 510.24, 140),
        ('Fig3b_v18', panel_b, 354, 330.55),
    ]:
        path = ROOT / (stem + '.svg')
        assert not path.exists()
        path.write_text(content)
        export(path, width, height)
    # Panel c is delivered unchanged, byte-for-byte, in every existing format.
    for ext in ['svg', 'pdf', 'png']:
        shutil.copyfile(PARENT / f'Fig3c_v17.{ext}', ROOT / f'Fig3c_v18.{ext}')
    (ROOT / 'source_data').mkdir(exist_ok=False)
    for source, name in [(HEATMAP / 'rows.tsv', 'heatmap_rows.tsv'),
                         (PARENT / 'results/enrichment_all_thresholds.tsv', 'enrichment_all_thresholds.tsv')]:
        shutil.copyfile(source, ROOT / 'source_data' / name)
    for path, digest in protected.items():
        assert sha(path) == digest, path
    provenance = dict(parent=str(PARENT), sources_sha256=protected,
                      palette={'negative': NEGATIVE, 'zero': NEUTRAL, 'positive': POSITIVE},
                      limits=[-limit, limit], normalization='linear RGB interpolation about zero; abs(r)/limit',
                      changed_correlation_fills=352, changed_colorbar_fills=200, changed_labels=2,
                      only_allowed_svg_edits=True, numerical_inputs_unchanged=True,
                      panel_c_files_byte_identical=True,
                      export='existing system librsvg/Cairo; repository Arial; PDF/SVG and450dpi PNG')
    (ROOT / 'provenance.json').write_text(json.dumps(provenance, indent=2)+'\n')
    print('PASS: 352 cell fills, 200 color-bar fills, two labels; all other SVG bytes retained.')
    print('Palette:', NEGATIVE, NEUTRAL, POSITIVE, 'symmetric limits:', limit)

if __name__ == '__main__':
    main()
