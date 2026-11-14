"""Read-only structural/identity checks for the two staged ED1 variants."""
import hashlib
import json
from pathlib import Path
import struct
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
base = json.loads((HERE / 'BASE_SOURCE.json').read_text())
assert hashlib.sha256(Path(base['source']).read_bytes()).hexdigest() == base['source_sha256']
results = {}
for folder, extension, height in [('exports', False, 770), ('with_extension', True, 960)]:
    directory = HERE / folder
    manifest = json.loads((directory / 'BUILD_MANIFEST.json').read_text())
    labels = json.loads((directory / 'LABELS.json').read_text())
    assert manifest['include_phylogenetic_extension'] == extension
    assert manifest['canvas_coordinates'] == [540, height]
    assert manifest['text_outside_canvas'] == []
    assert manifest['shaded_label_containment'] == {'Trunk': True, 'Head': True}
    for identity in [manifest['source'], manifest['theme'], *manifest['fonts'], *manifest['exports']]:
        assert hashlib.sha256(Path(identity['path']).read_bytes()).hexdigest() == identity['sha256']
    assert sum(x['text'] == 'Pearson’s ' and not x['italic'] for x in labels) == 2
    assert sum(x['text'] == 'r' and x['italic'] for x in labels) == 2
    assert any(x['text'] == 'Prediction bin\n(128bp)' for x in labels)
    assert not any('Pearson’s R' in x['text'] or 'Prediction Bin' in x['text'] for x in labels)
    footer = {'Increasing phylogenetic distance', 'A. thaliana', 'A. lyrata', 'Brassica', 'Poplar', 'Clover', 'Tomato'}
    found = footer.intersection(x['text'] for x in labels)
    assert found == (footer if extension else set())
    svg = ET.parse(directory / 'Extended_data_fig1.svg').getroot()
    assert not svg.findall('.//{http://www.w3.org/2000/svg}image'), 'Bitmap in SVG'
    data = (directory / 'Extended_data_fig1.png').read_bytes()
    assert data[:8] == b'\x89PNG\r\n\x1a\n'
    size = list(struct.unpack('>II', data[16:24]))
    assert abs(size[1] / size[0] - height / 540) < .002
    results[folder] = {'status': 'PASS', 'png_pixels': size,
                       'svg_image_elements': 0, 'phylogenetic_footer_labels': sorted(found),
                       'shaded_labels_contained': True, 'source_and_export_hashes': 'PASS'}
print(json.dumps(results, indent=2))
