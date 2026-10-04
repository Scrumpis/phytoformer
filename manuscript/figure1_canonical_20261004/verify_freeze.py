from pathlib import Path
import hashlib,json
import numpy as np,pandas as pd
R=Path(__file__).resolve().parent;repo=R.parents[1]
read=lambda p:pd.read_csv(p,sep='\t',float_precision='round_trip')
manifest=json.loads((repo/'CANONICAL_MANUSCRIPT_FIG1.json').read_text())
for f,h in manifest['figure_files'].items():assert hashlib.sha256((R/f).read_bytes()).hexdigest()==h
for line in (R/'SHA256SUMS').read_text().splitlines():
 h,f=line.split('  ',1);assert hashlib.sha256((R/f).read_bytes()).hexdigest()==h,f
b=read(R/'source_data/fig1_best_matches_by_plant_category.tsv').sort_values('plant_target_index');z=read(R/'source_data/fig1_shuffled_best_matches.tsv').sort_values('plant_target_index')
for name,values in [('fig1_pairwise_metrics.tsv',b.best_pearson),('fig1_shuffled_pairwise_metrics.tsv',z.shuffled_best_pearson)]:
 t=read(R/'source_data'/name);assert len(t)==935088 and not t.duplicated(['targ_idx','pred_idx']).any()
 assert (t.groupby('targ_idx').size()==5313).all()
 assert np.array_equal(t.groupby('targ_idx').pearson.max(),values)
a=read(R/'FIG1C_ASSAY_IDENTITY_ALL176.tsv');assert len(a)==176 and a.different_technology.sum()==71
eligible=a[a.in_panel_c];assert len(eligible)==175
assert eligible.broad_match_status.value_counts().to_dict()=={'different':143,'same':30,'unresolved':2}
print('PASS: frozen artwork and package hashes; exact observed/shuffled maxima; 176 assay records and audited counts.')
