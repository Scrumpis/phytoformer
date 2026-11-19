import csv
import importlib.util
import json
from types import SimpleNamespace
from pathlib import Path

import numpy as np
import pytest


ROOT = Path(__file__).resolve().parents[2]
PATH = ROOT / "reproducibility/protocols/linear_probe_converged_final/workflow.py"
SPEC = importlib.util.spec_from_file_location("linear_probe_converged_final", PATH)
WORKFLOW = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(WORKFLOW)


def test_global_protocol_is_frozen_and_validation_selected():
    contract = WORKFLOW.protocol_contract()
    assert WORKFLOW.LR == 1e-3
    assert WORKFLOW.MAX_STEPS == 120000
    assert WORKFLOW.VAL_INTERVAL == 500
    assert contract["precision"] == "FP32"
    assert contract["selection"] == "minimum finite validation Poisson NLL"
    assert "not used until protocol frozen" in contract["test_policy"]


def test_grid_contains_exactly_seven_sizes_times_three_replicates(tmp_path, monkeypatch):
    # Exercise original subset_info against retained frozen definitions, without HPC mounts.
    parent = ROOT / "reproducibility/protocols/preprocessing_ab_20260828/targets_sum_scale1_softclip_atac256_cage64_chip608.txt"
    contract = json.loads((ROOT / "reproducibility/protocols/subset_finetune_frozen_preprocessing/dataset_manifest.json").read_text())
    assert WORKFLOW.sha(parent) == contract["files"]["targets.txt"]
    data = tmp_path / "data"
    data.mkdir()
    (data / "targets.txt").write_bytes(parent.read_bytes())
    monkeypatch.setattr(WORKFLOW, "REPO", ROOT)
    monkeypatch.setattr(WORKFLOW, "DATA", data)
    with parent.open(newline="") as handle:
        parent_rows = list(csv.DictReader(handle, delimiter="\t"))
    assert [int(row["index"]) for row in parent_rows] == list(range(176))
    by_identifier = {row["identifier"]: row for row in parent_rows}
    assert len(WORKFLOW.SUBSETS) == 21
    assert len(set(WORKFLOW.SUBSETS)) == 21
    assert WORKFLOW.SUBSETS == [
        f"tair10_targets_{size}_rep{rep}"
        for size in (1, 2, 4, 8, 16, 32, 64)
        for rep in (1, 2, 3)
    ]
    for name in WORKFLOW.SUBSETS:
        _path, rows, indices, assays = WORKFLOW.subset_info(name)
        per_assay = int(name.split("_")[2])
        assert len(rows) == len(indices) == 2 * per_assay
        assert assays.count("ATAC") == assays.count("CHIP") == per_assay
        # Explicit parent channel labels are independent of subset_info's row-enumeration lookup.
        assert indices == [int(by_identifier[row["identifier"]]["index"]) for row in rows]
        assert len(set(indices)) == len(indices)
        with _path.open(newline="") as handle:
            assert rows == list(csv.DictReader(handle, delimiter="\t"))


def test_rc_tta_bin_orientation_and_channel_selection():
    forward = np.array([[[1.0, 10.0], [2.0, 20.0], [3.0, 30.0]]])
    reverse_prediction_in_rc_orientation = np.array(
        [[[30.0, 300.0], [20.0, 200.0], [10.0, 100.0]]]
    )
    aligned = reverse_prediction_in_rc_orientation[:, ::-1, :]
    averaged = (forward + aligned) / 2
    assert np.array_equal(averaged[0, :, 0], [5.5, 11.0, 16.5])
    full_targets = np.arange(2 * 3 * 5).reshape(2, 3, 5)
    selected = np.array(full_targets[:, :, [4, 1]], copy=True)
    assert selected.shape == (2, 3, 2)
    assert np.array_equal(selected[..., 0], full_targets[..., 4])


