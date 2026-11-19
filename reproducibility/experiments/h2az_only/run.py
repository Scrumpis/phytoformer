#!/usr/bin/env python3
"""Run a prepared immutable pipeline under its own allocation; no auto-retries."""
import argparse
import importlib.metadata
import json
import os
import platform
import signal
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from prepare import verify_hash, sha


def now():
    return datetime.now(timezone.utc).isoformat()


def main(run):
    manifest = json.loads((run / "run_manifest.json").read_text())
    cfg = manifest["config"]
    if (run / "execution.json").exists():
        raise FileExistsError("Execution already attempted; preserve it and prepare a new run")
    status = dict(started_utc=now(), state="verifying", stage=None, completed_stages=[],
                  pid=os.getpid(), host=platform.node(), slurm_job_id=os.environ.get("SLURM_JOB_ID"),
                  smoke_only=manifest["smoke_only"])

    def save():
        temp = run / "execution.json.tmp"
        temp.write_text(json.dumps(status, indent=2) + "\n")
        temp.replace(run / "execution.json")

    def terminate(signum, frame):
        raise RuntimeError(f"Workflow terminated by signal {signum}")

    signal.signal(signal.SIGTERM, terminate)
    signal.signal(signal.SIGINT, terminate)
    save()
    started = time.monotonic()
    try:
        for path, expected in manifest["input_and_code_sha256"].items():
            verify_hash(path, expected)
        environment = dict(python=sys.version, executable=sys.executable,
                           packages={d.metadata["Name"]: d.version for d in importlib.metadata.distributions()},
                           slurm={k: v for k, v in os.environ.items() if k.startswith("SLURM_")})
        (run / "environment.json").write_text(json.dumps(environment, indent=2) + "\n")
        status["state"] = "running"
        save()
        env = {**os.environ, "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1", "PYTHONHASHSEED": "42",
               "OMP_NUM_THREADS": "8", "MKL_NUM_THREADS": "8", "OPENBLAS_NUM_THREADS": "8"}
        env["MPLCONFIGDIR"] = str(run / "matplotlib_cache")
        env["XDG_CACHE_HOME"] = str(run / "cache")

        def stage(name, command):
            status.update(stage=name, stage_started_utc=now())
            save()
            (run / f"{name}.command.json").write_text(json.dumps(command, indent=2) + "\n")
            with (run / f"{name}.log").open("x") as log:
                # Canonical trainer historically skips OOM batches. Never accept that
                # behavior for this fixed-budget scientific comparison.
                with subprocess.Popen(["/usr/bin/time", "-v", *command], env=env, stdout=subprocess.PIPE,
                                      stderr=subprocess.STDOUT, text=True, start_new_session=True) as proc:
                    try:
                        for line in proc.stdout:
                            log.write(line)
                            log.flush()
                            if "[OOM]" in line or "Some weights of" in line:
                                raise RuntimeError(f"{name}: incomplete training/loading detected: {line.strip()}")
                        code = proc.wait()
                        if code:
                            raise subprocess.CalledProcessError(code, command)
                    except BaseException:
                        # Terminate the whole time/worker process group; retain logs.
                        if proc.poll() is None:
                            os.killpg(proc.pid, signal.SIGTERM)
                            try:
                                proc.wait(timeout=15)
                            except subprocess.TimeoutExpired:
                                os.killpg(proc.pid, signal.SIGKILL)
                                proc.wait()
                        raise
            status["completed_stages"].append(name)
            save()

        stage("training", manifest["training_command"])
        terminal = json.loads((run / "training_summary.json").read_text())
        if manifest["smoke_only"]:
            events = [json.loads(line) for line in (run / "numerical_diagnostics.jsonl").read_text().splitlines()]
            updates = [e for e in events if e.get("optimizer_update_performed") is True and max(e["learning_rates"]) > 0]
            if terminal["status"] != "diagnostic_complete" or not updates:
                raise ValueError("Smoke completed boundaries but no actual optimizer update at positive learning rate")
            status["actual_positive_lr_optimizer_updates"] = len(updates)
            status.update(state="smoke_complete", finished_utc=now())
            save()
            return
        checkpoint_hash = sha(run / "model.pth")
        metadata = json.loads((run / "checkpoint_metadata.json").read_text())
        if metadata["checkpoint_sha256"] != checkpoint_hash or terminal["exit_status"] != 0:
            raise ValueError("Training terminal status/checkpoint identity inconsistent")
        py = cfg["python"]
        code = run / "code"
        stage("learning_curves", [py, str(code / "reproducibility/experiments/h2az_only/figure.py"), "--run", str(run), "--learning-only"])
        data = Path(cfg["data"])
        stage("ath_test", [py, "-u", str(code / "reproducibility/protocols/evaluate_publication_checkpoint.py"),
                           "--checkpoint", str(run / "model.pth"), "--checkpoint-sha256", checkpoint_hash,
                           "--base-model-dir", cfg["base_model"], "--base-model-sha256", cfg["base_sha256"],
                           "--test-glob", str(data / "tfrecords/test-*.tfr"),
                           "--statistics", str(data / "statistics.json"), "--sequences-bed", str(data / "sequences.bed"),
                           "--targets", str(data / "targets.txt"), "--selected-targets", str(run / "targets.txt"),
                           "--outdir", str(run / "ath_test"), "--repo-root", str(code), "--batch-size", "2", "--rc-tta",
                           "--training-amp-mode", cfg["training"]["amp-mode"],
                           "--model-selection-statement", "Lowest finite A. thaliana H2A.Z validation Poisson loss; no test or A. lyrata selection"])
        stage("prediction", [py, "-u", str(code / "zero_shot/run_zero_shot.py"),
                             "--targets", str(run / "targets.txt"), "--checkpoint", str(run / "model.pth"),
                             "--base-model", cfg["base_model"], "--fasta", cfg["aly_fasta"],
                             "--outdir", str(run / "prediction"), "--device", "cuda", "--dtype", "bf16",
                             "--batch-windows", "8", "--genome-id", "3"])
        stage("analysis", [py, str(code / "reproducibility/experiments/h2az_only/analysis.py"), "--run", str(run)])
        stage("figure", [py, str(code / "reproducibility/experiments/h2az_only/figure.py"), "--run", str(run)])
        status.update(state="complete", finished_utc=now(), checkpoint_sha256=checkpoint_hash,
                      controls="Not launched: Phase 2 requires review of primary associations and available resources")
    except BaseException as exc:
        status.update(state="failed", error=f"{type(exc).__name__}: {exc}", finished_utc=now())
        raise
    finally:
        status["elapsed_seconds"] = time.monotonic() - started
        save()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--run", required=True, type=Path)
    main(p.parse_args().run.resolve())
