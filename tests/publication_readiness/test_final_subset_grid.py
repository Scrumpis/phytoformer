import json
import re
import shlex
import subprocess
import sys
from pathlib import Path

from reproducibility.protocols.finalize_subset_grid import expected_cells, finalize


ROOT = Path(__file__).resolve().parents[2]
TOP_RUNNER = ROOT / "reproducibility/protocols/launchers/run_subset_grid_lr1e-4_final.sh"
GRID = ROOT / "reproducibility" / "protocols" / "run_subsets_no_overlap_sequential.sh"
TASK = ROOT / "reproducibility" / "protocols" / "run_subset_task.sh"


def write_pairs(path, values):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(f"{key}\t{value}\n" for key, value in values.items()))


def complete_cell(root, spec):
    cell = root / spec["subset_name"] / spec["model_type"]
    attempt = cell / "attempts" / "attempt_1_seed42"
    amp_mode = "fp16" if spec["model_type"] == "finetuned" else "not_applicable"
    write_pairs(cell / "accepted_attempt.tsv", {
        "attempt_number": "1",
        "seed": "42",
        "attempt_dir": str(attempt),
        "classification": "clean_pass",
        "amp_mode": amp_mode,
        "test_used_for_retry_acceptance_or_selection": "false",
    })
    write_pairs(cell / "pilot_or_cell_classification.tsv", {
        "classification": "clean_pass",
        "amp_mode": amp_mode,
        "test_used_for_checkpoint_selection": "false",
    })
    write_pairs(attempt / "evaluate" / "complete.tsv", {
        "status": "complete",
        "final_exit_status": "0",
        "amp_mode": amp_mode,
    })
    train_provenance = {
        "output_root": str(root),
        "learning_rate": "0.0001",
        "gradient_clip_max_norm": "0.2",
        "amp_mode": amp_mode,
    }
    write_pairs(attempt / "train" / "provenance.tsv", train_provenance)
    out = cell / "accepted_plotting_outputs"
    out.mkdir(parents=True, exist_ok=True)
    (out / "per_track_metrics.tsv").write_text("index\tpearson_r\n0\t0.5\n")
    (out / "provenance.json").write_text(json.dumps({
        "final_exit_status": 0,
        "checkpoint_strict_load": {"succeeded": True},
        "evaluation": {
            "test_examples": 46,
            "model_type": spec["model_type"],
            "tracks": spec["subset_size"],
            "mean_pearson": 0.5 + spec["replicate"] / 100,
            "median_pearson": 0.5,
            "mean_spearman": 0.4 + spec["replicate"] / 100,
            "median_spearman": 0.4,
            "finite_pearson_tracks": spec["subset_size"],
            "undefined_pearson_tracks": 0,
            "mean_poisson_nll_full": 1.0,
        },
        "numerical_precision": {
            "evaluation_autocast_dtype": "bfloat16",
            "prediction_tensor_dtype_after_autocast": "float32",
        },
        "activation_contract": {
            "internal_activation": "Softplus",
            "evaluator_side_activation": None,
            "activation_count": 1,
        },
        "dataset": {"selected_targets": {
            "parent_indices_zero_based": list(range(spec["subset_size"])),
            "identifiers": [f"track_{i}" for i in range(spec["subset_size"])],
        }},
    }))


