"""Source-only no-overwrite/publication checks; no font or scientific runtime needed."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest import mock

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('canonical_render',ROOT/'reproducibility/render.py')
render=importlib.util.module_from_spec(spec);spec.loader.exec_module(render)


class RenderSafetyTests(unittest.TestCase):
    def test_existing_render_destination_is_preserved_before_font_access(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp);(path/'original').write_text('keep')
            with self.assertRaises(FileExistsError):render.render('fig1',path,path/'absent-fonts')
            self.assertEqual((path/'original').read_text(),'keep')

    def test_resolved_repository_output_alias_is_rejected_before_fonts(self):
        with tempfile.TemporaryDirectory() as temp:
            link=Path(temp)/'alias';link.symlink_to(ROOT,target_is_directory=True)
            with self.assertRaisesRegex(ValueError,'outside'):render.render('fig1',link/'must-not-exist',link/'absent-fonts')
            self.assertFalse((ROOT/'must-not-exist').exists())

    def test_missing_fonts_do_not_create_output(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'new'
            with self.assertRaises(FileNotFoundError):render.render('fig1',path,Path(temp)/'missing-fonts')
            self.assertFalse(path.exists())

    def test_publication_never_replaces_existing_data(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);source=root/'source';destination=root/'existing';source.mkdir();destination.mkdir()
            (source/'a').write_text('new');(destination/'a').write_text('old')
            with self.assertRaises(OSError):render.publish_no_replace(source,destination)
            self.assertEqual((destination/'a').read_text(),'old')

    def test_gpfs_fallback_publishes_completion_record_last(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);source=root/'source';source.mkdir();(source/'a').write_text('data');(source/'render.json').write_text('{}')
            links=[];real_link=render.os.link
            def link(a,b):links.append(Path(b).name);real_link(a,b)
            with mock.patch.object(render.ctypes,'CDLL',return_value=object()),mock.patch.object(render.os,'link',side_effect=link):
                render.publish_no_replace(source,root/'new')
            self.assertEqual(links,['a','render.json'])
            self.assertEqual((root/'new/a').read_text(),'data')

    def test_incomplete_gpfs_publication_has_no_success_marker(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);source=root/'source';source.mkdir();(source/'a').write_text('data');(source/'render.json').write_text('{}')
            with mock.patch.object(render.ctypes,'CDLL',return_value=object()),mock.patch.object(render.os,'link',side_effect=OSError('fixture failure')):
                with self.assertRaises(OSError):render.publish_no_replace(source,root/'new')
            self.assertFalse((root/'new/render.json').exists())
            self.assertEqual((source/'a').read_text(),'data')

    def test_approved_fig2_requires_both_saved_distributions(self):
        source=(ROOT/'reproducibility/render.py').read_text()
        self.assertIn("'--scratch-paired='",source)
        self.assertIn("source_data/paired_176_tracks.tsv",source)


if __name__=='__main__':unittest.main()
