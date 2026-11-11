"""Fig3c: paired conceptual genomic tracks + unchanged region AP results.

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
    def __init__(self,ap):
        self.layout="final";self.ap=ap;self.labels=[];self.metrics=[]
        self.root=ET.Element(tag('svg'),dict(width='156.24pt',height='330.55pt',viewBox='0 0 156.24 330.55'))
        self.root.set('data-layout','paired_prediction_experiment_tracks');self.root.set('data-evaluation','annotation-defined region ranking; schematic illustrative only')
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
        self.line(x0,y,x1,y,color='#333333',width=.3)
        for v in ticks:
            x=x0+(x1-x0)*v;self.line(x,y,x,y+2,color='#333333')
            self.text(x,y+9,format(v,'.1f') if v else '0',size=5.2,anchor='end' if v==1 else 'middle')
        if title_y:self.text((x0+x1)/2,title_y,'Average precision',size=5.2,anchor='middle')
    def lollipop(self,mark,metric,label,x0,x1,y,above=False,label_x=None):
        value=self.ap[mark][metric];xx=x0+(x1-x0)*value;col=C[mark] if metric=='model_mean' else '#858585'
        gid=mark+'_'+metric
        self.line(x0,y,xx,y,color=col,width=.3,gid=gid+'_stem',mark=mark,metric=metric,value=f'{value:.17g}')
        add(self.root,'circle',cx=xx,cy=y,r=1.55,fill=col,id=gid+'_dot',data_value=f'{value:.17g}')
        if label_x is not None:self.text(label_x,y+1.65,label,size=5.0)
        self.text(xx if above else xx+2.5,y-6.5 if above else y+1.65,f'{value:.4f}',size=5.8,anchor='middle' if above else 'start',gid=gid+'_value',background=True)
        self.metrics.append(dict(layout=self.layout,task='region_AP',mark=mark,metric=metric,value=value,x=xx,y=y))
    def paired_tracks(self,mark,x0,x1):
        """Two fictional regions with exact toy-bp geometry; no biological metrics."""
        col=C[mark];orange='#F28E1C';span=x1-x0;toy_span=20000
        def xx(bp):return x0+span*bp/toy_span
        if mark=='H3K4me3':
            genes=[(5000,9600),(15000,19600)];regions=[(3000,7000),(13000,17000)];cores=[(4600,6200)];seed=1741
        else:
            genes=[(2000,8500),(12000,18500)];regions=list(genes);cores=[(3000,7000)];seed=2727
        n=240;t=(np.arange(n)+.5)/n;rng=np.random.default_rng(seed)
        def gauss(mu,sigma,amp):return amp*np.exp(-.5*((t-mu)/sigma)**2)
        def gate(lo,hi):return 1/(1+np.exp(-(t-lo)/.025))/(1+np.exp((t-hi)/.025))
        if mark=='H3K4me3':
            predicted=.008+gauss(.263,.028,.95)+gauss(.320,.026,.55)+gauss(.76,.040,.36)+gauss(.53,.022,.12)
            measured=.005+gauss(.248,.026,.75)+gauss(.298,.035,.53)+gauss(.55,.025,.08)
        else:
            predicted=.008+gate(.10,.425)*(.75+.10*np.sin(43*t))+gate(.60,.925)*(.30+.06*np.cos(29*t))
            measured=.005+gate(.145,.37)*(.72+.08*np.cos(51*t))+gauss(.51,.024,.08)
        profiles=[]
        for role,envelope,base,height,color in [('prediction',predicted,73,25,col),('experimental',measured,107,23,orange)]:
            texture=rng.gamma(7.,1/7.,n);texture=np.convolve(np.pad(texture,1,mode='edge'),[.23,.54,.23],mode='valid')
            signal=envelope*texture+rng.gamma(.8,.006,n);signal=signal/max(signal)
            pts=[]
            for j,v in enumerate(signal):pts.extend([(x0+span*j/n,base-height*float(v)),(x0+span*(j+1)/n,base-height*float(v))])
            path='M '+' L '.join(f'{x:.5f} {y:.5f}' for x,y in pts)+f' L {x1} {base} L {x0} {base} Z'
            if role=='prediction':
                add(self.root,'path',d=path,fill='#B5B5B5',fill_opacity=.55,data_role='prediction_flanks',data_mark=mark)
                defs=add(self.root,'defs');clip=add(defs,'clipPath',id=mark+'_regions_clip')
                for lo,hi in regions:add(clip,'rect',x=xx(lo),y=46,width=xx(hi)-xx(lo),height=29)
                add(self.root,'path',d=path,fill=color,fill_opacity=.84,clip_path=f'url(#{mark}_regions_clip)',
                    data_role='illustrative_prediction',data_mark=mark,data_score_aggregation='eligible_base_weighted_region_mean')
            else:
                add(self.root,'path',d=path,fill=color,fill_opacity=.90,data_role='illustrative_experimental_signal',data_mark=mark,
                    data_label_source='independent_peak_cores_not_raw_signal_amplitude')
            profiles.append(dict(role=role,span_pt=[x0,x1],baseline_pt=base,height_pt=height))
        # Independently specified illustrative peak cores, not thresholds on either trace.
        for lo,hi in cores:
            add(self.root,'rect',x=xx(lo),y=115.5,width=xx(hi)-xx(lo),height=2.4,fill=orange,
                data_role='illustrative_experimental_core',data_mark=mark,data_start_bp=lo,data_end_bp=hi)
        examples=[]
        for k,((gs,ge),(lo,hi)) in enumerate(zip(genes,regions)):
            gy=132.;self.line(xx(gs),gy,xx(ge),gy,color='#606060',width=.25,role='gene_span',mark=mark,example=k)
            for a,b in [(0,.13),(.31,.44),(.64,.75),(.87,1.)]:
                es=gs+(ge-gs)*a;ee=gs+(ge-gs)*b
                add(self.root,'rect',x=xx(es),y=gy-1.4,width=xx(ee)-xx(es),height=2.8,fill='#606060',
                    data_role='exon',data_mark=mark,data_example=k)
            add(self.root,'rect',x=xx(lo),y=141,width=xx(hi)-xx(lo),height=2.3,fill=col,fill_opacity=.18,
                data_role='annotation_region',data_mark=mark,data_example=k,data_start_bp=lo,data_end_bp=hi,
                data_gene_start_bp=gs,data_gene_end_bp=ge,data_TSS_bp=gs)
            for bp in [lo,hi]:self.line(xx(bp),139.5,xx(bp),146,color='#777777',width=.25,role='annotation_boundary',mark=mark,example=k)
            core_overlap=sum(max(0,min(hi,b)-max(lo,a)) for a,b in cores)
            positive=core_overlap>=128
            self.text((xx(lo)+xx(hi))/2,155,'Marked' if positive else 'Unmarked',size=5.2,anchor='middle',color='#666666',gid=f'{mark}_observed_{k}')
            examples.append(dict(gene_bp=[gs,ge],TSS_bp=gs,region_bp=[lo,hi],region_span_pt=[xx(lo),xx(hi)],
                observed_label=int(positive),core_overlap_toy_bp=core_overlap,score_source='mean prediction over this region'))
        self.schematics.append(dict(mark=mark,illustrative=True,not_to_scale=True,fictional_coordinates=True,toy_span_bp=toy_span,seed=seed,
            signal_span_pt=[x0,x1],profiles=profiles,experimental_cores_bp=cores,examples=examples,
            label_rule='>=128 eligible bp in independent peak-core union; toy territory fully eligible',
            score_rule='eligible_base_weighted_region_mean; no AP computed for this illustration'))
    def compose(self):
        self.schematics=[]
        self.text(1.97,8.58,'c',size=7,weight='bold',gid='panel_c')
        for i,mark in enumerate(MARKS):
            x0=40+i*60;x1=x0+53;center=(x0+x1)/2
            self.text(center,24,mark,size=6.2,anchor='middle',color=C[mark],gid=mark+'_name')
            self.text(center,36,'TSS ±2 kb' if i==0 else 'Gene body',size=5.2,anchor='middle')
            self.paired_tracks(mark,x0,x1)
            val=self.ap[mark]['prevalence'];xx=x0+(x1-x0)*val
            self.line(xx,191,xx,300,color='#AAAAAA',width=.25,dash='1.3 1.5',gid=mark+'_AP_reference',value=f'{val:.17g}')
            self.text(xx,182,f'{val:.4f}',size=5.5,anchor='middle',color='#777777',gid=mark+'_AP_reference_label')
            self.metrics.append(dict(layout='final',task='region_AP',mark=mark,metric='prevalence',value=val,x=xx,y=191))
            for metric,y in [('model_mean',209),('position_mean',249),('position_max',289)]:self.lollipop(mark,metric,'',x0,x1,y,above=True)
            self.axis(x0,x1,309,[0,.5,1])
        self.text(2,60,'Predicted',size=5.2)
        self.text(2,68,'mean score',size=5,color='#666666')
        self.text(2,97,'Measured',size=5.2,color='#F28E1C')
        self.text(2,118,'Peak cores',size=5.2,color='#F28E1C')
        self.text(2,134,'Genes',size=5.2,color='#666666')
        self.text(2,155,'Observed',size=5.2,color='#666666')
        self.text(2,182,'Random AP',size=5.5,color='#777777')
        self.text(2,211,'Phytoformer',size=5.5)
        self.text(2,251,'Position mean',size=5.5)
        self.text(2,291,'Position max',size=5.5)
        self.text(96.5,326.16,'Average precision',size=5.8,anchor='middle')

def main():
    out=H/'figures';assert not list(out.glob('*.svg')),'Preserve earlier candidates before rebuilding'
    source=H/'source_data/AP_PRIMARY_SUMMARY.tsv'
    ap={m:{r['scoring']:float(r['mean']) for r in read(source) if r['mark']==m} for m in MARKS}
    expected={'H3K4me3':[.8756,.6853,.6382,.6163],'H3K27me3':[.6246,.1781,.2122,.2122]}
    for m in MARKS:assert [round(ap[m][k],4) for k in ['model_mean','position_mean','position_max','prevalence']]==expected[m]
    original=ET.parse(H/'source_data/BASE_ASSEMBLY.svg').getroot();assert original.get('viewBox')=='0 0 510.24 470.55'
    inner=original.findall('.//s:svg/s:g',NS)[0];assert len(inner)==173
    preserved=[ET.tostring(n) for n in inner]
    previous_c=original.find('s:g[@id="revised_panel_c"]',NS);assert previous_c is not None;original.remove(previous_c)
    d=Drawing(ap);d.compose();ET.ElementTree(d.root).write(out/'Fig3c.svg',encoding='utf-8',xml_declaration=True)
    assert [ET.tostring(n) for n in inner]==preserved
    group=add(original,'g',id='revised_panel_c',transform='translate(354 140)')
    for child in d.root:group.append(copy.deepcopy(child))
    ET.ElementTree(original).write(out/'Fig3.svg',encoding='utf-8',xml_declaration=True)
    table(H/'source_data/PLOTTED_VALUES.tsv',d.metrics);dump(H/'source_data/ILLUSTRATIVE_GEOMETRY.json',d.schematics)
    dump(H/'verification/TEXT_BOUNDS.json',d.labels)
    paths=[(p,'latest assembled figure snapshot') for p in sorted((H/'source_data').glob('BASE_ASSEMBLY.*'))]
    paths += [(source,'unchanged independently verified AP summary'),(AUD/'results/AP_SUMMARY.tsv','upstream AP identity'),
        (AUD/'METHODS_RECONSTRUCTION.md','independently reconstructed region/score/label rules'),
        (H/'source_data/ANALYSIS_COMMON.py','original score implementation snapshot; not executed'),
        (H/'source_data/ANALYSIS_ANALYZE.py','original labels/aggregation snapshot; not executed'),
        (H/'source_data/RECONSTRUCTION.json','verified counts and controls'),
        (R/'plots/arial.ttf','Arial regular'),(R/'plots/ArialBold.ttf','Arial bold'),
        (R/'audit/fig3c_track_style_refinement_20261111/code/build.py','latest producing code, adapted for this rendering-only change')]
    table(H/'source_data/SOURCE_PROVENANCE.tsv',[dict(path=str(p),role=role,bytes=p.stat().st_size,sha256=sha(p)) for p,role in paths])
    dump(H/'verification/BUILD.json',dict(status='PASS',canvas_pt=[W,HEIGHT],c_slot_pt=list(SLOT),c_label_global_pt=[355.97,148.58],
        unchanged_ab_subtrees=173,unchanged_ab_digest=hashlib.sha256(b''.join(preserved)).hexdigest(),new_analysis=False,
        schematic_bottom_pt=155,AP_axes_pt=[[40,93],[100,153]],AP_rows_pt=[209,249,289],AP_axis_y_pt=309,AP_title_y_pt=326.16,
        labels='independent input-controlled peak-core union overlap >=128 eligible bp',scores='eligible-base-weighted prediction region means',
        illustrative_samples='two fictional coordinate-aligned regions per mark; not biological observations or extra AP results'))
    print('PASS paired conceptual tracks + unchanged AP; latest assembly a/b and canvas preserved')
if __name__=='__main__':main()
