from pathlib import Path
import hashlib,json,xml.etree.ElementTree as E
r=Path(__file__).resolve().parent;p=r.parent/'publication_figures_20261004_fig1_polish_v2'
for f,h in json.loads((r/'parent_hashes.json').read_text()).items():assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h
for f in (p/'source_data').iterdir():
 if f.name!='.uuid':assert f.read_bytes()==(r/'source_data'/f.name).read_bytes()
for f in ['plotted_best_match_values.tsv','best_match_summary.tsv','panels/Fig1b.svg','panels/Fig1d.svg']:assert (r/f).read_bytes()==(p/f).read_bytes()
def elems(path,tag):return [e for e in E.parse(path).getroot().iter() if e.tag.endswith('}'+tag)]
a=p/'panels/Fig1c.svg';b=r/'panels/Fig1c.svg'
for tag in ['circle','line','polyline']:
 assert [e.attrib for e in elems(a,tag)]==[e.attrib for e in elems(b,tag)],tag
old=elems(a,'polygon');new=elems(b,'polygon');assert len(new)==len(old)+2
assert [e.attrib for e in old]==[e.attrib for e in new[:len(old)]]
def labels(path):return {''.join(e.itertext()):e.attrib for e in elems(path,'text')}
x=labels(a);y=labels(b)
for key,val in x.items():
 if not key.startswith('Best matches:'):assert y[key]==val,key
la=labels(p/'panels/Fig1a.svg');lb=labels(r/'panels/Fig1a.svg')
gap0=float(la['Shuffled']['y'])-float(la['Observed']['y']);gap1=float(lb['Shuffled']['y'])-float(lb['Observed']['y']);assert gap1>gap0
result=dict(status='PASS',sources_and_parent_unchanged=True,b_d_svg_byte_identical=True,c_data_polygons_points_lines_and_labels_exact_positions_unchanged=True,added_schematic_key_polygons=2,a_legend_label_gap_pt_before=gap0,a_legend_label_gap_pt_after=gap1)
(r/'validation.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
