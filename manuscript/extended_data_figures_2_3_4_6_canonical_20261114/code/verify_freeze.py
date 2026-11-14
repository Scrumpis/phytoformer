"""Read-only verification of author-approved ED2/3/4/6 artwork and provenance."""
import argparse
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET

PACKAGE = Path(__file__).resolve().parents[1]
ROOT = PACKAGE.parents[1]
NUMBERS = [2, 3, 4, 6]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(identity):
    path = ROOT/identity['path']
    assert sha(path) == identity['sha256'], str(path)
    assert path.stat().st_size == identity['bytes'], str(path)


def seal(directory):
    count = 0
    for line in (directory/'SHA256SUMS').read_text().splitlines():
        digest, relative = line.split('  ', 1)
        assert sha(directory/relative) == digest, str(directory/relative)
        count += 1
    return count


def main(scope=False):
    count = seal(PACKAGE)
    freeze = json.loads((PACKAGE/'FREEZE.json').read_text())
    for pair in freeze['exact_copies']:
        check(pair['destination'])
        assert pair['source']['sha256'] == pair['destination']['sha256']
        if (ROOT/pair['source']['path']).exists():
            check(pair['source'])
    manifest = json.loads((ROOT/'CANONICAL_SCIENTIFIC_MANIFEST.json').read_text())
    before = json.loads((PACKAGE/'source_data/MANIFEST_BEFORE_PROMOTION.json').read_text())
    for number in NUMBERS:
        entry = manifest['supplementary'][f'extended_data_figure{number}']
        assert entry['figure'] == f'Extended Data Figure {number}'
        assert entry['status'] == 'FROZEN_USER_APPROVED_CURRENT_CANONICAL'
        assert entry['root'] == str(PACKAGE.relative_to(ROOT))
        for identity in [entry['freeze_record'], entry['integrity_inventory'],
                         *entry['source_scripts'], *entry['artifacts']]:
            check(identity)
        hold = manifest['artwork_freeze_holds'][f'Extended Data Figure {number}']
        assert hold['active_candidate'] == entry['root']
        assert hold['freeze_record'] == str((PACKAGE/'FREEZE.json').relative_to(ROOT))
        svg = ET.parse(PACKAGE/f'Extended_data_fig{number}.svg').getroot()
        assert not svg.findall('.//{http://www.w3.org/2000/svg}image')
        record = json.loads((PACKAGE/f'source_data/Extended_data_fig{number}_formatting.json').read_text())
        assert record['data_artist_sha256_before'] == record['data_artist_sha256_after']
        assert record['axes_positions_unchanged']
        assert record['source_sha256'] == sha(PACKAGE/'code/formatting.py')
    # The historical name contains figure2, but current manuscript identity is ED5.
    assert manifest['supplementary']['extended_data_figure5'] == before['supplementary']['extended_data_figure2']
    prior = {}
    for relative in freeze['preserved_frozen_packages']:
        prior[relative] = seal(ROOT/relative)
    # Preserve ED1's content and current pointers without invoking its older
    # verifier's over-broad equality check against a pre-ED2/3/4/6 registry.
    assert manifest['supplementary']['extended_data_figure1'] == before['supplementary']['extended_data_figure1']
    for identity in manifest['supplementary']['extended_data_figure1']['artifacts']:
        check(identity)
    if scope:
        restored = json.loads(json.dumps(manifest))
        for number in NUMBERS:
            del restored['supplementary'][f'extended_data_figure{number}']
            del restored['artwork_freeze_holds'][f'Extended Data Figure {number}']
        restored['supplementary']['extended_data_figure2'] = restored['supplementary'].pop('extended_data_figure5')
        assert restored == before, 'Change outside approved ED freeze/numbering scope'
    print(json.dumps(dict(status='PASS', sealed_files=count,
        exact_approved_copies=len(freeze['exact_copies']), figures=NUMBERS,
        canonical_pointers='PASS', unchanged_data_artist_hashes='PASS',
        ed5_lineage_preserved='PASS', prior_package_seal_counts=prior,
        promotion_scope='PASS' if scope else 'not requested'), indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--check-promotion-scope', action='store_true')
    main(parser.parse_args().check_promotion_scope)
