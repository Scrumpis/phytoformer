from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
TASK_RUNNER = ROOT / "reproducibility" / "protocols" / "run_subset_task.sh"
GRID_LAUNCHER = ROOT / "reproducibility" / "protocols" / "run_subsets_no_overlap_sequential.sh"
RETRY_PROTOCOL = ROOT / "reproducibility" / "protocols" / "numerical_retry_protocol.py"
PILOT = ROOT / "reproducibility" / "protocols" / "run_local_two_track_pilot.sh"
AMP_DIAGNOSTIC = ROOT / "reproducibility" / "protocols" / "run_amp_pilot_diagnostic.sh"
TRAINER = ROOT / "finetune" / "finetune_enformer.py"


def test_manual_workflow_has_no_scheduler_actions_or_requirements():
    text = "\n".join(
        path.read_text() for path in (TASK_RUNNER, GRID_LAUNCHER, PILOT)
    )
    assert "sbatch" not in text
    assert "scancel" not in text
    assert ": \"${SLURM_" not in text
    assert "slurm_job_id_optional" in TASK_RUNNER.read_text()


def test_grid_supports_one_range_full_and_plan_modes():
    text = GRID_LAUNCHER.read_text()
    for option in ("--task", "--start-task", "--end-task", "--full", "--plan"):
        assert option in text
    assert 'run_stage train "${task}"' in text
    assert 'run_stage evaluate "${task}"' in text


def test_retry_protocol_is_predeclared_and_attempt_isolated():
    launcher = GRID_LAUNCHER.read_text()
    runner = TASK_RUNNER.read_text()
    assert 'SEED_LIST="42,43,44"' in launcher
    assert "all three predeclared numerical attempts failed" in launcher
    assert 'attempts/attempt_${ATTEMPT_NUMBER}_seed${SEED}' in runner
    assert "accepted_attempt.tsv" in runner
    assert "accepted_plotting_outputs" in runner
    assert "test_used_for_retry_acceptance_or_selection" in launcher


def test_retry_classifier_rejects_early_recovery():
    import importlib.util

    spec = importlib.util.spec_from_file_location("retry_protocol", RETRY_PROTOCOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    result = module.classify({
        "status": "recovered_from_nonfinite",
        "reason": "nonfinite_detected",
        "event": {"epoch_one_based": 4},
        "checkpoint": {
            "checkpoint_epoch_one_based": 2,
            "validation_poisson_nll": 1.25,
            "sha256": "abc",
            "strict_load": {"succeeded": True},
        },
    })
    assert result["attempt_status"] == "failed_early_nonfinite"
    assert result["acceptable"] is False


def test_retry_classifier_accepts_strict_recovery_at_epoch_10():
    import importlib.util

    spec = importlib.util.spec_from_file_location("retry_protocol", RETRY_PROTOCOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    result = module.classify({
        "status": "recovered_from_nonfinite",
        "event": {"epoch_one_based": 10},
        "checkpoint": {
            "checkpoint_epoch_one_based": 8,
            "validation_poisson_nll": 1.0,
            "sha256": "abc",
            "strict_load": {"succeeded": True},
        },
    })
    assert result["attempt_status"] == "recovered_pass"
    assert result["acceptable"] is True


def test_pilot_is_only_task_zero_and_has_stable_audit_root():
    text = PILOT.read_text()
    assert "--task 0" in text
    assert "pilot_rerun_seed42_amp_recovery_20260724" in text
    assert "--nonfinite-policy recover-last-good" in text


def test_nonfinite_recovery_is_explicit_and_distinct():
    trainer = TRAINER.read_text()
    runner = TASK_RUNNER.read_text()
    assert 'choices=("fail", "recover-last-good")' in trainer
    assert '"status": "recovered_from_nonfinite"' in trainer
    assert '"exit_status": 20' in trainer
    assert "verify_checkpoint(save_path)" in trainer
    assert "model.load_state_dict(state, strict=True)" in trainer
    assert "state_nonfinite_summary(state)" in trainer
    assert "recovered_from_nonfinite.tsv" in runner
    assert "final_exit_status\\t20" in runner


def test_runner_uses_corrected_data_and_canonical_evaluator():
    text = TASK_RUNNER.read_text()
    assert "tair10_targets_no_overlap" in text
    assert "evaluate_publication_checkpoint.py" in text
    assert "--rc-tta" in text
    assert '--seed "${SEED}"' in text
    assert "--target_indices" in text
    assert "--min_delta 0.001" in text
    assert "output_activation" not in text  # activation remains model-defined


def test_amp_diagnostic_matrix_preserves_scientific_settings():
    text = AMP_DIAGNOSTIC.read_text()
    for variant in (
        "fp16-current-reproduce",
        "fp16-low-fixed",
        "fp16-low-dynamic",
        "fp32",
        "bf16",
        "fp16-current-reordered",
    ):
        assert variant in text
    for fixed_setting in (
        "--target_indices 105,32",
        "--batch_size 2 --accum_steps 8",
        "--min_delta 0.001",
        "--warmup_steps 625",
        "--jitter_bp 3",
        "--seed 42",
    ):
        assert fixed_setting in text
    assert "--gradient-diagnostics every-microbatch" in text
    assert "--max-optimizer-steps" in text


def test_amp_overflow_uses_scaler_recovery_before_failure_policy():
    text = TRAINER.read_text()
    report_position = text.index('scaling_state="unscaled"')
    affected_position = text.index(
        'if report["affected_parameter_count"]', report_position
    )
    clip_position = text.index("torch.nn.utils.clip_grad_norm_")
    assert report_position < affected_position < clip_position
    overflow_block = text[affected_position:clip_position]
    assert "scaler.step(optimizer)" in overflow_block
    assert "scaler.update()" in overflow_block
    assert '"optimizer_update_performed": False' in overflow_block
    assert "amp_overflow_state.record(True, scale_after)" in overflow_block
    for field in (
        "parameter",
        "nan_count",
        "positive_inf_count",
        "negative_inf_count",
        "finite_max_abs",
        "first_observed_accumulated_microbatch",
        "accumulated_group",
    ):
        assert f'"{field}"' in text


def test_primary_subset_recipe_has_explicit_amp_failure_thresholds():
    text = TASK_RUNNER.read_text()
    assert "--amp-min-scale 1" in text
    assert "--amp-max-consecutive-overflows 8" in text


def test_checkpoint_selection_is_lowest_validation_loss_not_min_delta():
    text = TRAINER.read_text()
    assert "if avg_val_loss < best_checkpoint_val_loss:" in text
    assert "early_stopping_reference_loss - avg_val_loss" in text
    assert "min_delta applies only to early stopping" in text
    save_block = text[text.index("# Checkpoint selection is strictly"):
                      text.index("# Preserve the established min_delta")]
    assert "save_best_checkpoint" in save_block
    assert "if avg_val_loss < best_checkpoint_val_loss:" in save_block
    assert "best_checkpoint_val_loss - avg_val_loss" not in save_block
