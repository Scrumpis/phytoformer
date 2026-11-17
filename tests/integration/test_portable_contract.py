"""Current source/agent contracts; no historical migration system required."""
from pathlib import Path
import ast
import unittest

ROOT=Path(__file__).resolve().parents[2]


class PortableContractTests(unittest.TestCase):
    def test_five_explicitly_loadable_skills_have_metadata(self):
        files=list((ROOT/'skills').glob('*/SKILL.md'))
        self.assertEqual(len(files),5)
        for path in files:
            front,body=path.read_text().split('---',2)[1:]
            self.assertIn('name: '+path.parent.name,front)
            self.assertIn('description:',front)
            self.assertTrue(body.strip())

    def test_optional_tfrecord_example_has_valid_literal_paths(self):
        path=ROOT/'preprocess/scripts/optional/tfr_peek.py'
        strings=[n.value for n in ast.walk(ast.parse(path.read_text())) if isinstance(n,ast.Constant) and isinstance(n.value,str)]
        self.assertTrue(any(s.endswith('tair10_atac/tfrecords/train-0.tfr') for s in strings))

    def test_current_scientific_invariants_and_regressions_remain_discoverable(self):
        for name in ['test_filter_split_input_overlaps.py','test_zero_shot_boundary_geometry.py','test_merge_terminal_predictions.py','test_publication_evaluator.py','test_linear_probe_selection.py']:
            self.assertTrue((ROOT/'tests/publication_readiness'/name).is_file(),name)
        agents=(ROOT/'AGENTS.md').read_text()
        self.assertIn('reproducibility/manifest.json',agents)
        self.assertNotIn('PUBLICATION_STATUS.md',agents)


if __name__=='__main__':unittest.main()
