import importlib.util
import random
from pathlib import Path

import numpy as np
import pytest


PATH = Path(__file__).parents[2] / "reproducibility/protocols/linear_probe_optimization_study/continuation_120k.py"
SPEC = importlib.util.spec_from_file_location("linear_probe_continuation_120k", PATH)
CONTINUATION = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CONTINUATION)


def test_contract_is_one_lr_validation_only_continuation():
    source = PATH.read_text()
    assert "tfrecords/test-" not in source
    assert "test_paths" not in source
    assert CONTINUATION.LR == 1e-3
    assert CONTINUATION.SOURCE_STEP == 80000
    assert CONTINUATION.MAX_STEPS == 120000
    assert CONTINUATION.VALIDATION_INTERVAL == 500
    assert CONTINUATION.RESUME_INTERVAL == 5000
    wrapper = PATH.with_name("run_continuation_120k.sh").read_text()
    assert "export CUBLAS_WORKSPACE_CONFIG=:4096:8" in wrapper


def test_rng_round_trip_reproduces_all_next_draws():
    torch = pytest.importorskip("torch")
    extension = CONTINUATION.import_extension(Path(__file__).parents[2])
    augmentation = torch.Generator().manual_seed(42)
    random.seed(42)
    np.random.seed(42)
    torch.manual_seed(42)
    state = extension.capture_rng_state(torch, augmentation)
    expected = (random.random(), float(np.random.random()),
                float(torch.rand(())), float(torch.rand((), generator=augmentation)))
    extension.restore_rng_state(torch, augmentation, state)
    observed = (random.random(), float(np.random.random()),
                float(torch.rand(())), float(torch.rand((), generator=augmentation)))
    assert expected == observed


def test_optimizer_and_head_resume_matches_uninterrupted_cpu_step(tmp_path):
    torch = pytest.importorskip("torch")

    def build():
        head = torch.nn.Sequential(torch.nn.Linear(5, 3), torch.nn.Softplus())
        optimizer = torch.optim.AdamW(head.parameters(), lr=1e-3, weight_decay=1e-4)
        return head, optimizer

    def step(head, optimizer, x, y):
        optimizer.zero_grad(set_to_none=True)
        loss = torch.nn.functional.poisson_nll_loss(
            head(x), y, log_input=False, full=True, eps=1e-8, reduction="mean")
        loss.backward()
        torch.nn.utils.clip_grad_norm_(head.parameters(), 1.0,
                                       error_if_nonfinite=True)
        optimizer.step()

    torch.manual_seed(42)
    head_a, optimizer_a = build()
    x1, y1 = torch.randn(2, 4, 5), torch.rand(2, 4, 3)
    x2, y2 = torch.randn(2, 4, 5), torch.rand(2, 4, 3)
    step(head_a, optimizer_a, x1, y1)
    state_path = tmp_path / "state.pt"
    torch.save({"head": head_a.state_dict(), "optimizer": optimizer_a.state_dict()}, state_path)
    head_b, optimizer_b = build()
    restored = torch.load(state_path, map_location="cpu", weights_only=False)
    head_b.load_state_dict(restored["head"], strict=True)
    optimizer_b.load_state_dict(restored["optimizer"])
    step(head_a, optimizer_a, x2, y2)
    step(head_b, optimizer_b, x2, y2)
    for parameter_a, parameter_b in zip(head_a.parameters(), head_b.parameters()):
        assert torch.equal(parameter_a, parameter_b)
    for key in optimizer_a.state_dict()["state"]:
        for name, value_a in optimizer_a.state_dict()["state"][key].items():
            assert torch.equal(value_a, optimizer_b.state_dict()["state"][key][name])


def test_plateau_thresholds_remain_predeclared_and_strict():
    assert CONTINUATION.PLATEAU_IMROVEMENT_LIMIT == 0.001
    assert CONTINUATION.PLATEAU_RANGE_LIMIT == 0.002
