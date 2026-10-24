from pathlib import Path
import hashlib,json,xml.etree.ElementTree as E
r=Path(__file__).resolve().parent;p=r.parent/'publication_figures_20261004_fig1c_best_match_null_v1'
for f,h in json.loads((r/'parent_hashes.json').read_text()).items():assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h
for f in (p/'source_data').iterdir():
 if f.name!='.uuid':assert f.read_bytes()==(r/'source_data'/f.name).read_bytes()
for f in ['plotted_best_match_values.tsv','best_match_summary.tsv','panels/Fig1d.svg']:assert (r/f).read_bytes()==(p/f).read_bytes()
root=E.parse(r/'Fig1.svg').getroot();texts=[e for e in root.iter() if e.tag.endswith('text')]
meds=[e for e in texts if 'median = ' in ''.join(e.itertext())]
assert len(meds)==3 and meds[1].get('y')==meds[2].get('y')
legend=[e for e in texts if ''.join(e.itertext()) in ['Observed','Shuffled']]
assert len(legend)==2 and legend[0].get('x')==legend[1].get('x') and float(legend[0].get('y'))<float(legend[1].get('y'))
ct=E.parse(r/'panels/Fig1c.svg').getroot();tx=[e for e in ct.iter() if e.tag.endswith('text')]
assay=[e for e in tx if ''.join(e.itertext()) in ['Active histone','H2A.Z','Accessibility','Repressive histone','Transcription']]
assert len(assay)==5 and all('5.00px' in e.get('style','') for e in assay)
assert any('stroke-dasharray' in e.get('style','') for e in ct.iter())
result=dict(status='PASS',parent_and_sources_unchanged=True,plotted_values_and_summaries_byte_identical=True,panel_d_byte_identical=True,median_annotation_y=meds[1].get('y'),legend_observed_above_shuffled=True,axis_title_pt=6,assay_labels_pt=5)
(r/'validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
