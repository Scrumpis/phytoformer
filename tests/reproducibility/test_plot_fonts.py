"""Explicit Python preview font selection, separate from frozen manuscript rendering."""
import importlib.util
from pathlib import Path
import unittest
from unittest import mock
ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('plot_font',ROOT/'plots/public_font.py')
font=importlib.util.module_from_spec(spec);spec.loader.exec_module(font)


class PlotFontTests(unittest.TestCase):
    def test_default_font_is_available_in_the_supported_model_runtime(self):
        with mock.patch.dict(font.os.environ, {}, clear=True):
            self.assertEqual(font.family(), 'DejaVu Sans')

    def test_explicit_installed_open_font_resolves_without_silent_substitution(self):
        with mock.patch.dict(font.os.environ,{'PHYTOFORMER_PLOT_FONT':'DejaVu Sans'},clear=True):
            self.assertEqual(font.family(),'DejaVu Sans')

    def test_missing_default_font_fails_with_actionable_error(self):
        with mock.patch.dict(font.os.environ,{},clear=True),mock.patch.object(font.font_manager,'findfont',side_effect=ValueError('missing')):
            with self.assertRaisesRegex(ValueError,'Required font not installed: DejaVu Sans'):font.family()


if __name__=='__main__':unittest.main()
