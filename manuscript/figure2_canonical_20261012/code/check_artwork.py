"""Read-only comparison gate: exact SVG preservation outside an approved text edit.

Usage: python3 check_artwork.py REFERENCE.svg CANDIDATE.svg [--measured-label]
Any non-text visual change requires review, even when expected labels remain.
"""
import argparse
from collections import Counter
import hashlib
from pathlib import Path
import xml.etree.ElementTree as ET

def check(before, after, measured=False, figure2=False):
    allowed = before.replace(b'>Observed</text>', b'>Measured</text>') if measured else before
    if measured:
        assert before.count(b'>Observed</text>') == 2, 'Unexpected label count'
    assert after == allowed, 'Unexpected SVG change: inspect a diff and obtain approval'
    if figure2:
        text = [''.join(n.itertext()) for n in ET.fromstring(after).iter() if n.tag.endswith('}text')]
        for expected in ['a','b','c','Fine-tuning','Scratch training','Fine-tuned','Linear probe','ATAC','CAGE','ChIP','median = 0.645','median = 0.749']:
            assert expected in text, 'Missing expected panel/series/annotation: ' + expected

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('reference', type=Path); p.add_argument('candidate', type=Path)
    p.add_argument('--measured-label', action='store_true')
    p.add_argument('--figure2', action='store_true')
    a = p.parse_args()
    check(a.reference.read_bytes(), a.candidate.read_bytes(), a.measured_label, a.figure2)
    nodes = list(ET.fromstring(a.candidate.read_bytes()).iter())
    print('PASS:', a.candidate, 'SHA256', hashlib.sha256(a.candidate.read_bytes()).hexdigest())
    print('SVG element inventory:', dict(Counter(n.tag.split('}')[-1] for n in nodes)))

if __name__ == '__main__':
    main()