def build_head_optimizer(torch, tracks=2):
    torch.manual_seed(42)
    head = torch.nn.Sequential(torch.nn.Linear(5, tracks), torch.nn.Softplus())
    optimizer = torch.optim.AdamW(head.parameters(), lr=WORKFLOW.LR,
                                  weight_decay=WORKFLOW.WD)
    return head, optimizer


def legacy_resume(run, step, best_step, external_matches=True):
    torch = pytest.importorskip("torch")
    head, optimizer = build_head_optimizer(torch)
    best_state = WORKFLOW.clone_state_dict(head.state_dict())
    best_path = run / "best_head.pt"
    torch.save(best_state, best_path)
    best_sha = WORKFLOW.sha(best_path)
    state = {
        "step": step, "head": head.state_dict(),
        "optimizer": optimizer.state_dict(),
        "augmentation": torch.Generator().manual_seed(42).get_state(),
        "epoch": 1, "cursor": 2, "ema": 3.0, "best": 2.0,
        "best_step": best_step, "best_sha": best_sha,
        "trace": [{"optimizer_step": step,
                   "validation_poisson_nll": 2.0,
                   "train_loss_ema": 3.0}],
    }
    checkpoint = run / f"resume_step_{step:06d}.pt"
    torch.save(state, checkpoint)
    if not external_matches:
        with torch.no_grad():
            head[0].weight.add_(1)
        torch.save(head.state_dict(), best_path)
    return checkpoint


def v2_resume(run, step=5000):
    torch = pytest.importorskip("torch")
    head, optimizer = build_head_optimizer(torch)
    best_state = WORKFLOW.clone_state_dict(head.state_dict())
    torch.save(best_state, run / "best_head.pt")
    WORKFLOW.save_resume(
        run, step, head, optimizer, torch.Generator().manual_seed(42),
        1, 2, 3.0, 2.0, step, best_state,
        [{"optimizer_step": step, "validation_poisson_nll": 2.0,
          "train_loss_ema": 3.0}],
        "synthetic", 2, torch,
    )
    return run / f"resume_step_{step:06d}.pt"


def completed_run(run, name="synthetic", tracks=2):
    run.mkdir(parents=True)
    (run / "best_head.pt").write_bytes(b"immutable-best")
    rows = [
        {"optimizer_step": step,
         "validation_poisson_nll": 10.0 - step / 1_000_000,
         "train_loss_ema": 1.0}
        for step in range(0, WORKFLOW.MAX_STEPS + 1, WORKFLOW.VAL_INTERVAL)
    ]
    WORKFLOW.write_tsv(run / "validation_trajectory.tsv", rows)
    record = {
        "subset": name, "dataset_id": WORKFLOW.DATASET_ID, "tracks": tracks,
        "lr": WORKFLOW.LR, "maximum_steps": WORKFLOW.MAX_STEPS,
        "test_used": False, "best_step": WORKFLOW.MAX_STEPS,
        "best_validation_nll": rows[-1]["validation_poisson_nll"],
        "best_head_sha256": WORKFLOW.sha(run / "best_head.pt"),
    }
    WORKFLOW.atomic_json(run / "training_completion.json", record)


def test_clean_completed_run_is_strictly_skipped_even_with_temp_file(tmp_path):
    torch = pytest.importorskip("torch")
    run = tmp_path / "seed42"
    completed_run(run)
    (run / "resume_step_120000.pt.tmp.killed").write_bytes(b"partial")
    state = WORKFLOW.classify_run(run, "synthetic", 2, torch)
    assert state["category"] == "COMPLETE"


def test_normal_partial_with_valid_legacy_resume_is_resumed(tmp_path):
    torch = pytest.importorskip("torch")
    run = tmp_path / "seed42"
    run.mkdir()
    legacy_resume(run, 5000, 5000, external_matches=True)
    state = WORKFLOW.classify_run(run, "synthetic", 2, torch)
    assert state["category"] == "RESUMABLE"
    assert state["step"] == 5000


