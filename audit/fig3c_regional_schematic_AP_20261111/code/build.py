"""New Fig3 candidates: schematic of region evaluation + frozen AP results.

Layout-only computation in the documented Enformer image. No metric recomputation.
"""
from pathlib import Path
import csv, hashlib, json, math, re, shutil, copy
import xml.etree.ElementTree as ET
import numpy as np
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextToPath

H=Path(__file__).resolve().parents[1];R=H.parents[1]
AUD=R/'audit/fig3c_independent_publication_audit_20261110'
SVG='http://www.w3.org/2000/svg';ET.register_namespace('',SVG)
NS={'s':SVG};C={'H3K4me3':'#2E8B57','H3K27me3':'#7B3294'}
W,HEIGHT=510.24,470.55;SLOT=(354.,140.,156.24,330.55)
MARKS=['H3K4me3','H3K27me3']
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):
    with p.open() as f:return list(csv.DictReader(f,delimiter='\t'))
def dump(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
def table(p,rows):
    with p.open('w') as f:
        keys=list(dict.fromkeys(k for r in rows for k in r))
        # Named fields are unchanged; keep a populated value at the end and emit
        # LF so optional AP-only/curve-only fields do not create trailing whitespace.
        if 'value' in keys:keys=[k for k in keys if k!='value']+['value']
        writer=csv.DictWriter(f,keys,delimiter='\t',lineterminator='\n');writer.writeheader();writer.writerows(rows)
def tag(t):return '{'+SVG+'}'+t
def add(parent,t,**a):return ET.SubElement(parent,tag(t),{k.replace('_','-'):str(v) for k,v in a.items()})
class Drawing:
    def __init__(self,layout,ap):
        self.layout=layout;self.ap=ap;self.labels=[];self.metrics=[]
        self.root=ET.Element(tag('svg'),dict(width='156.24pt',height='330.55pt',viewBox='0 0 156.24 330.55'))
        self.root.set('data-layout',layout);self.root.set('data-evaluation','annotation-defined region ranking; schematic illustrative only')
        add(self.root,'rect',x=0,y=0,width=156.24,height=330.55,fill='white')
    def text(self,x,y,s,size=5,anchor='start',color='#222222',weight='normal',rotation=None,gid=None,background=False):
        prop=FontProperties(fname=str(R/'plots'/('ArialBold.ttf' if weight=='bold' else 'arial.ttf')),size=size)
        w,h,desc=TextToPath().get_text_width_height_descent(s,prop,False)
        left=x-({'start':0,'middle':w/2,'end':w}[anchor]);top=y-h+desc
        if background:add(self.root,'rect',x=left-.7,y=top-.6,width=w+1.4,height=h+1.2,fill='white')
        a=dict(x=x,y=y,fill=color,font_family='Arial',font_size=size,text_anchor=anchor,font_weight=weight)
        if rotation:a['transform']=f'rotate({rotation} {x} {y})'
        if gid:a['id']=gid
        node=add(self.root,'text',**a);node.text=s
        self.labels.append(dict(text=s,size_pt=size,x=x,y=y,left=left,right=left+w,top=top,bottom=y+desc,rotation=rotation,gid=gid))
        return node
    def line(self,x1,y1,x2,y2,color='#777777',width=.25,dash=None,gid=None,**data):
        a=dict(x1=x1,y1=y1,x2=x2,y2=y2,stroke=color,stroke_width=width)
        if dash:a['stroke_dasharray']=dash
        if gid:a['id']=gid
        for k,v in data.items():a['data_'+k]=v
        return add(self.root,'line',**a)
    def axis(self,x0,x1,y,ticks,title_y=None):
        self.line(x0,y,x1,y,color='black',width=.4)
        for v in ticks:
            x=x0+(x1-x0)*v;self.line(x,y,x,y+2,color='black')
            self.text(x,y+8,format(v,'.1f') if v else '0',anchor='middle')
        if title_y:self.text((x0+x1)/2,title_y,'Average precision',size=5.7,anchor='middle')
    def lollipop(self,mark,metric,label,x0,x1,y,above=False,label_x=None):
        value=self.ap[mark][metric];xx=x0+(x1-x0)*value;col=C[mark] if metric=='model_mean' else '#858585'
        gid=mark+'_'+metric
        self.line(x0,y,xx,y,color=col,gid=gid+'_stem',mark=mark,metric=metric,value=f'{value:.17g}')
        add(self.root,'circle',cx=xx,cy=y,r=1.45,fill=col,id=gid+'_dot',data_value=f'{value:.17g}')
        if label_x is not None:self.text(label_x,y+1.65,label,size=5.0)
        self.text(xx if above else xx+2.5,y-4 if above else y+1.65,f'{value:.4f}',anchor='middle' if above else 'start',gid=gid+'_value',background=True)
        self.metrics.append(dict(layout=self.layout,task='region_AP',mark=mark,metric=metric,value=value,x=xx,y=y))
    def null(self,mark,x0,x1,top,bottom,label_y,compact=False):
        val=self.ap[mark]['prevalence'];xx=x0+(x1-x0)*val
        self.line(xx,top,xx,bottom,color='#AAAAAA',width=.25,dash='1.3 1.5',gid=mark+'_AP_reference',value=f'{val:.17g}')
        self.text((x0+x1)/2 if compact else xx,label_y,('Random ' if compact else 'Random AP ')+f'{val:.4f}',anchor='middle',color='#777777',gid=mark+'_AP_reference_label')
        self.metrics.append(dict(layout=self.layout,task='region_AP',mark=mark,metric='prevalence',value=val,x=xx,y=top))
    def arrow(self,x1,y1,x2,y2,color='#777777'):
        self.line(x1,y1,x2,y2,color=color)
        dx=x2-x1;dy=y2-y1;norm=math.hypot(dx,dy);ux=dx/norm;uy=dy/norm
        add(self.root,'polyline',points=f'{x2-2*ux+uy},{y2-2*uy-ux} {x2},{y2} {x2-2*ux-uy},{y2-2*uy+ux}',fill='none',stroke=color,stroke_width=.3)
    def region_example(self,mark,left,right,track_top,gene_y):
        """Illustrative single + strand gene, not real data or scaled coordinates."""
        col=C[mark];span=right-left
        start=left+.28*span if mark=='H3K4me3' else left+.10*span
        end=right-.05*span
        tss=start
        lo,hi=(tss-.20*span,tss+.20*span) if mark=='H3K4me3' else (start,end)
        add(self.root,'rect',x=lo,y=track_top-1,width=hi-lo,height=gene_y-track_top+4,
            fill=col,fill_opacity=.10,data_role='annotation_region',data_mark=mark,
            data_kind='TSS_plus_minus_2000' if mark=='H3K4me3' else 'entire_gene_body',
            data_tss=tss,data_gene_start=start,data_gene_end=end)
        # Stylized continuous prediction, never bin classification or observed data.
        profile=([.06,.08,.11,.15,.22,.54,.85,.55,.29,.22,.33,.61,.65,.38,.16,.12,.08] if mark=='H3K4me3' else [.06,.13,.42,.63,.72,.74,.72,.77,.75,.70,.73,.71,.63,.58,.45,.23,.08])
        pts=[(left+span*i/(len(profile)-1),track_top+12*(1-v)) for i,v in enumerate(profile)]
        add(self.root,'polyline',points=' '.join(f'{x:.5f},{y:.5f}' for x,y in pts),fill='none',stroke=col,stroke_width=.55,
            data_role='illustrative_prediction',data_mark=mark)
        self.line(start,gene_y,end,gene_y,color='#555555',width=.35)
        for a,b in [(0,.12),(.40,.53),(.82,.95)]:
            add(self.root,'rect',x=start+a*(end-start),y=gene_y-1.8,width=(b-a)*(end-start),height=3.6,fill='#686868')
        self.arrow(start,gene_y-7,start+7,gene_y-7,color='#555555')
        if mark=='H3K4me3':
            self.line(tss,gene_y+3,tss,gene_y+6,color=col)
            self.text(tss,gene_y+13,'TSS',anchor='middle',color='#555555')
        add(self.root,'g',data_role='region_mean',data_mark=mark,data_aggregation='covered_base_weighted_mean',data_unit='gene_associated_region')
        return (lo+hi)/2
    def ranking_example(self,x,y,small=False):
        """Paired scores/independent labels; lengths are not measurements."""
        if small:
            sx,labx=x,x+34
            self.text(sx,y,'Scores',size=5)
            self.text(labx,y,'Labels',anchor='middle')
            widths=[19,13,7];ys=[y+10,y+18,y+26]
        else:
            sx,labx=x,x+65
            self.text(sx,y,'Rank per mark',size=5)
            self.text(labx,y,'Observed label',anchor='middle')
            widths=[30,21,12];ys=[y+12,y+22,y+32]
        for i,(length,yy,label) in enumerate(zip(widths,ys,['+','−','+'])):
            add(self.root,'rect',x=sx,y=yy-3,width=length,height=2.6,fill='#888888',data_role='illustrative_ranked_region_score',data_rank=i+1)
            self.text(labx,yy,label,anchor='middle',color='#555555',gid=f'{self.layout}_label_{x}_{i}')
        # Labels originate in independent experimental peaks, not in model scores.
        add(self.root,'g',data_role='independent_observed_labels',data_positive='at_least_128_eligible_bp_in_experimental_peak_core_union')
        if not small:
            self.arrow(labx+10,ys[1]-1,labx+18,ys[1]-1)
            self.text(labx+22,ys[1]+.5,'AP',size=5.5)
    def layout_A(self):
        self.text(1.97,8.58,'c',size=7,weight='bold',gid='panel_c')
        for i,mark in enumerate(MARKS):
            center=39+i*78
            self.text(center,23,mark,size=5.8,anchor='middle',color=C[mark])
            self.text(center,34,'TSS ±2 kb' if i==0 else 'Gene body',anchor='middle')
            self.text(center,45,'Predicted signal',anchor='middle',color='#666666')
            meanx=self.region_example(mark,7+i*78,71+i*78,50,75)
            self.arrow(meanx,92,meanx,99)
            self.text(center,108,'Region mean',anchor='middle')
            self.arrow(center,111,59,121)
        self.ranking_example(43,132)
        for i,mark in enumerate(MARKS):
            x0=45+i*58;x1=x0+45;center=(x0+x1)/2
            self.text(center,188,mark,size=5.8,anchor='middle',color=C[mark])
            self.text(center,198,'29,994; 15 groups' if i==0 else '29,987; 28 groups',anchor='middle')
            self.null(mark,x0,x1,220,289,212,compact=True)
            for metric,y in [('model_mean',235),('position_mean',259),('position_max',283)]:self.lollipop(mark,metric,'',x0,x1,y,above=True)
            self.axis(x0,x1,303,[0,.5,1])
        self.text(2,236.65,'Phytoformer')
        self.text(2,260.65,'Position mean');self.text(2,284.65,'Position max')
        self.text(99,326.16,'Average precision',size=5.7,anchor='middle')
    def layout_B(self):
        self.text(1.97,8.58,'c',size=7,weight='bold',gid='panel_c')
        for i,mark in enumerate(MARKS):
            off=i*160
            self.text(7,24+off,mark,size=5.8,color=C[mark])
            self.text(7,35+off,'TSS ±2 kb' if i==0 else 'Gene body')
            self.text(125,24+off,'29,994; 15 groups' if i==0 else '29,987; 28 groups',anchor='middle')
            meanx=self.region_example(mark,7,55,43+off,65+off)
            self.arrow(meanx,80+off,meanx,85+off)
            self.text(30,94+off,'Region mean',anchor='middle')
            self.ranking_example(7,106+off,small=True)
            self.text(7,148+off,'Rank → AP',color='#555555')
            x0,x1=103,148
            self.null(mark,x0,x1,55+off,124+off,44+off,compact=True)
            for metric,label,y in [('model_mean','Phytoformer',70),('position_mean','Position mean',94),('position_max','Position max',118)]:
                self.lollipop(mark,metric,label,x0,x1,y+off,above=True,label_x=63)
            self.axis(x0,x1,133+off,[0,.5,1])
        self.text(125,326.16,'Average precision',size=5.7,anchor='middle')

def main():
    out=H/'figures';assert not list(out.glob('*.svg')),'Preserve earlier renders before rebuilding'
    source=H/'source_data/AP_PRIMARY_SUMMARY.tsv'
    meta=json.loads((H/'source_data/RECONSTRUCTION.json').read_text())['baselines']
    assert [(meta[m]['n'],meta[m]['positive']) for m in MARKS]==[(29994,18486),(29987,6364)]
    ap={m:{r['scoring']:float(r['mean']) for r in read(source) if r['mark']==m} for m in MARKS}
    expected={'H3K4me3':[.8756,.6853,.6382,.6163],'H3K27me3':[.6246,.1781,.2122,.2122]}
    for m in MARKS:assert [round(ap[m][k],4) for k in ['model_mean','position_mean','position_max','prevalence']]==expected[m]
    original=ET.parse(H/'source_data/BASE_ASSEMBLY.svg').getroot()
    assert original.get('viewBox')=='0 0 510.24 470.55'
    inner=original.findall('.//s:svg/s:g',NS)[0];assert len(inner)==232
    assert ''.join(inner[172].itertext()).strip()=='b' and ''.join(inner[231].itertext()).strip()=='c'
    preserved=[ET.tostring(n) for n in list(inner)[:173]]
    for n in list(inner)[173:]:inner.remove(n)
    for layout in ['A','B']:
        d=Drawing(layout,ap);getattr(d,'layout_'+layout)()
        ET.ElementTree(d.root).write(out/f'Fig3c_{layout}.svg',encoding='utf-8',xml_declaration=True)
        assembled=copy.deepcopy(original);keep=assembled.findall('.//s:svg/s:g',NS)[0]
        assert [ET.tostring(n) for n in keep]==preserved
        group=add(assembled,'g',id='revised_panel_c',transform='translate(354 140)')
        for child in d.root:group.append(copy.deepcopy(child))
        ET.ElementTree(assembled).write(out/f'Fig3_{layout}.svg',encoding='utf-8',xml_declaration=True)
        table(H/f'source_data/PLOTTED_VALUES_{layout}.tsv',d.metrics)
        dump(H/f'verification/TEXT_BOUNDS_{layout}.json',d.labels)
    paths=[(p,'byte-preserved source snapshot') for p in sorted((H/'source_data').glob('BASE_ASSEMBLY.*'))]
    paths += [(source,'frozen independently verified AP summary'),(AUD/'results/AP_SUMMARY.tsv','upstream source identity'),
        (H/'source_data/ANALYSIS_COMMON.py','snapshot of actual region scoring implementation'),
        (H/'source_data/ANALYSIS_ANALYZE.py','snapshot of actual labels and group aggregation'),
        (H/'source_data/RECONSTRUCTION.json','independently verified region counts and baseline mechanisms'),
        (R/'plots/arial.ttf','Arial regular'),(R/'plots/ArialBold.ttf','Arial bold')]
    table(H/'source_data/SOURCE_PROVENANCE.tsv',[dict(path=str(p),role=role,bytes=p.stat().st_size,sha256=sha(p)) for p,role in paths])
    dump(H/'verification/BUILD.json',dict(status='PASS',canvas_pt=[W,HEIGHT],canvas_mm=[W/72*25.4,HEIGHT/72*25.4],
        c_slot_pt=list(SLOT),c_label_global_pt=[355.97,148.58],c_label_size_pt=7,unchanged_ab_subtrees=173,
        unchanged_ab_digest=hashlib.sha256(b''.join(preserved)).hexdigest(),canvas_expanded=False,a_b_rescaled=False,new_analysis=False,
        schematic='Illustrative annotation-defined regions, continuous predictions, region means, independent experimental labels and ranking AP; not to scale',
        label_rule='>=128 eligible bp overlap with union of independent input-controlled replicate-concordant peak cores',
        model_score='eligible-base-weighted region mean',rank_unit='one equal-weight gene-associated region',
        removed=['enrichment curves','interval precision/recall','decorative plot titles']))
    print('PASS built A/B: schematic + frozen AP only; exact canvas/c slot/a-b vectors preserved')
if __name__=='__main__':main()
