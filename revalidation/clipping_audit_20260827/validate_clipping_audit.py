#!/usr/bin/env python3
from pathlib import Path
import json, numpy as np, pandas as pd

r=Path(__file__).resolve().parent
required=["README.md","audit.log","clipping_provenance.tsv","clipping_severity.tsv",
          "target_sensitivity.tsv","performance_sensitivity.tsv","headline_result_comparison.tsv",
          "pearson_inflation_summary.tsv","assay_class_sensitivity.tsv","run_clipping_audit.py"]
for f in required: assert (r/f).is_file() and (r/f).stat().st_size>0, f
prov=pd.read_csv(r/"clipping_provenance.tsv",sep="\t")
sev=pd.read_csv(r/"clipping_severity.tsv",sep="\t")
sens=pd.read_csv(r/"target_sensitivity.tsv",sep="\t")
perf=pd.read_csv(r/"performance_sensitivity.tsv",sep="\t")
head=pd.read_csv(r/"headline_result_comparison.tsv",sep="\t")
assert len(prov)==len(sev)==176 and prov.track_id.is_unique and sev.track_id.is_unique
assert sev.n_bins.eq(46*896).all() and sev.reconstructed_within_one_float16_ulp.sum()==175
assert sens.track_id.nunique()==176 and set(["current","no_clipping","soft_at_current"]) <= set(sens.condition)
ft=perf[(perf.analysis=="athaliana_finetuned") & (perf.condition=="current")]
assert len(ft)==176
expected={"pearson":(0.6822420787912878,0.7063355147838593),"spearman":(0.68395889649127,0.6999356951899771)}
for metric,(mean,median) in expected.items():
    assert np.isclose(ft[metric].mean(),mean,atol=2e-7)
    assert np.isclose(ft[metric].median(),median,atol=2e-7)
h=head[(head.analysis=="human_to_athaliana_all_pairs") & (head.condition=="current") & (head.metric=="pearson")].iloc[0]
assert np.isclose(h["mean"],0.038813585292232264,atol=2e-6)
assert np.isclose(h["median"],0.020845751149308006,atol=2e-6)
assert ((perf.analysis=="human_to_athaliana_best") & (perf.condition=="no_clipping")).sum()==176
assert (head.analysis=="athaliana_to_alyrata_best_match").sum()==2
assert len(list(r.glob("*.pdf")))>=4 and len(list(r.glob("*.svg")))>=4
print("PASS: clipping audit tables, dimensions, canonical metrics, A. lyrata status, and plots validated")
