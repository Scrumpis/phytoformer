import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
GRID = ROOT / "reproducibility" / "protocols" / "run_subsets_no_overlap_sequential.sh"


def write_pairs(path, pairs):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(f"{key}\t{value}\n" for key, value in pairs))


def task_identity(task):
    sizes = (1, 2, 4, 8, 16, 32, 64)
    cell = task % 21
    name = f"tair10_targets_{sizes[cell // 3]}_rep{cell % 3 + 1}"
    return name, "finetuned" if task < 21 else "linear_probe"


def accepted_cell(output_root, task, *, seed=57, attempt_number=2,
                  valid=True, classification="clean_pass"):
    name, model_type = task_identity(task)
    cell = output_root / name / model_type
    attempt = cell / "attempts" / f"attempt_{attempt_number}_seed{seed}"
    checkpoint = attempt / f"{name}_{model_type}.pth"
    checkpoint.parent.mkdir(parents=True)
    checkpoint.write_bytes(f"checkpoint-{task}\n".encode())
    digest = hashlib.sha256(checkpoint.read_bytes()).hexdigest()
    checkpoint.with_suffix(".pth.sha256").write_text(
        f"{digest}  {checkpoint}\n"
    )
    amp = "bf16" if model_type == "finetuned" else "not_applicable"
    write_pairs(cell / "accepted_attempt.tsv", [
        ("attempt_number", attempt_number),
        ("seed", seed),
        ("attempt_dir", attempt),
        ("classification", classification),
        ("amp_mode", amp),
        ("test_used_for_retry_acceptance_or_selection", "false"),
    ])
    marker_name = (
        "recovered_from_nonfinite.tsv"
        if classification == "recovered_pass" else "complete.tsv"
    )
    write_pairs(attempt / "train" / marker_name, [
        ("status", "complete"),
        ("final_exit_status", "20" if classification == "recovered_pass" else "0"),
        ("amp_mode", amp),
    ])
    write_pairs(attempt / "train" / "provenance.tsv", [
        ("checkpoint_sha256", digest if valid else "0" * 64),
    ])
    if model_type == "finetuned":
        (attempt / "training_summary.json").write_text(json.dumps({
            "status": (
                "recovered_from_nonfinite"
                if classification == "recovered_pass" else "clean_complete"
            ),
            "checkpoint": {
                "sha256": digest,
                "validation_poisson_nll": 1.25,
                "strict_load": {"succeeded": True},
                "stored_state": {"nonfinite_tensor_count": 0},
            },
        }))
    return cell, attempt, checkpoint, digest


