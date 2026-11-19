"""Current Fig3b local display geometry, independent of historical directories."""
import csv
import json
import importlib.util
from pathlib import Path
import numpy as np
import pyBigWig
import pytest

ROOT=Path(__file__).resolve().parents[2]
HERE=ROOT/'reproducibility/analyses/fig3'
spec=importlib.util.spec_from_file_location('local_correlations',HERE/'local_correlations.py')
local=importlib.util.module_from_spec(spec);spec.loader.exec_module(local)


def test_current_frozen_correlations_are_local_and_original_grid():
    with (HERE/'local_correlations.tsv').open() as f:rows=list(csv.DictReader(f,delimiter='\t'))
    assert len(rows)==7
    assert {r['interval'] for r in rows}=={'scaffold_4:21900000-21950000'}
    assert {int(r['n_valid_bins']) for r in rows}=={2001}
    # Independently recorded Sept4-v2 values, not the superseded August31 population.
    expected=[0.7507392164697188,0.8270669967740621,0.8760448084911606,
              0.8778806851628131,0.3804906462669737,0.6375528491477555,0.7771146704602112]
    # Compare every row through its recorded order; raw BigWig verification is the
    # separate local_correlations.py command, not falsely claimed by this fixture.
    assert [float(r['window_r']) for r in rows]==pytest.approx(expected,abs=2e-8)
    assert all(r['prediction_id'].startswith('original-grid/') for r in rows)
    assert all(round(float(r['window_r']),2)!=round(float(r['previous_genome_wide_r']),2) for r in rows)


def test_real_bigwig_display_bins_include_partial_last_bin(tmp_path):
    path=tmp_path/'display.bw'
    with pyBigWig.open(str(path),'w') as bw:
        bw.addHeader([('chr1',53)]);bw.addEntries(['chr1']*3,[0,25,50],ends=[25,50,53],values=[1.,2.,3.])
    assert np.array_equal(local.display_bins(path,'chr1',0,51,25),[1.,2.,3.])
    assert local.display_bins(path,'chr1',1,52,25)==pytest.approx([26/25,51/25,3.])


def test_original_grid_inventory_covers_full_global_and_local_populations():
    m=json.loads((ROOT/'reproducibility/data/fig3ab_inputs.json').read_text())
    assert len([k for k in m['artifacts'] if k.startswith('original-grid/')])==176
    assert len(m['local_display_inputs'])==8
    assert set(m['local_display_inputs'])<=set(m['artifacts'])
    assert m['global_population']['scaffolds']==14
    assert m['global_population']['anchored_bins']==1546078
