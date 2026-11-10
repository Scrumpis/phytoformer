"""Independent plot-value, geometry, final-size typography and preservation checks."""
import re,json,xml.etree.ElementTree as ET
from prepare import *

def main():
    data=read(H/'source_data/PLOT_DATA.tsv');source=read(H/'source_data/FIGURE_SOURCE_VALUES.tsv')
    ns={'s':'http://www.w3.org/2000/svg'};point_checks=0;bar_checks=0;layout_results=[]
    geometry=json.loads((H/'verification/FIGURE_GEOMETRY.json').read_text());bars=json.loads((H/'verification/BAR_GEOMETRY.json').read_text())
    for row in source:
        task='genomewide_interval' if row['graphic']=='interval_bar' else 'region_AP'
        orig=next(r for r in data if r['mark']==row['mark'] and r['task']==task and r['metric']==row['metric'])
        assert float(row['value'])==float(orig['value'])
        assert row['source_file']==orig['source_file'] and row['source_selector']==orig['source_selector']
        expected=f"{100*float(orig['value']):.1f}%" if task=='genomewide_interval' else f"{float(orig['value']):.4f}"
        assert row['display']==expected
    def path_xy(node):
        p=node.find('s:path',ns);assert p is not None
        return np.array([float(x) for x in re.findall(r'[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?',p.attrib['d'])]).reshape(-1,2)
    for layout in ['A','B']:
        root=ET.parse(H/'figures'/f'Fig3c_{layout}.svg').getroot()
        width=float(root.attrib['width'].removesuffix('pt'));height=float(root.attrib['height'].removesuffix('pt'))
        assert abs(width-183/25.4*72)<1e-5 and abs(height-132/25.4*72)<1e-5
        elements=root.findall('.//s:text',ns);text=' '.join(e.text or '' for e in elements)
        sizes=[]
        for e in elements:
            style=e.attrib.get('style','');assert 'Arial' in style,(style,e.text)
            size=float(re.search(r'font-size:\s*([\d.]+)px',style).group(1));sizes.append(size);assert 5<=size<=8
            if size>7:assert (e.text or '')=='c'
        label=root.find(".//s:g[@id='panel_c']/s:text",ns);assert label.text=='c' and 'font-size: 8px' in label.attrib['style']
        for marker in ['0.8756','0.6246','0.6853','0.6382','0.1781','0.2122','0.6163','66.8%','73.0%','51.7%','38.6%',
            'Random-ranking AP reference','Genome-wide interval localization','29,994','29,987']:
            assert marker in text,(layout,marker)
        if layout=='B':assert '0.8524' in text and '0.6253' in text
        for spec in [r for r in geometry if r['layout']==layout]:
            node=root.find(f".//s:g[@id='{spec['gid']}']",ns);assert node is not None
            expected=np.array(spec['svg_xy'])
            if spec['kind']=='dot':actual=np.array([[float(u.attrib['x']),float(u.attrib['y'])] for u in node.findall('.//s:use',ns)])
            else:
                actual=path_xy(node)
                assert 'stroke-width: 0.25' in node.find('s:path',ns).attrib.get('style','')
            np.testing.assert_allclose(actual,expected,rtol=0,atol=2e-6);point_checks+=len(actual)
        for spec in [r for r in bars if r['layout']==layout]:
            node=root.find(f".//s:g[@id='{spec['gid']}']",ns);actual=path_xy(node);b=spec['svg_bounds']
            expected=np.array([[b['left'],b['bottom']],[b['right'],b['bottom']],[b['right'],b['top']],[b['left'],b['top']]])
            np.testing.assert_allclose(actual,expected,rtol=0,atol=2e-6);bar_checks+=1
        fonts=(H/'logs'/f'{layout}.pdffonts.txt').read_text();assert 'Arial' in fonts and 'Type 3' not in fonts
        for line in fonts.splitlines()[2:]:
            if line.strip():assert 'yes' in line
        assert len((H/'logs'/f'{layout}.pdfimages.txt').read_text().splitlines())==2
        info=(H/'logs'/f'{layout}.pdfinfo.txt').read_text();assert re.search(r'Pages:\s+1',info)
        w,h=map(float,re.search(r'Page size:\s+([\d.]+) x ([\d.]+)',info).groups())
        assert abs(w-183/25.4*72)<.01 and abs(h-132/25.4*72)<.01
        bounds=json.loads((H/'verification'/f'{layout}_TEXT_BOUNDS.json').read_text())
        assert all(5<=r['size_pt']<=8 for r in bounds)
        for r in bounds:assert -.02<=r['x0_pt']<r['x1_pt']<=width+.02 and -.02<=r['y0_pt']<r['y1_pt']<=height+.02,r
        # Flag actual text/text collisions at final publication size for manual inspection.
        collisions=[]
        for i,a in enumerate(bounds):
            for b in bounds[i+1:]:
                dx=min(a['x1_pt'],b['x1_pt'])-max(a['x0_pt'],b['x0_pt'])
                dy=min(a['y1_pt'],b['y1_pt'])-max(a['y0_pt'],b['y0_pt'])
                if dx>.25 and dy>.25:collisions.append(dict(a=a['text'],b=b['text'],overlap_pt=[dx,dy]))
        assert not collisions,(layout,collisions)
        layout_results.append(dict(layout=layout,width_mm=183,height_mm=132,text_sizes_pt=sorted(set(sizes)),
            hairline_pt=.25,text_collisions=len(collisions),text_clipping=False,PDF_Arial_embedded=True,PDF_raster_objects=0,
            SVG_editable_text=True,source_rows=sum(r['layout']==layout for r in source)))
    prep=json.loads((H/'verification/PREPARATION.json').read_text())
    for p in prep['protected']:assert seal(Path(p['path']))==p
    for r in read(H/'source_data/SOURCE_PROVENANCE.tsv'):assert sha(Path(r['path']))==r['sha256']
    dump(H/'verification/FINAL_VALIDATION.json',dict(status='PASS',layouts=layout_results,
        all_displayed_values_traced=len(source),SVG_line_dot_coordinate_checks=point_checks,SVG_bar_checks=bar_checks,
        positional_audit=json.loads((H/'verification/POSITIONAL_CONTROL_AUDIT.json').read_text()),
        protected=prep['protected'],new_performance_analysis=False,manuscript_unchanged=True))
    print('Final figure validation PASS:',len(source),'values;',point_checks,'line/dot points;',bar_checks,'bars; no text collisions',flush=True)

if __name__=='__main__':main()
