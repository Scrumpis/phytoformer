"""Independent check of rendered values, exact PR functions and unchanged a/b."""
from pathlib import Path
import json,re,itertools,hashlib
import xml.etree.ElementTree as E
import numpy as np
from PIL import Image
H=Path(__file__).resolve().parents[1];NS={'s':'http://www.w3.org/2000/svg'};E.register_namespace('',NS['s'])
def main():
    assert json.loads((H/'verification/NUMERICAL_CHECK.json').read_text())['status']=='PASS'
    d=json.loads((H/'results/SUMMARY.json').read_text());build=json.loads((H/'verification/BUILD.json').read_text())
    source=E.parse(H/'source_data/BASE_ASSEMBLY.svg').getroot();outside_objects=[E.tostring(n) for n in source if n.get('id')!='revised_panel_c']
    ref=np.asarray(Image.open(H/'source_data/BASE_ASSEMBLY.png').convert('RGBA'));hh,ww=ref.shape[:2]
    x=(np.arange(ww)+.5)/(450/72);y=(np.arange(hh)+.5)/(450/72);outside=(x[None,:]<354)|(y[:,None]<140)
    results=[]
    for kind in ['PR','AP']:
        full=E.parse(H/f'figures/Fig3_{kind}.svg').getroot();assert full.get('viewBox')==source.get('viewBox')
        assert [E.tostring(n) for n in full if n.get('id')!='revised_panel_c']==outside_objects
        actual=np.asarray(Image.open(H/f'figures/Fig3_{kind}.png').convert('RGBA'));assert actual.shape==ref.shape
        changed=int(np.any(actual!=ref,axis=2)[outside].sum());assert changed==0,(kind,changed)
        for variant in ['standalone','inset']:
            checks=[]
            stem=f'Fig3c_{kind}'+('_inset' if variant=='inset' else '');root=E.parse(H/f'figures/{stem}.svg').getroot()
            w,h=list(map(float,root.get('viewBox').split()))[2:]
            if variant=='standalone':assert abs(w/72*25.4-89)<1e-10
            texts=[''.join(n.itertext()) for n in root.findall('.//s:text',NS)];content=' '.join(texts)
            assert 'Marked' not in content and 'Unmarked' not in content and 'Measured' not in content and 'Position mean' not in content and 'Position max' not in content
            assert '0.8756' in content and '0.6246' in content and '0.6853' in content and '0.2122' in content
            b=json.loads((H/f'verification/TEXT_{kind}_{variant}.json').read_text());collisions=[]
            for z in b:assert z['size']>=5 and z['left']>=0 and z['right']<=w+.01 and z['top']>=0 and z['bottom']<=h+.01,z
            for a,z in itertools.combinations(b,2):
                dx=min(a['right'],z['right'])-max(a['left'],z['left']);dy=min(a['bottom'],z['bottom'])-max(a['top'],z['top'])
                if dx>.25 and dy>.25:collisions.append([a['text'],z['text'],dx,dy])
            assert not collisions,collisions
            assert all(n.get('font-family')=='Arial' for n in root.findall('.//s:text',NS))
            if kind=='AP':
                x0=55 if variant=='inset' else 62;x1=w-12
                for m,data in d.items():
                    for key,value in [('model',data['AP']['model_mean']),('control',data['AP'][data['selected_control']]),('prevalence',data['prevalence'])]:
                        g=root.find(f'.//*[@id="{m}_{key}"]',NS);xx=float(g.get('cx') if key!='prevalence' else g.get('x1'))
                        assert abs(xx-(x0+(x1-x0)*value))<1e-10
                        label=root.find(f'.//s:text[@id="{m}_{key}_'+('label' if key=='prevalence' else 'value')+'"]',NS)
                        assert f'{value:.4f}' in label.text
            else:
                geo=json.loads((H/f'source_data/PLOT_GEOMETRY_PR_{variant}.json').read_text())
                for g in geo:
                    m=g['mark'];z=np.load(H/f'results/{m}_PLOT_PR.npz');dr=np.diff(z['recall_edges'])
                    for key,metric in [('model_precision','model_mean'),('control_precision',d[m]['selected_control'])]:
                        node=root.find(f'.//s:path[@id="{m}_{key}"]',NS)
                        pts=np.array(list(map(float,re.findall(r'-?\d+(?:\.\d+)?',node.get('d'))))).reshape(-1,2)
                        rr=(pts[:,0]-g['x0'])/(g['x1']-g['x0']);pp=(g['y1']-pts[:,1])/(g['y1']-g['y0'])
                        assert np.max(np.abs([rr[0],pp[0]-1,rr[-1]-1,pp[-1]-d[m]['prevalence']]))<2e-9
                        delta=np.diff(rr);assert delta.min()>-1e-9
                        area=float(np.dot(delta,pp[1:]));assert abs(area-d[m]['AP'][metric])<1e-8
                        ii=np.flatnonzero(delta>1e-10);right=rr[ii+1];vals=pp[ii+1]
                        mids=(z['recall_edges'][:-1]+z['recall_edges'][1:])/2
                        rendered=vals[np.searchsorted(right,mids,side='left')]
                        np.testing.assert_allclose(rendered,z[key],rtol=0,atol=2e-8)
                        checks.append(dict(mark=m,curve=key,rendered_area=area,recomputed_AP=d[m]['AP'][metric],all_step_intervals_match=True))
            results.append(dict(candidate=kind,variant=variant,text_objects=len(texts),text_characters=sum(map(len,texts)),font_sizes=sorted({q['size'] for q in b}),text_collisions=collisions,
                changed_pixels_outside_c=changed,PR_checks=checks if kind=='PR' else [],no_schematics=True))
    (H/'verification/FIGURE_CHECK.json').write_text(json.dumps(dict(status='PASS',candidates=results,canvas_preserved=True,a_b_identical=True),indent=2)+'\n')
    print('PASS values, exact rendered PR areas/functions, text/font bounds and unchanged a/b for both candidates')
if __name__=='__main__':main()
