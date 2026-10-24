from pathlib import Path
import hashlib,json,xml.etree.ElementTree as E
r=Path(__file__).resolve().parent;p=r.parent/'publication_figures_20261004_fig1_key_alignment_v7'
for f,h in json.loads((r/'parent_hashes.json').read_text()).items():assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h
for f in ['plotted_best_match_values.tsv','best_match_summary.tsv']+[f'panels/Fig1{k}.svg' for k in 'abd']:assert (r/f).read_bytes()==(p/f).read_bytes()
def el(folder,tag):return [e for e in E.parse(folder/'panels/Fig1c.svg').getroot().iter() if e.tag.endswith('}'+tag)]
for tag in ['polygon','circle','line','polyline']:assert [e.attrib for e in el(p,tag)]==[e.attrib for e in el(r,tag)]
a=el(p,'text');b=el(r,'text');assert len(a)==len(b)
for x,y in zip(a,b):
 if ''.join(x.itertext()) not in ['Shuffled','Observed']:assert E.tostring(x)==E.tostring(y)
t={''.join(e.itertext()):e for e in b};left=t['Shuffled'];right=t['Observed'];assert left.get('text-anchor')=='end' and right.get('text-anchor','start')=='start'
textmid=(float(left.get('x'))+float(right.get('x')))/2
polys=el(r,'polygon')[-2:];xs=[[float(pair.split(',')[0]) for pair in e.get('points').split()] for e in polys];iconmid=(max(xs[0])+min(xs[1]))/2
assert abs(textmid-iconmid)<.011
result=dict(status='PASS',only_legend_text_alignment_changed=True,panels_abd_byte_identical=True,all_c_geometry_unchanged=True,text_gap_midpoint_pt=textmid,icon_gap_midpoint_pt=iconmid)
(r/'validation.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