def test_legacy_newer_best_mismatch_falls_back_to_replayable_checkpoint(tmp_path):
    torch = pytest.importorskip("torch")
    run = tmp_path / "seed42"
    run.mkdir()
    legacy_resume(run, 55000, 55000, external_matches=True)
    preserved_best = WORKFLOW.sha(run / "best_head.pt")
    head, optimizer = build_head_optimizer(torch)
    newer = {
        "step": 60000, "head": head.state_dict(),
        "optimizer": optimizer.state_dict(),
        "augmentation": torch.Generator().manual_seed(42).get_state(),
        "epoch": 2, "cursor": 3, "ema": 2.0, "best": 1.9,
        "best_step": 59000, "best_sha": "0" * 64,
        "trace": [{"optimizer_step": 60000,
                   "validation_poisson_nll": 1.91,
                   "train_loss_ema": 2.0}],
    }
    torch.save(newer, run / "resume_step_060000.pt")
    assert WORKFLOW.sha(run / "best_head.pt") == preserved_best
    state = WORKFLOW.classify_run(run, "synthetic", 2, torch)
    assert state["category"] == "RESUMABLE"
    assert state["step"] == 55000
    assert any("resume_step_060000.pt" in item for item in state["diagnostics"])


def test_kill_before_best_update_uses_self_contained_resume(tmp_path):
    torch = pytest.importorskip("torch")
    run = tmp_path / "seed42"
    run.mkdir()
    v2_resume(run)
    state = WORKFLOW.classify_run(run, "synthetic", 2, torch)
    assert state["category"] == "RESUMABLE"


def test_kill_after_best_update_before_periodic_save_is_recoverable(tmp_path):
    torch = pytest.importorskip("torch")
    run = tmp_path / "seed42"
    run.mkdir()
    v2_resume(run)
    (run / "best_head.pt").write_bytes(b"newer-external-best")
    state = WORKFLOW.classify_run(run, "synthetic", 2, torch)
    assert state["category"] == "RESUMABLE"
    assert "self-contained" in state["reason"]


def test_kill_during_checkpoint_write_ignores_temp_and_uses_previous(tmp_path):
    torch = pytest.importorskip("torch")
    run = tmp_path / "seed42"
    run.mkdir()
    v2_resume(run, 5000)
    (run / "resume_step_010000.pt.tmp.killed").write_bytes(b"truncated")
    state = WORKFLOW.classify_run(run, "synthetic", 2, torch)
    assert state["category"] == "RESUMABLE"
    assert state["step"] == 5000


def test_resume_checkpoint_hash_mismatch_is_unsafe(tmp_path):
    torch = pytest.importorskip("torch")
    run = tmp_path / "seed42"
    run.mkdir()
    checkpoint = v2_resume(run)
    checkpoint.write_bytes(b"corrupt")
    state = WORKFLOW.classify_run(run, "synthetic", 2, torch)
    assert state["category"] == "UNSAFE"


def test_best_head_mismatch_is_recovered_from_embedded_state(tmp_path):
    torch = pytest.importorskip("torch")
    run = tmp_path / "seed42"
    run.mkdir()
    v2_resume(run)
    (run / "best_head.pt").write_bytes(b"uncommitted-newer-best")
    state = WORKFLOW.classify_run(run, "synthetic", 2, torch)
    recovered = state["state"]["_best_head_state"]
    assert state["category"] == "RESUMABLE"
    assert recovered


def test_invalid_completion_is_not_treated_as_complete(tmp_path):
    torch = pytest.importorskip("torch")
    run = tmp_path / "seed42"
    completed_run(run)
    record = json.loads((run / "training_completion.json").read_text())
    record["dataset_id"] = "wrong"
    WORKFLOW.atomic_json(run / "training_completion.json", record)
    assert WORKFLOW.classify_run(run, "synthetic", 2, torch)["category"] != "COMPLETE"


