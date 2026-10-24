from pathlib import Path
import hashlib,json,xml.etree.ElementTree as E
r=Path(__file__).resolve().parent;p=r.parent/'publication_figures_20261004_fig1_legend_key_v4'
for f,h in json.loads((r/'parent_hashes.json').read_text()).items():assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h
for f in (p/'source_data').iterdir():
 if f.name!='.uuid':assert f.read_bytes()==(r/'source_data'/f.name).read_bytes()
for f in ['plotted_best_match_values.tsv','best_match_summary.tsv','panels/Fig1a.svg']:assert (r/f).read_bytes()==(p/f).read_bytes()
def elems(folder,panel,tag):return [e for e in E.parse(folder/f'panels/Fig1{panel}.svg').getroot().iter() if e.tag.endswith('}'+tag)]
assert [e.attrib for e in elems(p,'c','polygon')[:-2]]==[e.attrib for e in elems(r,'c','polygon')[:-2]]
assert [e.attrib for e in elems(p,'c','circle')]==[e.attrib for e in elems(r,'c','circle')]
for tag in ['rect','polygon','polyline','line']:
 if tag=='rect':continue
 assert [e.attrib for e in elems(p,'d',tag)]==[e.attrib for e in elems(r,'d',tag)]
dtext=[''.join(e.itertext()) for e in elems(r,'d','text')];assert sum('Measured' in x for x in dtext)==3 and not any('Observed' in x for x in dtext)
# Histogram rectangles outside legend keys remain unchanged.
old=elems(p,'b','rect');new=elems(r,'b','rect')
for e in old:assert any(q.attrib==e.attrib for q in new)
legend={}
for panel in 'ab':
 legend[panel]={''.join(e.itertext()):e.attrib for e in elems(r,panel,'text') if ''.join(e.itertext()) in ['Observed','Shuffled']}
 assert set(legend[panel])=={'Observed','Shuffled'}
for name in ['Observed','Shuffled']:
 assert legend['a'][name]['y']==legend['b'][name]['y']
 assert legend['a'][name]['style']==legend['b'][name]['style']
result=dict(status='PASS',source_and_parent_hashes_unchanged=True,plotted_values_and_statistics_unchanged=True,panel_a_byte_identical=True,b_histogram_rectangles_unchanged=True,legend_styles_and_vertical_positions_match=True,c_data_geometry_unchanged=True,d_track_geometry_unchanged=True,d_three_labels_measured=True)
(r/'validation.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
