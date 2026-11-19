import ast
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = ROOT / "reproducibility" / "protocols" / "full_176_protocol_comparison"
TRAINER = ROOT / "finetune" / "finetune_enformer.py"
LAUNCHER = WORKFLOW / "run_full176_matched_subset.sh"
EVALUATOR = WORKFLOW / "evaluate_full176_matched_subset.sh"


def test_preserved_canonical_manifest_labels_actual_fp16_protocol():
    manifest = json.loads(
        (WORKFLOW / "canonical_fp16_lr2e-4.json").read_text()
    )

    assert manifest["status"] == "current_canonical_preserved"
    assert manifest["training"]["precision"] == "fp16_autocast_with_grad_scaler"
    assert manifest["training"]["learning_rate"] == 2e-4
    assert manifest["training"]["effective_batch_size"] == 16
    assert manifest["artifacts"]["checkpoint_sha256"] == (
        "52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4"
    )


def test_matched_launcher_keeps_subset_scientific_protocol_and_compact_logs():
    text = LAUNCHER.read_text()

    required = (
        "--input_num_tracks 176 --num_tracks 176",
        "--batch_size 2 --accum_steps 8 --epochs 100 --patience 8",
        "--min_delta 0.001 --warmup_steps 625 --jitter_bp 3 --seed 42",
        "--learning-rate 0.0001 --gradient-clip-max-norm 0.2",
        "--amp-mode bf16 --gradient-diagnostics boundary",
        "--training-log-every-n-batches 20",
        "--nonfinite-policy recover-last-good",
    )
    for fragment in required:
        assert fragment in text

    assert "sbatch" not in text
    assert "srun" not in text
    assert "singularity exec" not in text
    assert 'test ! -e "$output"' in text


def test_training_log_interval_is_positive_and_controls_progress_output():
    source = TRAINER.read_text()
    ast.parse(source)

    assert '"--training-log-every-n-batches"' in source
    assert "if args.training_log_every_n_batches <= 0:" in source
    assert "step_count % args.training_log_every_n_batches == 0" in source


def test_full176_evaluation_matches_subset_heldout_contract():
    text = EVALUATOR.read_text()
    required = (
        '--test-glob "$data/tfrecords/test-*.tfr"',
        "--model-type finetuned",
        "--batch-size 2",
        "--seed 42",
        "--rc-tta",
        "--training-amp-mode bf16",
    )
    for fragment in required:
        assert fragment in text
    assert 'summary["test_examples"] == 46' in text
    assert 'summary["tracks"] == 176' in text
    assert 'test ! -e "$outdir"' in text
