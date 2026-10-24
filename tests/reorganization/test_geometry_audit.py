"""Independent interval expectations detect context leakage hidden by target-only BEDs."""
import importlib.util
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('geometry_audit', ROOT/'tools/check_publication_geometry.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def check(tmp_path, second_start):
    bed = tmp_path/'sequences.bed'
    bed.write_text(f'Chr1\t40960\t155648\ttrain\nChr1\t{second_start}\t{second_start+114688}\ttest\n')
    targets = tmp_path/'targets.txt'
    targets.write_text('index\tidentifier\n0\tassay_A\n')
    return module.inspect(bed, targets)


def test_nonoverlapping_targets_can_leak_full_input_context(tmp_path):
    result = check(tmp_path, 155648)
    assert result['cross_split_input_overlaps'][0]['overlap_bp'] == 81920


@pytest.mark.parametrize('start, expected', [(237568, 0), (237567, 1)])
def test_half_open_input_boundary_distinguishes_touching_from_one_base_leak(tmp_path, start, expected):
    result = check(tmp_path, start)
    overlaps = result['cross_split_input_overlaps']
    assert len(overlaps) == expected
    if expected:
        assert overlaps[0]['overlap_bp'] == 1
