#!/usr/bin/env python3
import json
from pathlib import Path
import pandas as pd

out=Path(__file__).resolve().parent/'clipping_equivalence_audit_20260827'
required=['README.md','preprocessing_provenance.md','chip_old_vs_new_equivalence.tsv','chip_threshold_sensitivity.tsv','chip_loss_sensitivity.tsv','chip_prediction_sensitivity.tsv','chip_zero_shot_sensitivity.tsv','atac_threshold_sensitivity.tsv','cage_threshold_sensitivity.tsv','clipping_equivalence_summary.md','provenance.json','audit.log']
assert all((out/x).exists() for x in required)
p=json.loads((out/'provenance.json').read_text()); assert p['representation_validation']['new_equals_64_times_old_max_abs_error']==0
e=pd.read_csv(out/'chip_historical_equivalence_criteria.tsv',sep='\t'); assert (e.loc[e.criterion=='exact_hard_transform_equivalence','new_threshold']==2048).all()
c=pd.read_csv(out/'chip_threshold_sensitivity.tsv',sep='\t'); agg=c[c.scope.eq('all_tracks')]; assert {'64','128','256','384','512','608','unclipped'}<=set(agg.threshold.astype(str))
z=pd.read_csv(out/'chip_zero_shot_sensitivity.tsv',sep='\t'); assert len(z[z.row_type.eq('headline')])==7 and len(z[z.row_type.eq('track')])==7*109
pr=pd.read_csv(out/'chip_prediction_sensitivity.tsv',sep='\t'); assert pr.track_index.nunique()==109
assert pd.read_csv(out/'atac_threshold_sensitivity.tsv',sep='\t').query("scope=='track'").track_index.nunique()==64
assert pd.read_csv(out/'cage_threshold_sensitivity.tsv',sep='\t').query("scope=='track'").track_index.nunique()==3
print('CLIPPING EQUIVALENCE AUDIT VALIDATION PASS')
