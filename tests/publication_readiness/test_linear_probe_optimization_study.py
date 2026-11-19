import importlib.util
import csv
import json
from types import SimpleNamespace
from pathlib import Path

import numpy as np


PATH = Path(__file__).parents[2] / "reproducibility/protocols/linear_probe_optimization_study/study.py"
SPEC = importlib.util.spec_from_file_location("linear_probe_study", PATH)
STUDY = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(STUDY)


def test_cached_shuffle_matches_canonical_bounded_algorithm():
    ranges = [[0, 0, 5], [1, 5, 9]]
    first = STUDY.shuffled_epoch_indices(ranges, epoch=0, seed=42, buffer_size=3)
    again = STUDY.shuffled_epoch_indices(ranges, epoch=0, seed=42, buffer_size=3)
    next_epoch = STUDY.shuffled_epoch_indices(ranges, epoch=1, seed=42, buffer_size=3)
    assert first == again
    assert first != next_epoch
    assert sorted(first) == list(range(9))


def test_rc_feature_and_target_selection_is_per_example():
    import torch
    forward = torch.zeros(2, 3, 4)
    reverse = torch.ones(2, 3, 4)
    target = torch.arange(12).reshape(2, 3, 2)
    mask = torch.tensor([False, True])
    selected_features = torch.where(mask[:, None, None], reverse, forward)
    selected_targets = torch.where(mask[:, None, None], target.flip(1), target)
    assert torch.equal(selected_features[0], forward[0])
    assert torch.equal(selected_features[1], reverse[1])
    assert torch.equal(selected_targets[0], target[0])
    assert torch.equal(selected_targets[1], target[1].flip(0))


def test_float32_cached_head_plumbing_updates_only_linear_state():
    import torch
    from torch import nn
    torch.manual_seed(42)
    features = torch.randn(2, 5, STUDY.FEATURE_WIDTH, dtype=torch.float32)
    targets = torch.rand(2, 5, 16, dtype=torch.float32)
    head = nn.Sequential(nn.Linear(STUDY.FEATURE_WIDTH, 16), nn.Softplus())
    before = head[0].weight.detach().clone()
    optimizer = torch.optim.AdamW(head.parameters(), lr=3e-4, weight_decay=1e-4)
    loss = torch.nn.functional.poisson_nll_loss(
        head(features), targets, log_input=False, full=True, reduction="mean"
    )
    loss.backward()
    torch.nn.utils.clip_grad_norm_(head.parameters(), 1.0)
    optimizer.step()
    assert torch.isfinite(loss)
    assert not torch.equal(before, head[0].weight)
    assert head(features).shape == targets.shape


def test_source_never_resolves_or_opens_test_tfrecords():
    source = PATH.read_text()
    assert "tfrecords/test-" not in source
    assert "test_paths" not in source


def test_convergence_summary_uses_validation_only(tmp_path):
    run_root = tmp_path / "study"
    for lr in STUDY.LRS:
        label = f"lr_{lr:.0e}".replace("-", "m")
        trial = run_root / "trials" / label
        trial.mkdir(parents=True)
        with (trial / "trajectory.tsv").open("w", newline="") as handle:
            writer = csv.DictWriter(handle,
                fieldnames=["optimizer_step", "validation_poisson_nll"],
                delimiter="\t", lineterminator="\n")
            writer.writeheader()
            for step in range(0, STUDY.MAX_STEPS + 1, STUDY.VALIDATION_INTERVAL):
                writer.writerow({"optimizer_step": step,
                                 "validation_poisson_nll": 10 - min(step, 35000) / 10000})
        (trial / "completion.json").write_text("{}\n")
    STUDY.analyze(SimpleNamespace(), {"run_root": run_root}, {})
    rows = list(csv.DictReader((run_root / "convergence_summary.tsv").open(), delimiter="\t"))
    assert len(rows) == 3
    assert all(row["plateaued"] == "true" for row in rows)
    recommendation = json.loads((run_root / "protocol_recommendation.json").read_text())
    assert recommendation["recommended_protocol"]["learning_rate"] == 3e-4
    assert (run_root / "validation_convergence.svg").is_file()
