import importlib.util
from pathlib import Path
import numpy as np

P=Path(__file__).resolve().parents[2]/ "reproducibility" / "protocols"/"validate_sparse_peak_thresholds.py"
spec=importlib.util.spec_from_file_location("sparse",P); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

def test_softclip_contract_and_rank():
    x=np.array([0,31,32,33,64,320,1e9],float); y=m.soft_clip(x,32)
    assert np.array_equal(y[:3],x[:3])
    assert np.all(np.diff(y)>0)
    assert np.isclose(y[3],31+np.sqrt(2)) and y[-1]<x[-1]

def test_runs_do_not_bridge_boundaries():
    x=np.array([[0,2,2],[2,2,0]],float)
    r=m.all_runs(x,1)
    assert [v[3] for v in r]==[2,2]

def test_rounding_and_fence_ignore_zero_when_requested():
    x=np.r_[np.zeros(1000),np.arange(1,101)]
    assert m.log_fence(x,positive=True)==m.log_fence(np.arange(1,101),positive=True)
    assert m.round32(47)==32 and m.round32(48)==64
