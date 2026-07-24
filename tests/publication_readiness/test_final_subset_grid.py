import json
from pathlib import Path

from revalidation.finalize_subset_grid import expected_cells, finalize


ROOT = Path(__file__).resolve().parents[2]
TOP_RUNNER = ROOT / "run_subset_grid_lr1e-4_final.sh"
GRID = ROOT / "revalidation" / "run_subsets_no_overlap_sequential.sh"
TASK = ROOT / "revalidation" / "run_subset_task.sh"


def write_pairs(path, values):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(f"{key}\t{value}\n" for key, value in values.items()))


def complete_cell(root, spec):
    cell = root / spec["subset_name"] / spec["model_type"]
    attempt = cell / "attempts" / "attempt_1_seed42"
    write_pairs(cell / "accepted_attempt.tsv", {
        "attempt_number": "1",
        "seed": "42",
        "attempt_dir": str(attempt),
        "classification": "clean_pass",
        "test_used_for_retry_acceptance_or_selection": "false",
    })
    write_pairs(cell / "pilot_or_cell_classification.tsv", {
        "classification": "clean_pass",
        "test_used_for_checkpoint_selection": "false",
    })
    write_pairs(attempt / "evaluate" / "complete.tsv", {
        "status": "complete",
        "final_exit_status": "0",
    })
    train_provenance = {
        "output_root": str(root),
        "learning_rate": "0.0001",
        "gradient_clip_max_norm": "0.2",
    }
    write_pairs(attempt / "train" / "provenance.tsv", train_provenance)
    out = cell / "accepted_plotting_outputs"
    out.mkdir(parents=True, exist_ok=True)
    (out / "per_track_metrics.tsv").write_text("index\tpearson_r\n0\t0.5\n")
    (out / "provenance.json").write_text(json.dumps({
        "final_exit_status": 0,
        "checkpoint_strict_load": {"succeeded": True},
        "evaluation": {
            "model_type": spec["model_type"],
            "tracks": spec["subset_size"],
            "mean_pearson": 0.5 + spec["replicate"] / 100,
            "median_pearson": 0.5,
            "mean_spearman": 0.4 + spec["replicate"] / 100,
            "median_spearman": 0.4,
        },
        "dataset": {"selected_targets": {
            "parent_indices_zero_based": list(range(spec["subset_size"])),
            "identifiers": [f"track_{i}" for i in range(spec["subset_size"])],
        }},
    }))


def test_final_user_runner_is_fixed_to_new_root_and_all_42_tasks():
    text = TOP_RUNNER.read_text()
    assert "subset_grid_lr1e-4_final_20260724" in text
    assert "manual_subset_grid_v1" not in text
    assert "for ((task=START; task<=END; task++))" in text
    assert "START=0; END=41" in text
    assert "--finetuned-only" in text
    assert "--linear-probes-only" in text
    assert "--force-rerun" in text


def test_finetunes_are_fixed_lr_and_probe_command_is_unchanged():
    grid = GRID.read_text()
    task = TASK.read_text()
    assert 'FINETUNE_LEARNING_RATE="0.0001"' in grid
    assert 'LEARNING_RATE="0.0001"' in task
    fine_block = task[task.index('model_type}" == "finetuned"'):
                      task.index('elif [[ "${STAGE}" == "train" ]]')]
    probe_block = task[task.index('elif [[ "${STAGE}" == "train" ]]'):
                       task.index("else\n  if ((DRY_RUN))")]
    assert "--learning-rate" in fine_block
    assert "--gradient-clip-max-norm" in fine_block
    assert "--probe-lr 3e-4" in probe_block
    assert "--learning-rate" not in probe_block


def test_resume_archives_partial_work_and_skip_requires_validated_markers():
    grid = GRID.read_text()
    task = TASK.read_text()
    assert "archive_incomplete_attempt" in grid
    assert "interrupted_attempts" in grid
    assert "prepare_evaluation_resume" in grid
    assert "interrupted_evaluations" in grid
    assert "Verified completed task; skipping" in task
    assert "sha256sum --check --status" in task
    assert "grep -qx $'status\\tcomplete'" in task
    assert "grep -qx $'final_exit_status\\t0'" in task
    assert '[[ -s "${eval_dir}/summary.json"' in task
    assert '&& -s "${eval_dir}/provenance.json"' in task


def test_complete_grid_writes_both_model_types_and_ignores_sibling_root(tmp_path):
    final_root = tmp_path / "subset_grid_lr1e-4_final_20260724"
    old_root = tmp_path / "manual_subset_grid_v1"
    (old_root / "misleading" / "accepted_plotting_outputs").mkdir(parents=True)
    for spec in expected_cells():
        complete_cell(final_root, spec)
    manifest = finalize(final_root, allow_incomplete=False)
    assert manifest["expected_task_count"] == 42
    assert manifest["complete_task_count"] == 42
    assert manifest["fine_tuned_complete"] == 21
    assert manifest["linear_probe_complete"] == 21
    aggregate = json.loads(
        (final_root / "final_plotting_tables" /
         "subset_aggregate_metrics.json").read_text()
    )
    assert len(aggregate) == 14
    assert {row["model_type"] for row in aggregate} == {
        "finetuned", "linear_probe"
    }
    assert all(str(old_root) not in json.dumps(row) for row in aggregate)


def test_partial_grid_gets_manifest_but_no_aggregate(tmp_path):
    final_root = tmp_path / "subset_grid_lr1e-4_final_20260724"
    complete_cell(final_root, expected_cells()[0])
    tables = final_root / "final_plotting_tables"
    tables.mkdir(parents=True)
    (tables / "subset_aggregate_metrics.tsv").write_text("stale\n")
    manifest = finalize(final_root, allow_incomplete=True)
    assert manifest["complete_task_count"] == 1
    assert not manifest["all_tasks_complete"]
    assert (tables / "completion_manifest.tsv").is_file()
    assert not (tables / "subset_aggregate_metrics.tsv").exists()
