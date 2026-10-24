from pathlib import Path
import json,hashlib,xml.etree.ElementTree as E
r=Path(__file__).resolve().parent;p=r.parent/'publication_figures_20261004_fig1_legend_key_v3'
for f,h in json.loads((r/'parent_hashes.json').read_text()).items():assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h
for f in (p/'source_data').iterdir():
 if f.name!='.uuid':assert f.read_bytes()==(r/'source_data'/f.name).read_bytes()
for f in ['plotted_best_match_values.tsv','best_match_summary.tsv']+[f'panels/Fig1{k}.svg' for k in 'abd']:assert (r/f).read_bytes()==(p/f).read_bytes()
def elements(folder,tag):return [e for e in E.parse(folder/'panels/Fig1c.svg').getroot().iter() if e.tag.endswith('}'+tag)]
for tag in ['circle','polyline']:assert [e.attrib for e in elements(p,tag)]==[e.attrib for e in elements(r,tag)]
a=elements(p,'polygon');b=elements(r,'polygon');assert len(a)==len(b) and [e.attrib for e in a[:-2]]==[e.attrib for e in b[:-2]]
a=elements(p,'line');b=elements(r,'line');assert len(b)==len(a)+2 and [e.attrib for e in a]==[e.attrib for e in b[:len(a)]]
for e in elements(p,'text'):
 t=''.join(e.itertext())
 if t not in ['Shuffled','Observed']:
  matches=[q for q in elements(r,'text') if ''.join(q.itertext())==t];assert any(q.attrib==e.attrib for q in matches)
result=dict(status='PASS',parent_and_sources_unchanged=True,plotted_values_and_summaries_byte_identical=True,panels_abd_byte_identical=True,main_c_geometry_unchanged=True,only_two_key_shapes_labels_and_two_median_lines_changed=True)
(r/'validation.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
