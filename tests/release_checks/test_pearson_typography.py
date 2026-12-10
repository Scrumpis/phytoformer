"""An italic style declaration must survive a renderer with no italic font face."""
import importlib.util
import hashlib
import json
from pathlib import Path
import sys
import unittest
import xml.etree.ElementTree as E

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'reproducibility'))
spec = importlib.util.spec_from_file_location('export_svg', ROOT / 'reproducibility/figures/export_svg.py')
typography = importlib.util.module_from_spec(spec); spec.loader.exec_module(typography)


class GlyphFixture:
    def advance(self, text, style): return len(text) * 2.
    def path(self, style): return 'M0,-4 L1,-4 L1,0 L0,0 Z'


class PearsonTypographyTests(unittest.TestCase):
    def test_existing_exports_preserve_svg_before_typography_changes(self):
        import tempfile
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'figure.svg'
            source = b'<svg xmlns="http://www.w3.org/2000/svg"><text>Pearson r</text></svg>'
            path.write_bytes(source)
            path.with_suffix('.png').write_bytes(b'existing artwork')
            with self.assertRaises(FileExistsError): typography.export(path)
            self.assertEqual(path.read_bytes(), source)
            self.assertEqual(path.with_suffix('.png').read_bytes(), b'existing artwork')

    def test_variable_becomes_slanted_geometry_without_italic_font_lookup(self):
        root = E.fromstring('''<svg xmlns="http://www.w3.org/2000/svg"><path d="M0,0 L9,9"/>
          <text x="2" y="8">r</text>
          <text x="20" y="8" textLength="2px" style="font-style: italic">r</text></svg>''')
        before = typography.shapes(root)
        record = typography.italicize(root, GlyphFixture())
        outlined = [n for n in root if n.get('data-pearson-italic') == 'true']
        self.assertEqual(len(outlined), 1)
        self.assertIn('skewX(-12)', outlined[0].get('transform'))
        self.assertIn('M0,-4', outlined[0].get('d'))
        self.assertIn('stroke:none', outlined[0].get('style'))
        # A plain r that is a separately laid-out letter in "Pearson" stays roman.
        self.assertEqual([n.text for n in root if n.tag.endswith('text')], ['r'])
        self.assertEqual(typography.shapes(root), before)
        self.assertEqual(record['non_text_sha256_before'], record['non_text_sha256_after'])

    def test_inline_correlation_and_delta_keep_numerals_and_original_geometry(self):
        root = E.fromstring('''<svg xmlns="http://www.w3.org/2000/svg"><circle cx="17" cy="23" r="2"/>
          <text x="50" y="10" text-anchor="middle">Pearson’s <tspan font-style="italic">r</tspan></text>
          <text x="5" y="25">mean Δr = 0.150; r = 0.748</text></svg>''')
        before = typography.shapes(root)
        labels = [''.join(n.itertext()) for n in root if n.tag.endswith('text')]
        record = typography.italicize(root, GlyphFixture())
        self.assertEqual(sum(r['symbols'] for r in record['changes']), 3)
        self.assertEqual([''.join(n.itertext()) for n in root if n.tag.endswith('text')], labels)
        self.assertEqual(typography.shapes(root), before)

    def test_repeated_export_does_not_double_slant_or_duplicate_symbols(self):
        root = E.fromstring('''<svg xmlns="http://www.w3.org/2000/svg">
          <text x="5" y="25">Pearson's r = 0.748</text></svg>''')
        typography.italicize(root, GlyphFixture())
        saved = E.tostring(root)
        self.assertEqual(typography.italicize(root, GlyphFixture())['changes'], [])
        self.assertEqual(E.tostring(root), saved)


if __name__ == '__main__': unittest.main()