def run_task_plan(tmp_path, task_id, amp_mode=None):
    root = tmp_path / "task_repo"
    (root / "reproducibility" / "protocols").mkdir(parents=True)
    (root / "finetune").mkdir()
    data_root = tmp_path / "data"
    subset_root = tmp_path / "subsets"
    base_model = tmp_path / "base_model"
    (data_root / "tfrecords").mkdir(parents=True)
    subset_root.mkdir()
    base_model.mkdir()
    for path in (
        data_root / "targets.txt",
        data_root / "statistics.json",
        data_root / "sequences.bed",
        base_model / "pytorch_model.bin",
    ):
        path.write_text("fixture\n")
    (subset_root / "tair10_targets_2_rep1.txt").write_text(
        "header\nrow1\nrow2\nrow3\nrow4\n"
    )
    preflight = root / "reproducibility" / "protocols" / "validate_subset_dataset.py"
    preflight.write_text("raise SystemExit(0)\n")
    resolver = root / "reproducibility" / "protocols" / "resolve_target_indices.py"
    resolver.write_text("print('105,70,32,165')\n")
    for name in ("finetune_enformer.py", "eval_enformer.py"):
        (root / "finetune" / name).write_text("raise SystemExit(0)\n")
    (root / "reproducibility" / "protocols" / "evaluate_publication_checkpoint.py").write_text(
        "raise SystemExit(0)\n"
    )
    text = TASK.read_text()
    text = text.replace(
        'DATA_ROOT="/mnt/gs21/scratch/john7932/enformer/athaliana/'
        'preprocess/tair10_targets_no_overlap"',
        f'DATA_ROOT="{data_root}"',
    ).replace(
        'SUBSET_ROOT="/mnt/gs21/scratch/john7932/enformer/athaliana/'
        'evaluation/subsets"',
        f'SUBSET_ROOT="{subset_root}"',
    ).replace(
        'BASE_MODEL="/mnt/home/john7932/.cache/huggingface/hub/'
        'models--EleutherAI--enformer-official-rough/snapshots/'
        'affe5713ae9017460706a44108289b13c5fee16c"',
        f'BASE_MODEL="{base_model}"',
    ).replace(
        'CONDA_PYTHON="/mnt/home/john7932/anaconda3/envs/enformer/bin/python"',
        f'CONDA_PYTHON="{sys.executable}"',
    )
    runner = root / "reproducibility" / "protocols" / "run_subset_task.sh"
    runner.write_text(text)
    runner.chmod(0o755)
    command = [
        str(runner), "--stage", "train", "--task-id", str(task_id), "--dry-run",
        "--output-root", str(tmp_path / "output"),
    ]
    if amp_mode is not None:
        command.extend(["--amp-mode", amp_mode])
    return subprocess.run(command, text=True, capture_output=True)


