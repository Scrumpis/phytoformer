"""Small standard-Enformer fixture: CPU dependency/forward smoke, not manuscript validation."""
import unittest

import torch
from enformer_pytorch import Enformer
from enformer_pytorch.finetune import HeadAdapterWrapper
from zero_shot.run_zero_shot import one_hot_encode


class ModelCPUSmokeTests(unittest.TestCase):
    def test_standard_enformer_forward(self):
        torch.set_num_threads(2)
        torch.manual_seed(0)
        # Reduced capacity keeps PR checks bounded; the public checkpoint uses the full architecture.
        trunk = Enformer.from_hparams(dim=384, depth=1, heads=4, target_length=896,
                                      output_heads={'plant': 176}, use_checkpointing=False)
        model = HeadAdapterWrapper(enformer=trunk, num_tracks=176, post_transformer_embed=False).eval()
        encoded = one_hot_encode('ACGT'*49152).unsqueeze(0)
        self.assertEqual(tuple(encoded.shape), (1, 196608, 4))
        with torch.inference_mode():
            prediction = model(encoded)
        self.assertEqual(tuple(prediction.shape), (1, 896, 176))
        self.assertTrue(bool(torch.isfinite(prediction).all()))
        self.assertTrue(bool((prediction >= 0).all()))


if __name__ == '__main__':
    unittest.main()
