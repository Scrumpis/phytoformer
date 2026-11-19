import importlib.util
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[2]/ "reproducibility" / "protocols"/'audit_sumstat_scale.py'
s=importlib.util.spec_from_file_location('ssa',P); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
def test_complete_bin_sum_mean_equivalence():
 x=np.arange(256,dtype=float).reshape(2,128); mean=x.mean(1); total=x.sum(1)
 assert np.array_equal(total,128*mean)
def test_statrow_reports_mass_and_quantiles():
 r=m.statrow(np.array([0.,1.,2.,3.]),track_id=1)
 assert r['total_signal']==6 and r['nonzero_fraction']==.75 and r['p50']==1.5
def test_assay_parse():
 assert m.assay('CAGE:test')=='CAGE'
