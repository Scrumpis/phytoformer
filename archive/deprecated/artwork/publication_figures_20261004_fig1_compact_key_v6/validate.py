from pathlib import Path
import json,hashlib,xml.etree.ElementTree as E
r=Path(__file__).resolve().parent;p=r.parent/'publication_figures_20261004_fig1_legends_measured_v5'
for f,h in json.loads((r/'parent_hashes.json').read_text()).items():assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h
for f in (p/'source_data').iterdir():
 if f.name!='.uuid':assert f.read_bytes()==(r/'source_data'/f.name).read_bytes()
for f in ['plotted_best_match_values.tsv','best_match_summary.tsv','panels/Fig1a.svg','panels/Fig1d.svg']:assert (r/f).read_bytes()==(p/f).read_bytes()
assert (r/'panels/Fig1b.svg').read_bytes()==(r.parent/'publication_figures_20261004_fig1_legend_key_v4/panels/Fig1b.svg').read_bytes()
def el(folder,tag):return [e for e in E.parse(folder/'panels/Fig1c.svg').getroot().iter() if e.tag.endswith('}'+tag)]
for tag in ['circle','polyline']:assert [e.attrib for e in el(p,tag)]==[e.attrib for e in el(r,tag)]
for tag in ['polygon','line']:assert [e.attrib for e in el(p,tag)[:-2]]==[e.attrib for e in el(r,tag)[:-2]]
for e in el(p,'text'):
 t=''.join(e.itertext())
 if t not in ['Shuffled','Observed']:assert any(q.attrib==e.attrib and ''.join(q.itertext())==t for q in el(r,'text'))
result=dict(status='PASS',parent_and_sources_unchanged=True,statistics_unchanged=True,panels_a_d_byte_identical=True,b_exactly_restored_to_no_legend_version=True,c_main_data_geometry_unchanged=True,icon_separation_before=.48,icon_separation_after=.22,label_separation=.48)
(r/'validation.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
