"""Read-only formatting, source preservation and SVG geometry validation."""
from pathlib import Path
import hashlib
import json
import re
import struct
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
ORIGINALS = {
    2: 'revalidation/fig1_donor_structure_20261022/figures_v4/Figure_S1_transfer_matrices',
    3: 'revalidation/fig1_donor_structure_20261022/figures_v4/Figure_S2_balanced_candidates',
    4: 'revalidation/fig1_donor_structure_20261022/figures_v4/Figure_S3_winners_specificity',
    6: 'research/experiments/h2az_only/runs/three_single_track_summary_v1/Supplement_H2AZ_three_single_track',
}
NS = '{http://www.w3.org/2000/svg}'


def geometry(root):
    result = []
    def visit(element):
        tag = element.tag.split('}')[-1]
        if tag in ['text', 'metadata'] or element.get('id', '').startswith('formatted_correlation_'):
            return
        if tag in ['path', 'rect', 'use', 'line', 'polygon', 'polyline', 'circle', 'ellipse']:
            result.append((tag, {k: v for k, v in element.attrib.items()
                                if k != 'id' and 'href' not in k and 'url(#' not in v}))
        for child in element:
            visit(child)
    visit(root)
    return result


def max_difference(a, b):
    assert len(a) == len(b)
    maximum = 0.
    for (tag_a, attrs_a), (tag_b, attrs_b) in zip(a, b):
        assert tag_a == tag_b and attrs_a.keys() == attrs_b.keys()
        for key in attrs_a:
            x, y = attrs_a[key], attrs_b[key]
            if x == y:
                continue
            assert key in ['d', 'x', 'y', 'width', 'height', 'transform'], (key, x, y)
            pattern = r'-?\d*\.?\d+(?:[eE][-+]?\d+)?'
            assert re.sub(pattern, '#', x) == re.sub(pattern, '#', y)
            xx, yy = re.findall(pattern, x), re.findall(pattern, y)
            assert len(xx) == len(yy)
            maximum = max(maximum, *(abs(float(i)-float(j)) for i, j in zip(xx, yy)))
    assert maximum <= 1.01e-6, maximum
    return maximum


def text_key(element):
    return (''.join(element.itertext()), element.attrib)


def png_size(path):
    return struct.unpack('>II', path.read_bytes()[16:24])


inputs = json.loads((HERE/'INPUT_IDENTITIES.json').read_text())
for record in inputs:
    assert hashlib.sha256(Path(record['path']).read_bytes()).hexdigest() == record['sha256'], record['path']

results = []
for number, stem in ORIGINALS.items():
    directory = HERE/('ed6' if number == 6 else 'donor_figures')
    name = f'Extended_data_fig{number}'
    original = ET.parse(ROOT/(stem+'.svg')).getroot()
    baseline = ET.parse(directory/'baseline'/(name+'.svg')).getroot()
    revised = ET.parse(directory/(name+'.svg')).getroot()
    assert geometry(original) == geometry(baseline), 'Original rendering not reproduced exactly'
    delta = max_difference(geometry(baseline), geometry(revised))
    assert [original.get(k) for k in ['width', 'height', 'viewBox']] == [revised.get(k) for k in ['width', 'height', 'viewBox']]
    assert png_size(ROOT/(stem+'.png')) == png_size(directory/(name+'.png'))
    assert not revised.findall('.//'+NS+'image')
    width, height = map(float, revised.get('viewBox').split()[2:])
    for group in revised.iter(NS+'g'):
        if group.get('id', '').startswith('formatted_correlation_'):
            for path in group.iter(NS+'path'):
                assert 'transform' not in path.attrib
                coordinates = list(map(float, re.findall(r'-?\d*\.?\d+(?:[eE][-+]?\d+)?', path.get('d'))))
                assert len(coordinates) % 2 == 0
                assert all(0 <= x <= width for x in coordinates[::2])
                assert all(0 <= y <= height for y in coordinates[1::2])
    record = json.loads((directory/(name+'_formatting.json')).read_text())
    assert record['data_artist_sha256_before'] == record['data_artist_sha256_after']
    assert record['axes_positions_unchanged']
    assert record['source_sha256'] == hashlib.sha256((HERE/'code/formatting.py').read_bytes()).hexdigest()
    old_texts, new_texts = original.findall('.//'+NS+'text'), revised.findall('.//'+NS+'text')
    def exempt(text):
        s = ''.join(text.itertext())
        return ('Pearson' in s or s == 'Δr' or s in ['a', 'b', 'c'] or
                (number in [2, 4] and bool(re.match(r'^[abc]  ', s))))
    assert [text_key(t) for t in old_texts if not exempt(t)] == [text_key(t) for t in new_texts if not exempt(t)], 'Unrequested text changed'
    if number in [2, 4]:
        letters = ['a', 'b'] if number == 2 else ['a', 'b', 'c']
        for letter in letters:
            old = next(t for t in old_texts if ''.join(t.itertext()).startswith(letter+'  '))
            new = next(t for t in new_texts if ''.join(t.itertext()) == letter)
            for key in ['x', 'y', 'transform']:
                assert old.get(key) == new.get(key), (letter, key)
            assert 'font-weight: 700' in new.get('style') and 'font-size: 8px' in new.get('style')
    if number == 6:
        old = {t.text: t for t in old_texts if t.text in ['a', 'b', 'c']}
        new = {t.text: t for t in new_texts if t.text in ['a', 'b', 'c']}
        for letter in ['a', 'b']:
            assert old[letter].attrib == new[letter].attrib
        assert old['c'].get('x') == new['c'].get('x')
        assert float(new['c'].get('y')) > float(old['c'].get('y'))
        assert len({new[letter].get('y') for letter in ['a', 'b', 'c']}) == 1
        assert all('font-weight: 700' in new[letter].get('style') for letter in ['a', 'b', 'c'])
    results.append(dict(figure=number, status='PASS', original_to_rebuilt_geometry='EXACT',
                        revised_nontext_elements=len(geometry(revised)),
                        max_svg_roundoff_points=delta, dimensions_unchanged=True,
                        data_values_scales_colors_unchanged=True,
                        unrequested_text_unchanged=True, formatted_labels_inside_canvas=True,
                        svg_bitmap_elements=0))
print(json.dumps(dict(status='PASS', preserved_input_identities=len(inputs), figures=results), indent=2))
