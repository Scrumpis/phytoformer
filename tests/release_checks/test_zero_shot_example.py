"""Protect public example inputs and verified download failure boundaries without model downloads."""
import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location('zero_shot_example', ROOT/'examples/zero_shot/example.py')
EXAMPLE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(EXAMPLE)


class ExampleTests(unittest.TestCase):
    def test_reference_sequence_and_upstream_channel_order(self):
        lines = (ROOT/'examples/zero_shot/sequence.fa').read_text().splitlines()
        self.assertEqual(lines[0], '>TAIR10_Chr1_27989760_28186368')
        sequence = ''.join(lines[1:])
        self.assertEqual(len(sequence), 196608)
        self.assertEqual(hashlib.sha256(sequence.encode()).hexdigest(),
                         'f530667de2e8a8ff5a579c8aeadfc1dd26e5f0718e2b4c23639e5a8b947b1c70')
        import csv
        with (ROOT/'examples/zero_shot/targets.tsv').open() as f:
            rows = list(csv.DictReader(f, delimiter='\t'))
        with (ROOT/'preprocess/targets_human.txt').open() as f:
            upstream = list(csv.DictReader(f, delimiter='\t'))
        self.assertEqual([r['identifier'] for r in rows], [r['identifier'] for r in upstream[:2]])

    def test_corrupt_existing_model_fails_before_network_or_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)/'config.json'
            target.write_bytes(b'corrupt')
            with mock.patch.object(EXAMPLE.urllib.request, 'urlopen') as network:
                with self.assertRaisesRegex(ValueError, 'refusing overwrite'):
                    EXAMPLE.download(directory)
                network.assert_not_called()
            self.assertEqual(target.read_bytes(), b'corrupt')


if __name__ == '__main__': unittest.main()
