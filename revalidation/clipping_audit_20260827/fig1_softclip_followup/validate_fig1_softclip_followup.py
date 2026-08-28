#!/usr/bin/env python3
from pathlib import Path
import json, numpy as np, pandas as pd

r=Path(__file__).resolve().parent
required=["fig1_softclip_summary.md","fig1_softclip_per_track.tsv","fig1_softclip_conditions.tsv",
          "fig1_softclip_identity_stability.tsv","fig1_softclip_category_stability.tsv",
          "fig1_softclip_representative_examples.tsv","fig1_softclip_associations.json",
          "fig1_softclip_audit.log","input_provenance.tsv","run_fig1_softclip_followup.py"]
for f in required: assert (r/f).is_file() and (r/f).stat().st_size>0,f
p=pd.read_csv(r/"fig1_softclip_per_track.tsv",sep="\t"); c=pd.read_csv(r/"fig1_softclip_conditions.tsv",sep="\t")
s=pd.read_csv(r/"fig1_softclip_identity_stability.tsv",sep="\t"); g=pd.read_csv(r/"fig1_softclip_category_stability.tsv",sep="\t")
e=pd.read_csv(r/"fig1_softclip_representative_examples.tsv",sep="\t")
assert len(p)==176 and p.track_id.tolist()==list(range(176))
assert set(c.condition)=={"canonical_hard","soft_same_threshold","soft_half_threshold","soft_double_threshold","no_clipping"}
canon=c.set_index("condition").loc["canonical_hard"]; soft=c.set_index("condition").loc["soft_same_threshold"]
assert np.isclose(canon.best_match_mean,0.18533536401867126,atol=1e-14)
assert np.isclose(canon.best_match_median,0.17909488838736262,atol=1e-14)
assert np.isclose(soft.best_match_mean,0.16100086711607397,atol=1e-14)
assert np.isclose(soft.best_match_median,0.1560550787635151,atol=1e-14)
o=s[(s.condition=="soft_same_threshold")&(s.group_type=="overall")].iloc[0]
assert (o.rank1_retained_count,o.same_top3_set_count,o.any_canonical_top3_retained_count)==(143,106,176)
assert int((p.soft_same_threshold_rank1_identity_changed&p.soft_same_threshold_same_top3_set).sum())==12
cg=g[g.condition=="canonical_hard"].sort_values("rank_by_mean").category.tolist()
sg=g[g.condition=="soft_same_threshold"].sort_values("rank_by_mean").category.tolist()
assert cg==sg==["Accessibility","Active histone","Repressive histone","Transcription"]
a=json.load(open(r/"fig1_softclip_associations.json")); assert a["margin_identity_association"]["changed_count"]==33
assert len(e)==5 and e.example_role.nunique()==5
assert len(list(r.glob("representative_*.svg")))==5 and len(list(r.glob("representative_*.pdf")))==5
print("PASS: canonical reproduction outputs, five conditions, identity/top-3 stability, categories, margins, and representative plots validated")
