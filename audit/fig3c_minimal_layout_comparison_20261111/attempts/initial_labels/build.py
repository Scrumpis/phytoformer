"""Fig3c: minimal genomic schematics and AP layout comparison + unchanged region AP results.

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
        if label_x is not None:self.text(label_x,y+1.65,label,size=5.2)
        self.text(xx if above else xx+2.5,y-6.5 if above else y+1.65,f'{value:.4f}',size=5.8,anchor='middle' if above else 'start',gid=gid+'_value',background=True)
        self.metrics.append(dict(layout=self.layout,task='region_AP',mark=mark,metric=metric,value=value,x=xx,y=y))
    def illustration(self,mark,x0,x1,pred_base,meas_base,gene_y,status_y,height):
        """One fictional genomic axis with a marked unit and a misranked negative."""
        col=C[mark];orange='#F28E1C';span=x1-x0;toy_span=20000
        def xx(bp):return x0+span*bp/toy_span
        if mark=='H3K4me3':
            genes=[(5000,9600),(15000,19600)];regions=[(3000,7000),(13000,17000)];cores=[(4600,6200)];seed=1741
        else:
            genes=[(2000,8500),(12000,18500)];regions=list(genes);cores=[(3000,7000)];seed=2727
        n=240;t=(np.arange(n)+.5)/n;rng=np.random.default_rng(seed)
        def gauss(mu,sd,amp):return amp*np.exp(-.5*((t-mu)/sd)**2)
        def gate(lo,hi):return 1/(1+np.exp(-(t-lo)/.025))/(1+np.exp((t-hi)/.025))
        if mark=='H3K4me3':
            pred=.008+gauss(.263,.028,.42)+gauss(.320,.026,.24)+gauss(.76,.037,1.05)+gauss(.53,.022,.10)
            exp=.005+gauss(.248,.026,.75)+gauss(.298,.035,.53)+gauss(.55,.025,.08)
        else:
            pred=.008+gate(.10,.425)*(.40+.05*np.sin(43*t))+gate(.60,.925)*(.95+.08*np.cos(29*t))
            exp=.005+gate(.145,.37)*(.72+.08*np.cos(51*t))+gauss(.51,.024,.08)
        defs=add(self.root,'defs');clip=add(defs,'clipPath',id=mark+'_regions_clip')
        for lo,hi in regions:add(clip,'rect',x=xx(lo),y=pred_base-height-1,width=xx(hi)-xx(lo),height=meas_base-pred_base+height+2)
        profiles=[];pred_values=None
        for role,envelope,base,color in [('prediction',pred,pred_base,col),('experimental',exp,meas_base,orange)]:
            texture=rng.gamma(7.,1/7.,n);texture=np.convolve(np.pad(texture,1,mode='edge'),[.23,.54,.23],mode='valid')
            values=envelope*texture+rng.gamma(.8,.006,n);values/=max(values)
            if role=='prediction':pred_values=values
            pts=[]
            for j,v in enumerate(values):pts.extend([(x0+span*j/n,base-height*float(v)),(x0+span*(j+1)/n,base-height*float(v))])
            path='M '+' L '.join(f'{x:.5f} {y:.5f}' for x,y in pts)+f' L {x1} {base} L {x0} {base} Z'
            add(self.root,'path',d=path,fill='#B5B5B5',fill_opacity=.55,data_role='non_evaluated_context',data_mark=mark,data_track=role)
            add(self.root,'path',d=path,fill=color,fill_opacity=.84 if role=='prediction' else .90,
                clip_path=f'url(#{mark}_regions_clip)',data_role='illustrative_'+role,data_mark=mark,
                data_score_aggregation='eligible_base_weighted_region_mean' if role=='prediction' else 'independent_peak_union_label')
            profiles.append(dict(role=role,span_pt=[x0,x1],baseline_pt=base,height_pt=height))
        # A single sparse annotation track: two spans, only terminal exon blocks.
        for k,(gs,ge) in enumerate(genes):
            self.line(xx(gs),gene_y,xx(ge),gene_y,color='#666666',width=.25,role='gene_span',mark=mark,example=k)
            for a,b in [(gs,gs+.13*(ge-gs)),(gs+.85*(ge-gs),ge)]:
                add(self.root,'rect',x=xx(a),y=gene_y-1.1,width=xx(b)-xx(a),height=2.2,fill='#666666',data_role='minimal_gene_exon',data_mark=mark)
        examples=[]
        starts=np.arange(n)*toy_span/n;ends=(np.arange(n)+1)*toy_span/n
        for k,((gs,ge),(lo,hi)) in enumerate(zip(genes,regions)):
            overlap=sum(max(0,min(hi,b)-max(lo,a)) for a,b in cores);label=int(overlap>=128)
            weights=np.maximum(0,np.minimum(ends,hi)-np.maximum(starts,lo))
            toy_mean=float(np.dot(weights,pred_values)/weights.sum())
            self.text((xx(lo)+xx(hi))/2,status_y,'Marked' if label else 'Unmarked',size=5.2,anchor='middle',color='#666666',gid=f'{mark}_observed_{k}')
            examples.append(dict(gene_bp=[gs,ge],TSS_bp=gs,region_bp=[lo,hi],observed_label=label,core_overlap_toy_bp=overlap,
                fictional_region_mean_for_drawing_check=toy_mean))
        assert examples[1]['fictional_region_mean_for_drawing_check']>examples[0]['fictional_region_mean_for_drawing_check']
        self.schematics.append(dict(mark=mark,fictional_coordinates=True,illustrative=True,toy_span_bp=toy_span,profiles=profiles,genes=genes,
            gene_y_pt=gene_y,status_y_pt=status_y,examples=examples,independent_peak_cores_bp=cores,peak_core_row_drawn=False,
            misconception_avoided='negative is ranked above marked region; no predicted-positive decision rule or false-positive call',
            real_scientific_metrics_recomputed=False))
    def reference(self,mark,x0,x1,top,bottom,label_y):
        val=self.ap[mark]['prevalence'];xx=x0+(x1-x0)*val
        self.line(xx,top,xx,bottom,color='#AAAAAA',width=.25,dash='1.3 1.5',gid=mark+'_AP_reference',value=f'{val:.17g}')
        self.text(xx,label_y,f'{val:.4f}',size=5.5,anchor='middle',color='#777777',gid=mark+'_AP_reference_label')
        self.metrics.append(dict(layout=self.layout,task='region_AP',mark=mark,metric='prevalence',value=val,x=xx,y=top))
    def compose_A(self):
        self.schematics=[];self.text(1.97,8.58,'c',size=7,weight='bold',gid='panel_c')
        for i,mark in enumerate(MARKS):
            x0=44+i*61;x1=x0+45
            self.text((x0+x1)/2,24,mark,size=6.2,anchor='middle',color=C[mark])
            self.text((x0+x1)/2,36,'TSS ±2 kb' if i==0 else 'Gene body',size=5.2,anchor='middle')
            self.illustration(mark,x0,x1,68,96,109,124,20)
            self.reference(mark,x0,x1,173,298,164)
            for metric,y in [('model_mean',191),('position_mean',235),('position_max',279)]:self.lollipop(mark,metric,'',x0,x1,y,above=True)
            self.axis(x0,x1,309,[0,.5,1])
        self.text(2,61,'Predicted',size=5.2);self.text(2,90,'Measured',size=5.2,color='#F28E1C')
        self.text(2,164,'Random AP',size=5.5,color='#777777')
        for text,y in [('Phytoformer',193),('Position mean',237),('Position max',281)]:self.text(2,y,text,size=5.5)
        self.text(97,326.16,'Average precision',size=5.8,anchor='middle')
    def compose_B(self):
        self.schematics=[];self.text(1.97,8.58,'c',size=7,weight='bold',gid='panel_c')
        for i,mark in enumerate(MARKS):
            off=i*154
            self.text(2,24+off,mark,size=6.2,color=C[mark])
            self.text(151,24+off,'TSS ±2 kb' if i==0 else 'Gene body',size=5.2,anchor='end')
            self.illustration(mark,41,151,49+off,70+off,82+off,94+off,16)
            self.text(2,45+off,'Predicted',size=5.2);self.text(2,66+off,'Measured',size=5.2,color='#F28E1C')
            self.reference(mark,53,140,112+off,151+off,106+off)
            self.text(2,106+off,'Random AP',size=5.2,color='#777777')
            for metric,label,y in [('model_mean','Phytoformer',118),('position_mean','Position mean',132),('position_max','Position max',146)]:
                self.lollipop(mark,metric,label,53,140,y+off,label_x=2)
            self.axis(53,140,155+off,[0,.5,1])
        self.text(96.5,326.16,'Average precision',size=5.8,anchor='middle')

def main():
    out=H/'figures';assert not list(out.glob('*.svg')),'Preserve earlier renders'
    src=H/'source_data/AP_PRIMARY_SUMMARY.tsv';ap={m:{r['scoring']:float(r['mean']) for r in read(src) if r['mark']==m} for m in MARKS}
    expected={'H3K4me3':[.8756,.6853,.6382,.6163],'H3K27me3':[.6246,.1781,.2122,.2122]}
    for m in MARKS:assert [round(ap[m][k],4) for k in ['model_mean','position_mean','position_max','prevalence']]==expected[m]
    base=ET.parse(H/'source_data/BASE_ASSEMBLY.svg').getroot();assert base.get('viewBox')=='0 0 510.24 470.55'
    old_c=base.find('s:g[@id="revised_panel_c"]',NS);assert old_c is not None;base.remove(old_c)
    for layout in ['A','B']:
        d=Drawing(layout,ap);getattr(d,'compose_'+layout)()
        ET.ElementTree(d.root).write(out/f'Fig3c_{layout}.svg',encoding='utf-8',xml_declaration=True)
        full=copy.deepcopy(base);group=add(full,'g',id='revised_panel_c',transform='translate(354 140)')
        for child in d.root:group.append(copy.deepcopy(child))
        ET.ElementTree(full).write(out/f'Fig3_{layout}.svg',encoding='utf-8',xml_declaration=True)
        table(H/f'source_data/PLOTTED_VALUES_{layout}.tsv',d.metrics);dump(H/f'source_data/ILLUSTRATIVE_GEOMETRY_{layout}.json',d.schematics)
        dump(H/f'verification/TEXT_BOUNDS_{layout}.json',d.labels)
    paths=[(p,'latest full figure snapshot') for p in sorted((H/'source_data').glob('BASE_ASSEMBLY.*'))]
    paths += [(src,'unchanged independently verified AP summary'),(AUD/'results/AP_SUMMARY.tsv','upstream AP identity'),
        (AUD/'METHODS_RECONSTRUCTION.md','scoring and label rules, checked before drawing'),
        (H/'source_data/ANALYSIS_COMMON.py','original score code snapshot; not executed'),(H/'source_data/ANALYSIS_ANALYZE.py','original label code snapshot; not executed'),
        (R/'plots/arial.ttf','Arial regular'),(R/'plots/ArialBold.ttf','Arial bold')]
    table(H/'source_data/SOURCE_PROVENANCE.tsv',[dict(path=str(p),role=role,bytes=p.stat().st_size,sha256=sha(p)) for p,role in paths])
    dump(H/'verification/BUILD.json',dict(status='PASS',canvas_pt=[W,HEIGHT],c_slot_pt=list(SLOT),c_label_global_pt=[355.97,148.58],
        layouts=['A: separated columns','B: two full-width stacked assay sections'],new_scientific_evaluation=False,
        removed=['peak-core row','repeated multi-exon cartoons','gene/observed/mean-score labels','region bands and boundary ticks'],
        preserved='all eight AP/reference values and underlying scientific definitions'))
    print('PASS A/B rendered: minimal schematics and unchanged AP')
if __name__=='__main__':main()
