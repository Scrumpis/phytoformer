import importlib.util
from pathlib import Path
import numpy as np

SCRIPT=Path(__file__).resolve().parents[2]/ "reproducibility" / "protocols"/"determine_softclip_thresholds.py"
spec=importlib.util.spec_from_file_location("softclip_selection",SCRIPT)
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

def test_soft_clip_contract_and_no_plateau():
    """Protects against replacing monotonic Basenji soft clipping with hard clipping."""
    t=32.0
    x=np.array([0,t-1,t,t+1,2*t,10*t,1e12],dtype=np.float64)
    y=m.soft_clip(x,t)
    np.testing.assert_array_equal(y[:3],x[:3])
    assert y[3]==t-1+np.sqrt(2)
    assert y[4]==t-1+np.sqrt(t+1)
    assert y[5]==t-1+np.sqrt(9*t+1)
    assert np.all(np.diff(y)>0)
    assert np.unique(y[3:]).size==len(y[3:])
    assert y[-1]<x[-1]

def test_primary_estimator_is_robust_to_single_extreme():
    """Protects the threshold from domination by one arbitrarily large observation."""
    x=np.arange(1,10001,dtype=float)
    a=m.positive_log_fence(x); x[-1]=1e100; b=m.positive_log_fence(x)
    assert np.isclose(a,b)

def test_rounding_is_half_up_to_positive_multiple_32():
    assert m.round32(15)==32
    assert m.round32(47.9)==32
    assert m.round32(48)==64
    assert m.round32(72)==64
    assert m.round32(117)==128

def test_cli_has_no_prediction_or_metric_input():
    """Protects training-only selection from accidental performance inputs."""
    text=SCRIPT.read_text()
    for forbidden in ("--predictions","--pearson","--spearman","--validation-targets","--test-targets","--figure1"):
        assert forbidden not in text
