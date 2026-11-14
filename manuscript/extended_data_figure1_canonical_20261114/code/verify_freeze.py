"""Read-only integrity and pointer validation; no figure or analysis execution."""
import hashlib
import json
from pathlib import Path
import struct
import xml.etree.ElementTree as ET

PACKAGE = Path(__file__).resolve().parents[1]
ROOT = PACKAGE.parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(identity):
    path = ROOT / identity['path']
    assert path.is_file(), str(path)
    assert digest(path) == identity['sha256'], str(path)
    assert path.stat().st_size == identity['bytes'], str(path)


sealed = 0
for row in (PACKAGE / 'SHA256SUMS').read_text().splitlines():
    expected, relative = row.split('  ', 1)
    assert digest(PACKAGE / relative) == expected, relative
    sealed += 1

freeze = json.loads((PACKAGE / 'FREEZE.json').read_text())
for pair in freeze['exact_copies']:
    check(pair['destination'])
    source = ROOT / pair['source']['path']
    if source.exists():
        check(pair['source'])
    assert pair['source']['sha256'] == pair['destination']['sha256']

manifest = json.loads((ROOT / 'CANONICAL_SCIENTIFIC_MANIFEST.json').read_text())
before = json.loads((PACKAGE / 'source_data/MANIFEST_BEFORE_PROMOTION.json').read_text())
entry = manifest['supplementary']['extended_data_figure1']
assert entry['status'] == 'FROZEN_USER_APPROVED_CURRENT_CANONICAL'
assert entry['root'] == str(PACKAGE.relative_to(ROOT))
for identity in [entry['freeze_record'], entry['integrity_inventory'],
                 entry['source_script'], *entry['artifacts']]:
    check(identity)
assert manifest['artwork_freeze_holds']['Extended Data Figure 1']['active_candidate'] == entry['root']
# Promotion adds exactly one supplementary entry and one artwork hold. Other
# historical/scientific definitions, including every Figure 3 entry, stay intact.
comparison = json.loads(json.dumps(manifest))
del comparison['supplementary']['extended_data_figure1']
del comparison['artwork_freeze_holds']['Extended Data Figure 1']
assert comparison == before, 'Unexpected change outside ED1 promotion'

approved = json.loads((PACKAGE / 'source_data/approved_BUILD_MANIFEST.json').read_text())
assert approved['include_phylogenetic_extension'] is False
assert approved['canvas_coordinates'] == [540, 770]
assert approved['text_outside_canvas'] == []
assert approved['shaded_label_containment'] == {'Trunk': True, 'Head': True}
assert digest(PACKAGE / 'code/build_ed1.py') == approved['source']['sha256']
for identity in [approved['theme'], *approved['fonts']]:
    # Recorded original paths are absolute. Bind current portable inputs by
    # basename to the repository's shared plotting assets.
    path = ROOT / 'plots' / Path(identity['path']).name
    assert digest(path) == identity['sha256'], str(path)
svg = ET.parse(PACKAGE / 'Extended_data_fig1.svg').getroot()
assert not svg.findall('.//{http://www.w3.org/2000/svg}image')
labels = json.loads((PACKAGE / 'source_data/approved_LABELS.json').read_text())
assert sum(x['text'] == 'Pearson’s ' and not x['italic'] for x in labels) == 2
assert sum(x['text'] == 'r' and x['italic'] for x in labels) == 2
assert any(x['text'] == 'Prediction bin\n(128bp)' for x in labels)
assert not any(x['text'] == 'Increasing phylogenetic distance' for x in labels)
png = (PACKAGE / 'Extended_data_fig1.png').read_bytes()
assert list(struct.unpack('>II', png[16:24])) == [1576, 2248]
print(f'PASS: {sealed} sealed files; {len(freeze["exact_copies"])} exact approved copies; '
      'canonical ED1 pointers; previous scientific registry unchanged; '
      'builder/fonts/theme and recorded crop/labels/vector checks')
