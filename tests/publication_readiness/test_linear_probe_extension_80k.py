import importlib.util
from pathlib import Path

import numpy as np
import pytest


PATH = Path(__file__).parents[2] / "reproducibility/protocols/linear_probe_optimization_study/extension_80k.py"
SPEC = importlib.util.spec_from_file_location("linear_probe_extension_80k", PATH)
EXTENSION = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(EXTENSION)


def test_extension_contract_excludes_test_and_extra_learning_rates():
    source = PATH.read_text()
    assert "tfrecords/test-" not in source
    assert "test_paths" not in source
    assert EXTENSION.LRS == (3e-4, 1e-3)
    assert EXTENSION.MAX_STEPS == 80000
    assert EXTENSION.VALIDATION_INTERVAL == 500
    assert EXTENSION.RESUME_INTERVAL == 5000
    wrapper = PATH.with_name("run_extension_80k.sh").read_text()
    assert "export CUBLAS_WORKSPACE_CONFIG=:4096:8" in wrapper


def test_readonly_minibatch_copy_preserves_values_and_is_writable():
    source = np.arange(24, dtype=np.float32).reshape(2, 3, 4)
    source.setflags(write=False)
    copied = np.array(source[:1], copy=True)
    assert copied.flags.writeable
    assert np.array_equal(copied, source[:1])


def test_resume_state_matches_uninterrupted_training(tmp_path):
    torch = pytest.importorskip("torch")
    from torch import nn

    def build():
        torch.manual_seed(42)
        model = nn.Linear(3, 2)
        optimizer = torch.optim.AdamW(model.parameters(), lr=3e-4,
                                      weight_decay=1e-4)
        augmentation = torch.Generator().manual_seed(42)
        return model, optimizer, augmentation

    features = torch.arange(60, dtype=torch.float32).reshape(10, 2, 3) / 60
    targets = torch.arange(40, dtype=torch.float32).reshape(10, 2, 2) / 40

    def advance(model, optimizer, augmentation, start, stop):
        for step in range(start, stop):
            index = step % len(features)
            flip = bool(torch.rand(1, generator=augmentation).item() < 0.5)
            x = features[index:index+1]
            y = targets[index:index+1]
            if flip:
                x = x.flip(1)
                y = y.flip(1)
            optimizer.zero_grad(set_to_none=True)
            loss = torch.nn.functional.mse_loss(model(x), y)
            loss.backward()
            optimizer.step()

    full_model, full_optimizer, full_aug = build()
    advance(full_model, full_optimizer, full_aug, 0, 12)

    part_model, part_optimizer, part_aug = build()
    advance(part_model, part_optimizer, part_aug, 0, 6)
    state_path = tmp_path / "state.pt"
    torch.save({"head": part_model.state_dict(),
                "optimizer": part_optimizer.state_dict(),
                "rng": EXTENSION.capture_rng_state(torch, part_aug)}, state_path)

    resumed_model, resumed_optimizer, resumed_aug = build()
    state = torch.load(state_path, weights_only=False)
    resumed_model.load_state_dict(state["head"])
    resumed_optimizer.load_state_dict(state["optimizer"])
    EXTENSION.restore_rng_state(torch, resumed_aug, state["rng"])
    advance(resumed_model, resumed_optimizer, resumed_aug, 6, 12)

    for uninterrupted, resumed in zip(full_model.parameters(), resumed_model.parameters()):
        assert torch.equal(uninterrupted, resumed)
    assert full_optimizer.state_dict()["state"].keys() == resumed_optimizer.state_dict()["state"].keys()


def test_reproduction_comparison_detects_mismatch(tmp_path):
    original = tmp_path / "original.tsv"
    rows = [{"optimizer_step": step, "validation_poisson_nll": 10 - step / 100000}
            for step in EXTENSION.REPRODUCE_STEPS]
    EXTENSION.atomic_tsv(original, rows)
    context = {"original_trajectories": {3e-4: original}}
    exact = EXTENSION.reproduce_40k(context, 3e-4, rows)
    assert all(row["within_tolerance"] == "true" for row in exact)
    changed = [dict(row) for row in rows]
    changed[-1]["validation_poisson_nll"] += 0.01
    compared = EXTENSION.reproduce_40k(context, 3e-4, changed)
    assert compared[-1]["within_tolerance"] == "false"