def harness(tmp_path):
    repo = tmp_path / "repo"
    (repo / "reproducibility" / "protocols").mkdir(parents=True)
    runner = repo / "reproducibility" / "protocols" / GRID.name
    shutil.copy2(GRID, runner)
    task_runner = repo / "reproducibility" / "protocols" / "run_subset_task.sh"
    task_runner.write_text(
        """#!/usr/bin/env bash
set -euo pipefail
stage=""; task=""; seed=""; attempt=""; output_root=""; amp_mode=""; dry=0
while (($#)); do
  case "$1" in
    --stage) stage="$2"; shift 2;;
    --task-id) task="$2"; shift 2;;
    --seed) seed="$2"; shift 2;;
    --attempt-number) attempt="$2"; shift 2;;
    --output-root) output_root="$2"; shift 2;;
    --amp-mode) amp_mode="$2"; shift 2;;
    --dry-run) dry=1; shift;;
    *) shift;;
  esac
done
[[ "$amp_mode" == fp16 || "$amp_mode" == bf16 || "$amp_mode" == off ]] || {
  echo "Invalid AMP mode: $amp_mode; expected fp16, bf16, or off" >&2
  exit 2
}
printf 'stage=%s task=%s seed=%s attempt=%s\n' \
  "$stage" "$task" "$seed" "$attempt" >> "${CALL_LOG:?}"
[[ "$stage" == evaluate ]] || { echo "training invoked" >&2; exit 91; }
sizes=(1 2 4 8 16 32 64)
cell=$((task % 21))
name="tair10_targets_${sizes[$((cell / 3))]}_rep$((cell % 3 + 1))"
model=finetuned
((task >= 21)) && model=linear_probe
cell_dir="${output_root}/${name}/${model}"
run_dir="${cell_dir}/attempts/attempt_${attempt}_seed${seed}"
hash="$(cut -d' ' -f1 "${run_dir}/${name}_${model}.pth.sha256")"
printf 'task_id=%s\tstage=evaluate\tseed=%s\tattempt=%s\toutput=%s\n' \
  "$task" "$seed" "$attempt" "$run_dir"
printf 'command=evaluate --task %s --seed %s --attempt %s --checkpoint-sha256 %s\n' \
  "$task" "$seed" "$attempt" "$hash"
((dry)) && exit 0
if [[ ",${FAIL_TASKS:-}," == *",$task,"* ]]; then exit 17; fi
mkdir -p "${run_dir}/evaluate" "${cell_dir}/accepted_plotting_outputs"
printf 'status\tcomplete\nfinal_exit_status\t0\n' > "${run_dir}/evaluate/complete.tsv"
printf '{}\n' > "${cell_dir}/accepted_plotting_outputs/summary.json"
printf '{}\n' > "${cell_dir}/accepted_plotting_outputs/provenance.json"
"""
    )
    task_runner.chmod(0o755)
    return runner


def invoke(runner, output_root, call_log, *args, fail_tasks=""):
    env = os.environ.copy()
    env.update({
        "CALL_LOG": str(call_log),
        "CONDA_PYTHON": sys.executable,
        "FAIL_TASKS": fail_tasks,
    })
    return subprocess.run(
        [str(runner), "--output-root", str(output_root), *map(str, args)],
        text=True, capture_output=True, env=env,
    )


def snapshot(path):
    return sorted(
        (str(item.relative_to(path)), item.read_bytes() if item.is_file() else None)
        for item in path.rglob("*")
    )


def test_normal_completed_evaluation_skip_contract_remains_present():
    """Protect normal resume behavior when --force-reevaluate is absent."""
    source = (ROOT / "reproducibility" / "protocols" / "run_subset_task.sh").read_text()
    assert "Verified completed task; skipping" in source
    assert 'if ((FORCE_REEVALUATE)); then' in GRID.read_text()


def test_force_plan_recovers_identity_hash_and_does_not_mutate(tmp_path):
    runner = harness(tmp_path)
    output = tmp_path / "output"
    _, _, checkpoint, digest = accepted_cell(
        output, 13, seed=73, attempt_number=3
    )
    call_log = tmp_path / "calls.log"
    call_log.write_text("")
    before = snapshot(output)
    result = invoke(
        runner, output, call_log, "--task", 13, "--force-reevaluate", "--plan"
    )
    assert result.returncode == 0, result.stderr
    assert snapshot(output) == before
    assert "status=eligible" in result.stdout
    assert "accepted_seed=73" in result.stdout
    assert "accepted_attempt=3" in result.stdout
    assert f"checkpoint={checkpoint}" in result.stdout
    assert f"checkpoint_sha256={digest}" in result.stdout
    assert "archive_stage=" in result.stdout and "archive_outputs=" in result.stdout
    assert f"--checkpoint-sha256 {digest}" in result.stdout
    assert call_log.read_text().splitlines() == [
        "stage=evaluate task=13 seed=73 attempt=3"
    ]


def test_linear_probe_force_plan_converts_provenance_amp_for_runner_cli(tmp_path):
    """Protect evaluation-only resume from passing `not_applicable` to the CLI."""
    runner = harness(tmp_path)
    output = tmp_path / "output"
    accepted_cell(output, 21, seed=42, attempt_number=1)
    call_log = tmp_path / "calls.log"
    call_log.write_text("")
    before = snapshot(output)
    result = invoke(
        runner, output, call_log, "--task", 21,
        "--force-reevaluate", "--amp-mode", "bf16", "--plan",
    )
    assert result.returncode == 0, result.stderr
    assert "status=eligible" in result.stdout
    assert snapshot(output) == before
    assert call_log.read_text().splitlines() == [
        "stage=evaluate task=21 seed=42 attempt=1"
    ]


