import ast
import inspect
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
PROMOTED = [
    ROOT / "finetune/scripts/eval_enformer_v6.py",
    ROOT / "finetune/scripts/eval_enformer_v6_masked.py",
    ROOT / "finetune/scripts/finetune_enformer_v25.py",
    ROOT / "zero_shot/run_zero_shot.py",
    ROOT / "zero_shot/eval_zero_shot_tfr.py",
    ROOT / "zero_shot/eval_zero_shot_tfr_v2.py",
]


class ActivationContractTest(unittest.TestCase):
    def test_promoted_scripts_parse(self):
        for path in PROMOTED:
            with self.subTest(path=path):
                ast.parse(path.read_text(), filename=str(path))

    def test_no_caller_reapplies_softplus(self):
        for path in PROMOTED:
            tree = ast.parse(path.read_text())
            calls = [
                node for node in ast.walk(tree) if isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute) and node.func.attr == "softplus"
            ]
            self.assertEqual(calls, [], f"caller-side Softplus remains in {path}")

    def test_every_promoted_wrapper_has_explicit_softplus(self):
        for path in PROMOTED:
            tree = ast.parse(path.read_text())
            wrappers = [
                node for node in ast.walk(tree) if isinstance(node, ast.Call)
                and ((isinstance(node.func, ast.Name) and node.func.id == "HeadAdapterWrapper")
                     or (isinstance(node.func, ast.Attribute) and node.func.attr == "HeadAdapterWrapper"))
            ]
            for call in wrappers:
                with self.subTest(path=path, line=call.lineno):
                    keywords = {kw.arg: kw.value for kw in call.keywords}
                    self.assertIn("output_activation", keywords)
                    value = keywords["output_activation"]
                    self.assertIsInstance(value, ast.Call)
                    self.assertIsInstance(value.func, ast.Attribute)
                    self.assertEqual(value.func.attr, "Softplus")

    def test_training_loss_consumes_wrapper_output_directly(self):
        source = (ROOT / "finetune/scripts/finetune_enformer_v25.py").read_text()
        self.assertIn("pred = model(seq)", source)
        self.assertIn("loss = poisson(pred.float().clamp_min(1e-8), target.float())", source)

    def test_installed_wrapper_default_is_softplus(self):
        try:
            from enformer_pytorch.finetune import HeadAdapterWrapper
        except (ImportError, OSError) as exc:
            self.skipTest(f"enformer_pytorch runtime unavailable: {exc}")
        default = inspect.signature(HeadAdapterWrapper.__init__).parameters["output_activation"].default
        self.assertEqual(default.__class__.__name__, "Softplus")
        source = inspect.getsource(HeadAdapterWrapper)
        self.assertIn("output_activation", source)
        self.assertIn("self.to_tracks", source)


if __name__ == "__main__":
    unittest.main()
