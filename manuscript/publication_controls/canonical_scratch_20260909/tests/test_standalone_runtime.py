"""Native-SIF tests using only stdlib unittest; no host pytest dependency."""
import copy
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import control

class StandaloneRuntime(unittest.TestCase):
    def test_native_tfr_decode_and_augmentation_match_preserved_class(self):
        import ast
        import random
        import numpy as np
        import torch
        from tfrecord.torch.dataset import TFRecordDataset
        torch.set_num_threads(2)
        for split in ('train','valid'):
            outputs=[]
            for source in ('baseline/finetune_enformer.py','trainer.py'):
                tree=ast.parse((control.ROOT/source).read_text())
                cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='EnformerTFRecordDataset')
                namespace=dict(torch=torch,np=np,random=random,num_tracks=176,
                    IterableDataset=torch.utils.data.IterableDataset,TFRecordTorchDataset=TFRecordDataset)
                exec(compile(ast.Module(body=[cls],type_ignores=[]),'preserved_dataset_class','exec'),namespace)
                random.seed(42)
                ds=namespace['EnformerTFRecordDataset'](str(control.DATA/f'tfrecords/{split}-0.tfr'),
                    {'sequence':'byte','target':'byte'},reverse_complement=split=='train',jitter_bp=3 if split=='train' else 0)
                seq,target=next(iter(ds))
                self.assertEqual(tuple(seq.shape),(196608,4));self.assertEqual(tuple(target.shape),(896,176))
                self.assertTrue(torch.isfinite(target).all());outputs.append((seq,target))
            self.assertTrue(all(torch.equal(a,b) for a,b in zip(*outputs)))

    def test_subprocesses_keep_active_native_interpreter(self):
        import launch
        self.assertEqual(control.PYTHON,sys.executable)
        for c in ('A','B'):
            cmd=launch.training_command(c)
            self.assertEqual(cmd[0],sys.executable)
            self.assertFalse(any('anaconda' in arg for arg in cmd))
            self.assertFalse(any('test-' in arg for arg in cmd))

    def test_installed_package_resource_is_not_host_conda(self):
        p=control.package_file('enformer_pytorch/precomputed/tf_gammas.pt')
        self.assertTrue(p.is_file());self.assertNotIn('anaconda',str(p))
        self.assertEqual(control.sha(p),'595eb2f3b4aca209b98af6eb22e12ba41ca950c997547abcc7e2c93274034308')

    def test_native_profile_requires_correct_image(self):
        env=json.loads((control.ROOT/'environment_lock.json').read_text())
        env['native_sif']['image_sha256']='bad'
        with self.assertRaisesRegex(ValueError,'SIF image'):
            control.verify_environment(env)

    def test_different_python_patch_is_not_blanket_allowed(self):
        env=json.loads((control.ROOT/'environment_lock.json').read_text())
        with patch.object(control.sys,'version_info',(3,10,99)):
            with self.assertRaisesRegex(ValueError,'Python'):
                control.verify_environment(env)

    def test_package_drift_is_rejected(self):
        env=json.loads((control.ROOT/'environment_lock.json').read_text())
        env['packages']['torch']='99.0'
        with self.assertRaisesRegex(ValueError,'package'):
            control.verify_environment(env)

if __name__=='__main__':unittest.main()
