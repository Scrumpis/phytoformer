from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
WORKER = ROOT / "reproducibility/protocols/subset_finetune_frozen_preprocessing/run_linear_probe.sh"
ARRAY = ROOT / "reproducibility/protocols/subset_finetune_frozen_preprocessing/run_linear_probe_array.sbatch"
RESUME = ROOT / "reproducibility/protocols/subset_finetune_frozen_preprocessing/run_all_linear_probes_singularity.sh"


def test_probe_worker_matches_approved_protocol_and_frozen_data():
    text = WORKER.read_text()
    for fragment in (
        "tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap",
        "--probe-steps 5000",
        "--probe-lr 3e-4",
        "--probe-weight-decay 1e-4",
        "--probe-validation-interval 200",
        "--probe-shuffle-buffer 128",
        "--probe-train-reverse-complement",
        "--deterministic",
        "--model-type linear_probe",
        "--rc-tta",
        "--training-amp-mode not_applicable",
    ):
        assert fragment in text
    assert 'test ! -e "$run_dir"' in text


def test_array_maps_21_tasks_to_seven_sizes_and_three_replicates():
    text = ARRAY.read_text()
    assert "#SBATCH --array=0-20" in text
    assert "sizes=(1 2 4 8 16 32 64)" in text
    assert "task / 3" in text
    assert "task % 3 + 1" in text
    assert "singularity exec --nv" in text


def test_direct_loop_skips_complete_and_archives_incomplete_attempts():
    text = RESUME.read_text()
    assert "sizes=(1 2 4 8 16 32 64)" in text
    assert "for task in $(seq 0 20)" in text
    assert 'x.get("final_exit_status") == 0' in text
    assert "SKIP COMPLETE" in text
    assert "ARCHIVED INCOMPLETE" in text
    assert 'mv "$run_dir" "$archive"' in text
    assert "singularity exec --nv" in text
