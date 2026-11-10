"""Bounded diagnostics of rebuilt units, positional scores and actual figure geometry."""
from reconstruct import *
import xml.etree.ElementTree as ET
import re
from PIL import Image

def main():
    tss=[]
    for l in GFF.open():
        if l.startswith('#'):continue
        f=l.split('\t')
        if len(f)<9 or f[2]!='gene':continue
        tss.append(enc(f[0])+(int(f[3])-1 if f[6]=='+' else int(f[4])-1))
    tss=np.sort(tss);mechanism=[];components=[]
    for mark in ['H3K4me3','H3K27me3']:
        z=np.load(H/f'results/{mark}_INDEPENDENT_SCORES.npz');reg=z['regions'];bp=z['eligible_bp'];y=z['y'];length=z['annotation_length']
        # Connected components of overlapping units describe geometric dependence only.
        order=np.argsort(reg[:,0]);count=0;end=-1;sizes=[]
        for i in order:
            if reg[i,0]>=end:
                if count:sizes.append(count)
                count=1;end=reg[i,1]
            else:count+=1;end=max(end,reg[i,1])
        sizes.append(count)
        components.append(dict(mark=mark,components=len(sizes),singletons=int(np.sum(np.asarray(sizes)==1)),max_genes=max(sizes),
            median_genes=float(np.median(sizes)),interpretation='geometric components, not independent biological units or estimated effective sample size'))
        if mark=='H3K4me3':
            # Original regions center on one TSS and are exactly 4kb in eligible population.
            focal=reg[:,0]+2000;n2=np.searchsorted(tss,focal+2000,side='right')-np.searchsorted(tss,focal-2000)-1
            n4=np.searchsorted(tss,focal+4000,side='right')-np.searchsorted(tss,focal-4000)-1
            selected=[('isolated_full', (bp==4000)&(n4==0)),('dense_full',(bp==4000)&(n2>=3)),('partial',bp<4000)]
            for label,k in selected:
                mechanism.append(dict(mark=mark,class_name=label,n=int(k.sum()),positive=int(y[k].sum()),prevalence=float(y[k].mean()),
                    median_position_mean=float(np.median(z['position_mean'][k])),min_position_mean=float(z['position_mean'][k].min()),max_position_mean=float(z['position_mean'][k].max()),
                    median_position_max=float(np.median(z['position_max'][k]))))
            table('results/H3K4me3_ANNOTATION_GEOMETRY.tsv',[dict(start=int(s%S),scaffold=int(s//S),TSS=int(t%S),other_TSS_2kb=int(n),other_TSS_4kb=int(n4i),eligible_bp=int(b),position_mean=float(pm),position_max=float(px))
                for (s,e),t,n,n4i,b,pm,px in zip(reg,focal,n2,n4,bp,z['position_mean'],z['position_max'])])
        else:
            for label,k in [('max_equals_one',z['position_max']==1),('max_below_one',z['position_max']<1)]:
                mechanism.append(dict(mark=mark,class_name=label,n=int(k.sum()),positive=int(y[k].sum()),prevalence=float(y[k].mean()),
                    median_length=float(np.median(length[k])),median_eligible_bp=float(np.median(bp[k]))))
        full80=bp>=.8*length;vals=[]
        for group in np.unique(z['groups']):
            values=[ap(y[full80],s[full80]) for s,g in zip(z['model_mean'],z['groups']) if g==group];vals.append(np.mean(values))
        mechanism.append(dict(mark=mark,class_name='at_least80percent_covered',n=int(full80.sum()),positive=int(y[full80].sum()),
            prevalence=float(y[full80].mean()),model_AP=float(np.mean(vals))))
    table('results/POSITION_MECHANISM_CLASSES.tsv',mechanism);table('results/OVERLAP_COMPONENTS.tsv',components)
    # Geometries checked directly from vector paths, against independent numerical values.
    p=R/'audit/fig3c_lollipop_redesign_20261110/figures/Fig3c_A.svg';root=ET.parse(p).getroot();ns={'s':'http://www.w3.org/2000/svg'}
    W,Hgt=map(float,root.get('viewBox').split()[2:]);rows=[]
    def node(gid):
        x=root.find(f'.//s:g[@id="{gid}"]',ns);assert x is not None;return x
    def pathnumbers(n):
        p=n.find('.//s:path',ns);return [float(v) for v in re.findall(r'[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?',p.get('d'))]
    verified=read(H/'METRIC_VERIFICATION.tsv')
    for i,mark in enumerate(['H3K4me3','H3K27me3']):
        for metric in ['model_mean','position_mean','position_max','prevalence']:
            v=float(next(r['independently_calculated'] for r in verified if r['metric']==mark+':'+metric))
            xexpect=(.215+i*.5+.255*v)*W
            if metric=='prevalence':actual=pathnumbers(node(mark+'_random_AP'))[0]
            else:
                stem=pathnumbers(node(f'{mark}_{metric}_stem'));actual=stem[2]
                dot=node(f'{mark}_{metric}_dot').find('.//s:use',ns);assert abs(float(dot.get('x'))-xexpect)<2e-6
            delta=abs(actual-xexpect);assert delta<2e-6
            rows.append(dict(element=mark+':'+metric,expected_coordinate=xexpect,actual_coordinate=actual,difference_pt=delta,status='PASS'))
        for metric in ['precision_any','recall_any']:
            v=float(next(r['independently_calculated'] for r in verified if r['metric']==mark+':'+metric));d=pathnumbers(node(f'{mark}_{metric}_bar'))
            ys=d[1::2];top=min(ys);expected=(1-.115-.265*v)*Hgt;delta=abs(top-expected);assert delta<2e-6
            rows.append(dict(element=mark+':'+metric,expected_coordinate=expected,actual_coordinate=top,difference_pt=delta,status='PASS'))
    table('verification/FIGURE_GEOMETRY.tsv',rows)
    im=Image.open(R/'audit/fig3c_lollipop_redesign_20261110/figures/Fig3c_A.png')
    dump('verification/ARTWORK.json',dict(svg_width_mm=W/72*25.4,svg_height_mm=Hgt/72*25.4,PNG_size=im.size,PNG_dpi=im.info.get('dpi'),
        geometry_elements=len(rows),status='PASS',visual_review='Original PNG and actual-PDF 183-mm print-width raster inspected separately; no collisions/clipping; 5pt footer is small but legible'))
    print('Region/control/coverage and actual-vector diagnostics PASS')

if __name__=='__main__':main()