def test_forced_reevaluation_archives_outputs_and_never_trains(tmp_path):
    runner = harness(tmp_path)
    output = tmp_path / "output"
    cell, attempt, _, _ = accepted_cell(output, 0)
    (attempt / "evaluate").mkdir()
    (attempt / "evaluate" / "old.txt").write_text("old stage\n")
    (cell / "accepted_plotting_outputs").mkdir()
    (cell / "accepted_plotting_outputs" / "old.txt").write_text("old output\n")
    call_log = tmp_path / "calls.log"
    call_log.write_text("")
    result = invoke(runner, output, call_log, "--task", 0, "--force-reevaluate")
    assert result.returncode == 0, result.stderr
    archives = list((cell / "interrupted_evaluations").glob("evaluation.interrupted.*"))
    assert len(archives) == 1
    assert (archives[0] / "stage" / "old.txt").is_file()
    assert (archives[0] / "outputs" / "old.txt").is_file()
    assert (attempt / "evaluate" / "complete.tsv").is_file()
    assert all("stage=evaluate" in line for line in call_log.read_text().splitlines())


def test_forced_reevaluation_archive_helper_succeeds_with_optional_paths_absent():
    source = GRID.read_text()
    helper = source[
        source.index("archive_forced_evaluation() {"):
        source.index("\n}\n\nif ((FORCE_REEVALUATE)); then") + 2
    ]
    assert helper.rstrip().endswith("return 0\n}")


def test_invalid_or_incomplete_training_fails_without_evaluation(tmp_path):
    runner = harness(tmp_path)
    output = tmp_path / "output"
    accepted_cell(output, 0, valid=False)
    accepted_cell(output, 2, classification="failed")
    call_log = tmp_path / "calls.log"
    call_log.write_text("")
    result = invoke(
        runner, output, call_log, "--start-task", 0, "--end-task", 2,
        "--force-reevaluate", "--plan",
    )
    assert result.returncode == 24
    assert result.stdout.count("status=skipped") == 3
    assert "checkpoint hash differs from training provenance" in result.stdout
    assert "missing accepted_attempt.tsv" in result.stdout
    assert "accepted classification is not clean_pass" in result.stdout
    assert call_log.read_text() == ""


def test_range_continues_after_failure_and_returns_nonzero(tmp_path):
    runner = harness(tmp_path)
    output = tmp_path / "output"
    for task in range(3):
        accepted_cell(output, task)
    call_log = tmp_path / "calls.log"
    call_log.write_text("")
    result = invoke(
        runner, output, call_log, "--start-task", 0, "--end-task", 2,
        "--force-reevaluate", fail_tasks="1",
    )
    assert result.returncode == 24
    calls = call_log.read_text()
    assert "task=0" in calls and "task=1" in calls and "task=2" in calls
    assert "force_reevaluate_task=1\tstatus=failed" in result.stderr
    assert "force_reevaluate_task=2\tstatus=complete" in result.stdout


def test_full_plan_reports_every_task_and_fails_closed_if_incomplete(tmp_path):
    runner = harness(tmp_path)
    output = tmp_path / "output"
    accepted_cell(output, 41, seed=99, attempt_number=1)
    call_log = tmp_path / "calls.log"
    call_log.write_text("")
    before = snapshot(output)
    result = invoke(runner, output, call_log, "--full", "--force-reevaluate", "--plan")
    assert result.returncode == 24, result.stderr
    assert result.stdout.count("force_reevaluate_task=") == 42
    assert "force_reevaluate_task=41\tstatus=eligible" in result.stdout
    assert snapshot(output) == before