def make_top_runner_harness(tmp_path, preflight_fail=False):
    root = tmp_path / "repo"
    (root / "reproducibility" / "protocols").mkdir(parents=True)
    output_root = tmp_path / "output"
    for task in range(21):
        sizes = (1, 2, 4, 8, 16, 32, 64)
        size = sizes[(task % 21) // 3]
        replicate = task % 3 + 1
        name = f"tair10_targets_{size}_rep{replicate}"
        fine = output_root / name / "finetuned"
        attempt = fine / "attempts" / "attempt_1_seed42"
        write_pairs(fine / "accepted_attempt.tsv", {
            "attempt_number": "1",
            "seed": "42",
            "attempt_dir": str(attempt),
            "amp_mode": "bf16",
        })
        for path in (
            fine / "pilot_or_cell_classification.tsv",
            attempt / "train" / "provenance.tsv",
            attempt / "evaluate" / "complete.tsv",
            attempt / f"{name}_finetuned.pth.sha256",
            fine / "accepted_plotting_outputs" / "provenance.json",
        ):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("fixture\n")
    text = TOP_RUNNER.read_text().replace(
        "/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/"
        "subset_grid_lr1e-4_final_20260724",
        str(output_root),
    )
    # Only the temporary launcher uses this interpreter; frozen HPC execution stays unchanged.
    text, replacements = re.subn(
        r'^PYTHON="[^"\n]+"$',
        lambda _: 'PYTHON=' + shlex.quote(sys.executable), text, flags=re.MULTILINE,
    )
    assert replacements == 1, "Fixture must replace exactly one launcher interpreter"
    runner = root / "reproducibility" / "protocols" / "launchers" / TOP_RUNNER.name
    runner.parent.mkdir(exist_ok=True)
    runner.write_text(text)
    runner.chmod(0o755)
    task_stub = root / "reproducibility" / "protocols" / "run_subset_task.sh"
    task_stub.write_text(
        "#!/usr/bin/env bash\n"
        "task=''; amp='fp16'; preflight=0\n"
        "while (($#)); do case \"$1\" in\n"
        "  --task-id) task=\"$2\"; shift 2;;\n"
        "  --amp-mode) amp=\"$2\"; shift 2;;\n"
        "  --preflight-only) preflight=1; shift;;\n"
        "  *) shift;; esac; done\n"
        + (
            "if ((preflight)); then echo AssertionError >&2; exit 1; fi\n"
            if preflight_fail else
            "if ((preflight)); then echo 'fixture GPU'; exit 0; fi\n"
        ) +
        "sizes=(1 2 4 8 16 32 64); idx=$((task % 21)); "
        "size=${sizes[$((idx / 3))]}; rep=$((idx % 3 + 1));\n"
        "model=finetuned; ((task >= 21)) && model=linear_probe\n"
        f"cell='{output_root}'/tair10_targets_${{size}}_rep${{rep}}/${{model}}\n"
        "printf 'task_id=%s\\tmodel_type=finetuned\\t"
        f"output_root={output_root}\\tamp_mode=%s\\toutput=x\\t"
        "cell_output=%s\\n' \"$task\" \"$amp\" \"$cell\"\n"
        "printf 'command=python finetune_enformer.py --amp-mode %s\\n' \"$amp\"\n"
    )
    task_stub.chmod(0o755)
    launcher = root / "reproducibility" / "protocols" / "run_subsets_no_overlap_sequential.sh"
    launcher.write_text(
        "#!/usr/bin/env bash\n"
        "printf '%s\\n' \"$*\"\n"
        "exit 0\n"
    )
    launcher.chmod(0o755)
    finalizer = root / "reproducibility" / "protocols" / "finalize_subset_grid.py"
    finalizer.write_text("raise SystemExit(0)\n")
    return runner, output_root


def test_final_user_runner_is_fixed_to_new_root_and_all_42_tasks():
    text = TOP_RUNNER.read_text()
    assert "subset_grid_lr1e-4_final_20260724" in text
    assert "manual_subset_grid_v1" not in text
    assert "for ((task=START; task<=END; task++))" in text
    assert "START=0; END=41" in text
    assert "--finetuned-only" in text
    assert "--linear-probes-only" in text
    assert "--force-rerun" in text
    assert "--force-rerun-linear-probes" in text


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
    assert "--probe-validation-interval 200" in probe_block
    assert "--probe-shuffle-buffer 128" in probe_block
    assert "--probe-train-reverse-complement" in probe_block
    assert "--learning-rate" not in probe_block
    assert "--amp-mode" not in probe_block


def test_default_amp_mode_is_fp16_in_resolved_trainer_command(tmp_path):
    result = run_task_plan(tmp_path, 3)
    assert result.returncode == 0, result.stderr
    assert "amp_mode=fp16" in result.stdout
    assert "--amp-mode fp16" in result.stdout


def test_bf16_and_off_reach_resolved_trainer_command(tmp_path):
    for mode in ("bf16", "off"):
        result = run_task_plan(tmp_path / mode, 3, mode)
        assert result.returncode == 0, result.stderr
        assert f"amp_mode={mode}" in result.stdout
        assert f"--amp-mode {mode}" in result.stdout


def test_invalid_amp_mode_fails_clearly(tmp_path):
    result = run_task_plan(tmp_path, 3, "invalid")
    assert result.returncode == 2
    assert "Invalid AMP mode: invalid" in result.stderr


def test_linear_probe_command_ignores_fine_tune_amp_mode(tmp_path):
    result = run_task_plan(tmp_path, 24, "bf16")
    assert result.returncode == 0, result.stderr
    assert "model_type=linear_probe" in result.stdout
    assert "amp_mode=not_applicable" in result.stdout
    summary = result.stdout.splitlines()[0]
    assert "learning_rate=0.0001" not in summary
    assert "gradient_clip_max_norm=0.2" not in summary
    assert "probe_learning_rate=0.0003" in summary
    assert "probe_weight_decay=0.0001" in summary
    assert "probe_gradient_clip_max_norm=1.0" in summary
    assert "cublas_workspace_config=:4096:8" in summary
    command = result.stdout.split("command=", 1)[1]
    assert "--probe-lr 3e-4" in command
    assert "env CUBLAS_WORKSPACE_CONFIG=:4096:8" in command
    assert command.index("CUBLAS_WORKSPACE_CONFIG=:4096:8") < command.index(
        "eval_enformer.py"
    )
    assert "--amp-mode" not in command


def test_deterministic_probe_preflight_rejects_missing_cublas_environment():
    task = TASK.read_text()
    assert (
        'assert os.environ.get("CUBLAS_WORKSPACE_CONFIG") '
        'in (":4096:8", ":16:8")'
    ) in task
    assert 'cublas_workspace_config\\t%s\\n' in task
    assert '"CUBLAS_WORKSPACE_CONFIG=${CUBLAS_WORKSPACE_CONFIG_VALUE}"' in task


def test_finetune_command_does_not_gain_probe_cublas_environment(tmp_path):
    result = run_task_plan(tmp_path, 3, "bf16")
    assert result.returncode == 0, result.stderr
    command = result.stdout.split("command=", 1)[1]
    assert "CUBLAS_WORKSPACE_CONFIG" not in command
    assert "--amp-mode bf16" in command


def test_bf16_finalization_rejects_fp16_completion(tmp_path):
    root = tmp_path / "grid"
    spec = expected_cells()[3]
    complete_cell(root, spec)
    row = finalize(root, allow_incomplete=True, fine_tune_amp_mode="bf16")[
        "cells"
    ][3]
    assert row["status"] == "invalid"
    assert any("AMP mode mismatch" in error for error in row["errors"])


def test_force_rerun_archives_previous_cell(tmp_path):
    runner, output_root = make_top_runner_harness(tmp_path)
    cell = output_root / "tair10_targets_2_rep1" / "finetuned"
    cell.mkdir(parents=True, exist_ok=True)
    (cell / "preserved.txt").write_text("historical\n")
    result = subprocess.run(
        [str(runner), "--force-rerun", "3", "--amp-mode", "bf16"],
        text=True, capture_output=True,
    )
    assert result.returncode == 0, result.stderr
    archives = list((output_root / "rerun_archive").glob(
        "tair10_targets_2_rep1_finetuned.*"
    ))
    assert len(archives) == 1
    assert (archives[0] / "preserved.txt").read_text() == "historical\n"
    assert not cell.exists()


def test_force_rerun_plan_has_no_filesystem_side_effects(tmp_path):
    runner, output_root = make_top_runner_harness(tmp_path)
    cell = output_root / "tair10_targets_2_rep1" / "finetuned"
    cell.mkdir(parents=True, exist_ok=True)
    preserved = cell / "preserved.txt"
    preserved.write_text("historical\n")
    before = sorted(
        str(path.relative_to(output_root)) for path in output_root.rglob("*")
    )
    result = subprocess.run(
        [str(runner), "--force-rerun", "3", "--amp-mode", "bf16", "--plan"],
        text=True, capture_output=True,
    )
    assert result.returncode == 0, result.stderr
    after = sorted(
        str(path.relative_to(output_root)) for path in output_root.rglob("*")
    )
    assert before == after
    assert preserved.read_text() == "historical\n"
    assert "would_archive=" in result.stdout
    assert "--amp-mode bf16" in result.stdout


def test_forced_probe_plan_requests_future_checkpoint_identity(tmp_path):
    runner, output_root = make_top_runner_harness(tmp_path)
    old_probe = output_root / "tair10_targets_1_rep1" / "linear_probe"
    old_probe.mkdir(parents=True)
    (old_probe / "accepted_attempt.tsv").write_text(
        "attempt_number\t1\nseed\t42\nattempt_dir\t/old/attempt\n"
    )
    result = subprocess.run(
        [str(runner), "--force-rerun-linear-probes", "--plan"],
        text=True, capture_output=True,
    )
    assert result.returncode == 0, result.stderr
    assert "--fresh-linear-probe-plan" in result.stdout
    assert (old_probe / "accepted_attempt.tsv").is_file()


def test_force_rerun_linear_probes_archives_only_probe_cells(tmp_path):
    runner, output_root = make_top_runner_harness(tmp_path)
    fine = output_root / "tair10_targets_1_rep1" / "finetuned"
    probe = output_root / "tair10_targets_1_rep1" / "linear_probe"
    fine.mkdir(parents=True, exist_ok=True)
    probe.mkdir(parents=True)
    (fine / "preserved-finetune.txt").write_text("fine\n")
    (probe / "preserved-probe.txt").write_text("probe\n")
    result = subprocess.run(
        [str(runner), "--force-rerun-linear-probes"],
        text=True, capture_output=True,
    )
    assert result.returncode == 0, result.stderr
    assert (fine / "preserved-finetune.txt").read_text() == "fine\n"
    assert not probe.exists()
    archives = list((output_root / "rerun_archive").glob(
        "tair10_targets_1_rep1_linear_probe.*"
    ))
    assert len(archives) == 1
    assert (archives[0] / "preserved-probe.txt").read_text() == "probe\n"
    assert "planned_task=20" not in result.stdout
    assert "planned_task=21" in result.stdout
    assert "planned_task=41" in result.stdout


def test_forced_probe_runtime_preflight_failure_archives_nothing(tmp_path):
    runner, output_root = make_top_runner_harness(
        tmp_path, preflight_fail=True
    )
    first = output_root / "tair10_targets_1_rep1" / "linear_probe"
    second = output_root / "tair10_targets_1_rep2" / "linear_probe"
    for cell, value in ((first, "first\n"), (second, "second\n")):
        cell.mkdir(parents=True)
        (cell / "accepted_attempt.tsv").write_text(value)
    result = subprocess.run(
        [str(runner), "--force-rerun-linear-probes"],
        text=True, capture_output=True,
    )
    assert result.returncode != 0
    assert "AssertionError" in result.stderr
    assert (first / "accepted_attempt.tsv").read_text() == "first\n"
    assert (second / "accepted_attempt.tsv").read_text() == "second\n"
    assert not (output_root / "rerun_archive").exists()
    assert "expected_task_count" not in result.stdout


def test_forced_probe_rerun_preserves_prior_archive_and_archives_partial_cell(
        tmp_path):
    runner, output_root = make_top_runner_harness(tmp_path)
    archive_root = output_root / "rerun_archive"
    prior = archive_root / (
        "tair10_targets_1_rep1_linear_probe.20260726T125502Z.4038879"
    )
    prior.mkdir(parents=True)
    (prior / "failure.tsv").write_text("historical failure\n")
    current = output_root / "tair10_targets_1_rep1" / "linear_probe"
    current.mkdir(parents=True)
    (current / "failure.tsv").write_text("new partial\n")
    result = subprocess.run(
        [str(runner), "--force-rerun-linear-probes"],
        text=True, capture_output=True,
    )
    assert result.returncode == 0, result.stderr
    assert (prior / "failure.tsv").read_text() == "historical failure\n"
    archives = [
        path for path in archive_root.glob(
            "tair10_targets_1_rep1_linear_probe.*"
        ) if path != prior
    ]
    assert len(archives) == 1
    assert (archives[0] / "failure.tsv").read_text() == "new partial\n"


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


def test_probe_acceptance_precedes_evaluation_and_failure_cannot_fall_back():
    grid = GRID.read_text()
    probe_start = grid.index("if ((task >= 21)); then")
    probe_end = grid.index("\n  else\n  accepted=0", probe_start)
    probe_flow = grid[probe_start:probe_end]
    train = probe_flow.index('run_stage train "${task}" 42 1')
    accept = probe_flow.index('"${cell_dir}/accepted_attempt.tsv"')
    evaluate = grid.index('run_stage evaluate "${task}" "${seed}" "${attempt}"',
                          probe_end)
    assert train < accept
    assert grid.index('"${cell_dir}/accepted_attempt.tsv"', probe_start) < evaluate
    assert "set +e" not in probe_flow
    assert 'run_stage evaluate "${task}" 42 1' not in probe_flow


def test_future_probe_evaluation_plan_ignores_existing_checkpoint_identity():
    task = TASK.read_text()
    grid = GRID.read_text()
    assert '--future-checkpoint' in task
    assert 'run_dir="${cell_dir}/attempts/ACCEPTED_ATTEMPT"' in task
    assert 'checkpoint_sha256="DRY_RUN_CHECKPOINT_SHA256"' in task
    assert 'args+=(--future-checkpoint)' in grid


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
    assert all(row["n_replicate_subsets"] == 3 for row in aggregate)
    assert all(
        row["mean_of_replicate_median_pearson"] == 0.5
        for row in aggregate
    )
    assert all(
        row["mean_of_replicate_median_pearson"] !=
        sum((0.51, 0.52, 0.53)) / 3
        for row in aggregate
    )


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
