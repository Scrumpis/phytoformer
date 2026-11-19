import importlib.util
from pathlib import Path

import numpy as np
import pytest
from scipy.stats import pearsonr, spearmanr


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "fig1_regeneration", ROOT / "reproducibility" / "protocols" / "regenerate_fig1_human_zero_shot.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
PANEL_SPEC = importlib.util.spec_from_file_location(
    "fig1_panel_preparation", ROOT / "reproducibility" / "protocols" / "prepare_fig1_canonical_panels.py")
PANEL_MODULE = importlib.util.module_from_spec(PANEL_SPEC)
PANEL_SPEC.loader.exec_module(PANEL_MODULE)


def test_host_launcher_avoids_tensorflow_tfrecord_descriptor_collision():
    """Protects against loading duplicate TensorFlow/tfrecord protobuf definitions."""
    launcher = (ROOT / "reproducibility" / "protocols" / "run_fig1_human_zero_shot.sh").read_text()
    requirements = (ROOT / "reproducibility" / "protocols" / "fig1_runtime_requirements.txt").read_text()
    assert "protobuf==3.20.3" in requirements
    assert "a7ca6d488aa8ff7f329d4c545b2dbad8ac31464f1d8b1c87ad1346717731e4db" in requirements
    assert "--require-hashes" in launcher
    assert "PYTHONNOUSERSITE=1 PYTHONPATH=\"$runtime\"" in launcher
    assert 'm.version("tfrecord") == "1.14.6"' in launcher
    assert "USE_TF=0" in launcher
    assert '"tensorflow" not in sys.modules' in launcher
    assert '--runtime-requirements "$requirements"' in launcher
    assert "--smoke-test" in launcher


def test_runtime_compatibility_overlay_is_recorded_in_provenance_source():
    """Protects against silently changing the runtime used for canonical output."""
    source = (ROOT / "reproducibility" / "protocols" / "regenerate_fig1_human_zero_shot.py").read_text()
    assert '"runtime_overlay"' in source
    assert '"requirements_sha256": sha256(runtime_requirements)' in source
    assert 'importlib.metadata.version("protobuf")' in source
    assert 'importlib.metadata.version("tfrecord")' in source


def test_pairwise_matrices_match_independent_scipy_calculations():
    """Protects against transposition, pooling, or rank-correlation errors."""
    predictions = np.array([[1, 4], [2, 1], [7, 3], [8, 2]], dtype=float)
    targets = np.array([[2, 8, 1], [3, 3, 1], [5, 2, 4], [9, 1, 2]], dtype=float)
    pearson = MODULE.correlation_matrix(predictions, targets, "pearson", block=1)
    spearman = MODULE.correlation_matrix(predictions, targets, "spearman", block=1)
    for i in range(2):
        for j in range(3):
            assert np.isclose(pearson[i, j], pearsonr(predictions[:, i], targets[:, j]).statistic)
            assert np.isclose(spearman[i, j], spearmanr(predictions[:, i], targets[:, j]).statistic)


def test_constant_tracks_are_undefined_and_lengths_must_match():
    """Protects against publishing zero correlations or silently truncated vectors."""
    predictions = np.array([[1, 2], [1, 3], [1, 4]], dtype=float)
    targets = np.array([[1], [2], [4]], dtype=float)
    result = MODULE.correlation_matrix(predictions, targets)
    assert np.isnan(result[0, 0])
    assert np.isfinite(result[1, 0])
    try:
        MODULE.correlation_matrix(predictions, targets[:2])
    except ValueError as error:
        assert "vector-length mismatch" in str(error)
    else:
        raise AssertionError("length mismatch was not rejected")


def test_display_region_requires_one_complete_test_interval():
    """Protects against extracting Figure 2C from the wrong test example."""
    regions = [("Chr4", 14_210_432, 14_325_120), ("Chr1", 0, 114_688)]
    index, region = MODULE.find_covering_region(regions, "Chr4", 14_310_000, 14_325_000)
    assert index == 0
    assert region == regions[0]


def test_sequence_extraction_matches_basenji_boundary_padding():
    """Protects against rejecting or shifting chromosome-boundary TFRecord inputs."""
    genome = {"Chr1": "ACGTACGT"}
    sequence, left, right = MODULE.fetch_padded_sequence(genome, "Chr1", -3, 11)
    assert sequence == "NNNACGTACGTNNN"
    assert (left, right) == (3, 3)
    assert len(sequence) == 14


def test_launcher_resume_preserves_collision_protection():
    """A normal launch must remain collision-safe while resume requires an existing root."""
    launcher = (ROOT / "reproducibility" / "protocols" / "run_fig1_human_zero_shot.sh").read_text()
    assert "--resume" in launcher
    assert "Resume root does not exist" in launcher
    assert "Refusing collision" in launcher
    assert "--stop-after-index" in launcher