def test_unsafe_attempt_is_atomically_quarantined(tmp_path):
    run = tmp_path / "runs/synthetic/seed42"
    run.mkdir(parents=True)
    (run / "corrupt.pt").write_bytes(b"bad")
    args = SimpleNamespace(output=tmp_path)
    destination = WORKFLOW.quarantine_run(args, run, "synthetic", "unit-test corruption")
    assert not run.exists()
    assert (destination / "corrupt.pt").is_file()
    assert (destination / "quarantine_reason.json").is_file()


def test_restarted_initialization_matches_fresh_canonical_initialization():
    torch = pytest.importorskip("torch")
    WORKFLOW.configure(torch)
    first = torch.nn.Linear(5, 2).state_dict()
    WORKFLOW.configure(torch)
    restarted = torch.nn.Linear(5, 2).state_dict()
    assert all(torch.equal(first[key], restarted[key]) for key in first)


def test_self_contained_resume_preserves_best_and_current_states(tmp_path):
    torch = pytest.importorskip("torch")
    run = tmp_path / "seed42"
    run.mkdir()
    checkpoint = v2_resume(run)
    saved = torch.load(checkpoint, map_location="cpu", weights_only=False)
    state = WORKFLOW.classify_run(run, "synthetic", 2, torch)["state"]
    for key in saved["head"]:
        assert torch.equal(saved["head"][key], state["head"][key])
        assert torch.equal(saved["best_head_state"][key],
                           state["_best_head_state"][key])


def test_stop_resume_is_bit_equivalent_to_uninterrupted_training(tmp_path):
    torch = pytest.importorskip("torch")
    features = torch.arange(100, dtype=torch.float32).reshape(10, 2, 5) / 100
    targets = torch.arange(60, dtype=torch.float32).reshape(10, 2, 3) / 60

    def build():
        torch.manual_seed(42)
        head = torch.nn.Sequential(torch.nn.Linear(5, 3), torch.nn.Softplus())
        optimizer = torch.optim.AdamW(head.parameters(), lr=WORKFLOW.LR,
                                      weight_decay=WORKFLOW.WD)
        augmentation = torch.Generator().manual_seed(42)
        return head, optimizer, augmentation

    def advance(head, optimizer, augmentation, start, stop):
        for step in range(start, stop):
            flip = bool(torch.rand(1, generator=augmentation).item() < 0.5)
            x, y = features[step:step+1], targets[step:step+1]
            if flip:
                x, y = x.flip(1), y.flip(1)
            optimizer.zero_grad(set_to_none=True)
            loss = torch.nn.functional.poisson_nll_loss(
                head(x), y, log_input=False, full=True, eps=1e-8,
                reduction="mean")
            loss.backward()
            torch.nn.utils.clip_grad_norm_(head.parameters(), 1.0)
            optimizer.step()

    full_head, full_optimizer, full_aug = build()
    advance(full_head, full_optimizer, full_aug, 0, 10)

    part_head, part_optimizer, part_aug = build()
    advance(part_head, part_optimizer, part_aug, 0, 5)
    run = tmp_path / "seed42"
    run.mkdir()
    best = WORKFLOW.clone_state_dict(part_head.state_dict())
    torch.save(best, run / "best_head.pt")
    WORKFLOW.save_resume(
        run, 5000, part_head, part_optimizer, part_aug, 1, 2, 1.0,
        2.0, 5000, best,
        [{"optimizer_step": 5000, "validation_poisson_nll": 2.0,
          "train_loss_ema": 1.0}],
        "synthetic", 3, torch,
    )
    state = WORKFLOW.classify_run(run, "synthetic", 3, torch)["state"]
    resumed_head, resumed_optimizer, resumed_aug = build()
    resumed_head.load_state_dict(state["head"])
    resumed_optimizer.load_state_dict(state["optimizer"])
    WORKFLOW.restore_rng(torch, resumed_aug, state["rng"])
    advance(resumed_head, resumed_optimizer, resumed_aug, 5, 10)
    for uninterrupted, resumed in zip(full_head.parameters(), resumed_head.parameters()):
        assert torch.equal(uninterrupted, resumed)