def test_resume_path_comparison_accepts_symlinked_mount_alias(tmp_path):
    """Protects resume when provenance uses a symlink and Path.resolve uses its target."""
    target = tmp_path / "physical"
    target.mkdir()
    alias = tmp_path / "alias"
    alias.symlink_to(target, target_is_directory=True)
    command = ["python", "runner.py", "--base-model-dir", str(alias)]
    recorded = MODULE.command_option(command, "--base-model-dir")
    assert Path(recorded).resolve() == target.resolve()


def test_figure1_numeric_panels_accept_canonical_tsv_output():
    """Protects the regenerated TSV from being parsed as a one-column CSV."""
    for name in ("fig1a_overall_distribution_histogram.R",
                 "fig1b_biological_category_heatmap.R",
                 "fig1c_best_match_histogram.R"):
        source = (ROOT / "plots" / name).read_text()
        assert "readr::read_tsv" in source
        assert "tools::file_ext(infile)" in source


def test_canonical_plant_category_assignments_cover_assay_language():
    """Protects panel c from swapping active, repressive, CAGE, and ATAC groups."""
    assert PANEL_MODULE.plant_category("ATAC:root") == "Accessibility"
    assert PANEL_MODULE.plant_category("CAGE:seedling") == "Transcription"
    assert PANEL_MODULE.plant_category("CHIP:H3K4me3:seedling") == "Active-associated histone marks"
    assert PANEL_MODULE.plant_category("CHIP:H2A.Z:leaf") == "H2A.Z"
    assert PANEL_MODULE.plant_category("CHIP:H3K27me3:leaf") == "H3K27me3"
    assert PANEL_MODULE.plant_category("CHIP:H3:leaf") == "Total H3"
    with pytest.raises(ValueError, match="Unrecognized plant ChIP"):
        PANEL_MODULE.plant_category("CHIP:MYC2:leaf")


def test_canonical_figure_assembly_has_new_panel_order_and_no_legacy_inputs():
    """Protects against swapped b/c panels or reintroducing restricted-Chr4 inputs."""
    assembler = (ROOT / "plots" / "assemble_fig1_vector.R").read_text()
    panel_d = (ROOT / "plots" / "fig1d_genomic_tracks.R").read_text()
    runner = (ROOT / "reproducibility" / "protocols" / "run_fig1_canonical_figure.sh").read_text()
    assert 'fig1b_best_match_histogram.R' in assembler
    assert 'fig1c_best_match_categories.R' in assembler
    assert '(pA|pB)/(pC|pD)' in assembler
    assert 'plot_annotation(tag_levels="a")' in assembler
    assert 'wrap_elements(full=pD)' in assembler
    forbidden = ("ENCFF033QAN", "pairwise_metrics_updated_targets", "/zeroshot/")
    assert not any(token in panel_d for token in forbidden)
    assert "figure1_human_zero_shot_20260826" in runner
    assert "tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap" in runner
    assert "--canonical-target-archive" in runner
    assert "validate_fig1_canonical_figure.py" in runner


def test_panel_d_uses_exact_window_correlations_and_current_style():
    """Protects the shared-prediction, fixed-window, local-correlation contract."""
    panel_d = (ROOT / "plots" / "fig1d_genomic_tracks.R").read_text()
    selector = (ROOT / "reproducibility" / "protocols" / "prepare_fig1_canonical_panels.py").read_text()
    assert 'unique(meta$region_end)-unique(meta$region_start)!=25000' in panel_d
    assert "'Zero-shot %s'" in panel_d
    assert "'Observed %s'~~italic(r)" in panel_d
    assert 'levels<-c("zero_shot","observed_high","observed_intermediate","observed_near_zero")' in panel_d
    assert 'mutate(signal_type=factor(signal_type,levels=levels))' in panel_d
    assert 'pred_index, region_index, bin_start = 550, 37, 640' in selector
    assert 'high_target_index = 24' in selector
    assert "fig1d_ranked_candidates.tsv" in selector
    assert '"maximum_bin_leverage"' in selector


def test_panel_axis_and_category_display_contracts():
    """Protect corrected recipient labels, ordering, and total-H3 omission."""
    panel_a = (ROOT / "plots" / "fig1a_overall_distribution_histogram.R").read_text()
    panel_b = (ROOT / "plots" / "fig1b_best_match_histogram.R").read_text()
    panel_c = (ROOT / "plots" / "fig1c_best_match_categories.R").read_text()
    assert 'y="All comparisons"' in panel_a
    assert 'fill="Shuffled"' in panel_a
    assert 'breaks=breaks' in panel_a
    assert 'y="Best-matched comparisons"' in panel_b
    assert 'shuffled median = %.3f' in panel_b
    assert 'breaks=breaks' in panel_b
    assert 'filter(plant_category!="Total H3")' in panel_c
    assert 'filter(plant_category!="Transcription")' in panel_c
    assert '"H2A.Z"="#6FA8DC"' in panel_c
    assert 'arrange(desc(median_r))' in panel_c
    assert '"Active-associated histone marks"="Active histone"' in panel_c
    assert '"H3K27me3"="Repressive histone"' in panel_c
    assert 'element_text(angle=0,hjust=.5' in panel_c
