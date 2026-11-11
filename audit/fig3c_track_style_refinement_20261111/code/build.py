"""Fig3c: track-style genomic region illustrations + unchanged region AP results.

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
        self.root.set('data-layout','compact_track_style_refinement');self.root.set('data-evaluation','annotation-defined region ranking; schematic illustrative only')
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
            self.text(x,y+9,format(v,'.1f') if v else '0',size=5.2,anchor='middle')
        if title_y:self.text((x0+x1)/2,title_y,'Average precision',size=5.2,anchor='middle')
    def lollipop(self,mark,metric,label,x0,x1,y,above=False,label_x=None):
        value=self.ap[mark][metric];xx=x0+(x1-x0)*value;col=C[mark] if metric=='model_mean' else '#858585'
        gid=mark+'_'+metric
        self.line(x0,y,xx,y,color=col,width=.3,gid=gid+'_stem',mark=mark,metric=metric,value=f'{value:.17g}')
        add(self.root,'circle',cx=xx,cy=y,r=1.55,fill=col,id=gid+'_dot',data_value=f'{value:.17g}')
        if label_x is not None:self.text(label_x,y+1.65,label,size=5.0)
        self.text(xx if above else xx+2.5,y-6.5 if above else y+1.65,f'{value:.4f}',size=5.8,anchor='middle' if above else 'start',gid=gid+'_value',background=True)
        self.metrics.append(dict(layout=self.layout,task='region_AP',mark=mark,metric=metric,value=value,x=xx,y=y))
    def genomic_schematic(self,mark,x0,x1):
        """Deterministic illustrative binned track; never a measured example."""
        col=C[mark];span=x1-x0;baseline=78.;gene_y=88.
        if mark=='H3K4me3':
            gene_start=.29;gene_end=.94;tss=gene_start;lo=tss-.22;hi=tss+.22
            exons=[(.29,.36),(.41,.46),(.53,.59),(.68,.76),(.84,.94)];seed=1741
        else:
            gene_start=.20;gene_end=.87;tss=gene_start;lo=gene_start;hi=gene_end
            exons=[(.20,.28),(.34,.39),(.47,.54),(.61,.69),(.77,.87)];seed=2727
        def xx(f):return x0+span*f
        # A narrow annotation band and fine boundary ticks replace pastel boxes.
        add(self.root,'rect',x=xx(lo),y=94,width=span*(hi-lo),height=2.3,fill=col,fill_opacity=.18,
            data_role='annotation_region',data_mark=mark,data_kind='TSS_plus_minus_2000' if mark=='H3K4me3' else 'entire_gene_body',
            data_tss=xx(tss),data_gene_start=xx(gene_start),data_gene_end=xx(gene_end))
        for boundary in [lo,hi]:
            self.line(xx(boundary),92.5,xx(boundary),98,color='#777777',width=.25,role='annotation_boundary',mark=mark)
        # Irregular filled step profiles match the genomic-track visual language.
        # Fixed seeds and analytical envelopes do not use predictions or test labels.
        n=160;t=(np.arange(n)+.5)/n;rng=np.random.default_rng(seed)
        def gauss(mu,sigma,amp):return amp*np.exp(-.5*((t-mu)/sigma)**2)
        if mark=='H3K4me3':
            envelope=.006+gauss(.275,.038,.90)+gauss(.375,.031,.51)+gauss(.44,.018,.08)+gauss(.81,.045,.12)
        else:
            gate=(1/(1+np.exp(-(t-.20)/.030)))*(1/(1+np.exp((t-.87)/.040)))
            envelope=.006+gate*(.65+.07*np.sin(23*t)+.05*np.cos(43*t))
        texture=rng.gamma(7.,1/7.,n)
        # Short-range variation gives the filled track the texture of coverage,
        # without rendering independent needle-like spikes at every sample.
        texture=np.convolve(np.pad(texture,1,mode='edge'),[.23,.54,.23],mode='valid')
        signal=envelope*texture
        background=rng.gamma(.8,.012,n);signal+=background
        signal=signal/max(signal)
        points=[]
        for j,v in enumerate(signal):
            yy=baseline-30*float(v)
            points.extend([(xx(j/n),yy),(xx((j+1)/n),yy)])
        outline='M '+' L '.join(f'{x:.5f} {y:.5f}' for x,y in points)
        area=outline+f' L {x1} {baseline} L {x0} {baseline} Z'
        add(self.root,'path',d=area,fill='#B5B5B5',fill_opacity=.65,data_role='illustrative_signal_background',data_mark=mark)
        defs=add(self.root,'defs');clip=add(defs,'clipPath',id=mark+'_annotation_clip')
        add(clip,'rect',x=xx(lo),y=46,width=span*(hi-lo),height=33)
        add(self.root,'path',d=area,fill=col,fill_opacity=.84,clip_path=f'url(#{mark}_annotation_clip)',
            data_role='illustrative_prediction',data_mark=mark,data_profile='fixed_seed_irregular_step_signal',data_seed=seed)
        self.line(xx(gene_start),gene_y,xx(gene_end),gene_y,color='#606060',width=.25,role='gene_span',mark=mark)
        for i,(a,b) in enumerate(exons):
            coding_start=a+.025 if i==0 else a;coding_end=b-.025 if i==len(exons)-1 else b
            add(self.root,'rect',x=xx(coding_start),y=gene_y-1.4,width=span*(coding_end-coding_start),height=2.8,fill='#606060',
                data_role='exon',data_mark=mark,data_exon=i+1)
        for a,b in [(gene_start,gene_start+.025),(gene_end-.025,gene_end)]:
            add(self.root,'rect',x=xx(a),y=gene_y-.65,width=span*(b-a),height=1.3,fill='#606060',data_role='UTR',data_mark=mark)
        self.schematics.append(dict(mark=mark,illustrative=True,not_to_scale=True,seed=seed,synthetic_bins=n,
            signal_role='illustrative prediction profile, not measured data; no threshold or calls',
            signal_span_pt=[x0,x1],highlight_span_pt=[xx(lo),xx(hi)],gene_span_pt=[xx(gene_start),xx(gene_end)],
            TSS_pt=xx(tss),exon_spans_pt=[[xx(a),xx(b)] for a,b in exons],highlight_y_pt=[94,96.3],
            annotation_boundary_y_pt=[92.5,98],gene_y_pt=gene_y))
    def compose(self):
        self.schematics=[]
        self.text(1.97,8.58,'c',size=7,weight='bold',gid='panel_c')
        for i,mark in enumerate(MARKS):
            x0=43+i*58;x1=x0+48;center=(x0+x1)/2
            self.text(center,24,mark,size=6.2,anchor='middle',color=C[mark],gid=mark+'_name')
            self.text(center,36,'TSS ±2 kb' if i==0 else 'Gene body',size=5.2,anchor='middle')
            self.genomic_schematic(mark,x0,x1)
            value=self.ap[mark]['prevalence'];xx=x0+(x1-x0)*value
            self.line(xx,120,xx,210,color='#AAAAAA',width=.25,dash='1.3 1.5',gid=mark+'_AP_reference',value=f'{value:.17g}')
            self.text(xx,111,f'{value:.4f}',size=5.5,anchor='middle',color='#777777',gid=mark+'_AP_reference_label')
            self.metrics.append(dict(layout='final',task='region_AP',mark=mark,metric='prevalence',value=value,x=xx,y=120))
            for metric,y in [('model_mean',134),('position_mean',166),('position_max',198)]:self.lollipop(mark,metric,'',x0,x1,y,above=True)
            self.axis(x0,x1,226,[0,.5,1])
        self.text(2,111,'Random AP',size=5.5,color='#777777')
        self.text(2,136,'Phytoformer',size=5.5)
        self.text(2,168,'Position mean',size=5.5)
        self.text(2,200,'Position max',size=5.5)
        self.text(96,248.16,'Average precision',size=5.8,anchor='middle')

def main():
    out=H/'figures';assert not list(out.glob('*.svg')),'Preserve previous renders before rebuilding'
    source=H/'source_data/AP_PRIMARY_SUMMARY.tsv'
    meta=json.loads((H/'source_data/RECONSTRUCTION.json').read_text())['baselines']
    assert [(meta[m]['n'],meta[m]['positive']) for m in MARKS]==[(29994,18486),(29987,6364)]
    ap={m:{r['scoring']:float(r['mean']) for r in read(source) if r['mark']==m} for m in MARKS}
    expected={'H3K4me3':[.8756,.6853,.6382,.6163],'H3K27me3':[.6246,.1781,.2122,.2122]}
    for m in MARKS:assert [round(ap[m][k],4) for k in ['model_mean','position_mean','position_max','prevalence']]==expected[m]
    original=ET.parse(H/'source_data/BASE_ASSEMBLY.svg').getroot();assert original.get('viewBox')=='0 0 510.24 470.55'
    inner=original.findall('.//s:svg/s:g',NS)[0];assert len(inner)==232
    assert ''.join(inner[172].itertext()).strip()=='b' and ''.join(inner[231].itertext()).strip()=='c'
    preserved=[ET.tostring(n) for n in list(inner)[:173]]
    for n in list(inner)[173:]:inner.remove(n)
    d=Drawing(ap);d.compose()
    ET.ElementTree(d.root).write(out/'Fig3c.svg',encoding='utf-8',xml_declaration=True)
    assert [ET.tostring(n) for n in inner]==preserved
    group=add(original,'g',id='revised_panel_c',transform='translate(354 140)')
    for child in d.root:group.append(copy.deepcopy(child))
    ET.ElementTree(original).write(out/'Fig3.svg',encoding='utf-8',xml_declaration=True)
    table(H/'source_data/PLOTTED_VALUES.tsv',d.metrics)
    dump(H/'source_data/ILLUSTRATIVE_GEOMETRY.json',d.schematics)
    dump(H/'verification/TEXT_BOUNDS.json',d.labels)
    paths=[(p,'byte-preserved source snapshot') for p in sorted((H/'source_data').glob('BASE_ASSEMBLY.*'))]
    paths += [(source,'frozen independently verified AP summary'),(AUD/'results/AP_SUMMARY.tsv','upstream source identity'),
        (H/'source_data/ANALYSIS_COMMON.py','actual score implementation snapshot; not executed'),
        (H/'source_data/ANALYSIS_ANALYZE.py','actual region label implementation snapshot; not executed'),
        (H/'source_data/RECONSTRUCTION.json','independently verified region counts and baseline mechanisms'),
        (R/'plots/arial.ttf','Arial regular'),(R/'plots/ArialBold.ttf','Arial bold'),
        (R/'plots/fig3b_genomic_tracks.R','actual genomic-track visual reference; not executed')]
    table(H/'source_data/SOURCE_PROVENANCE.tsv',[dict(path=str(p),role=role,bytes=p.stat().st_size,sha256=sha(p)) for p,role in paths])
    dump(H/'verification/BUILD.json',dict(status='PASS',canvas_pt=[W,HEIGHT],canvas_mm=[W/72*25.4,HEIGHT/72*25.4],
        c_slot_pt=list(SLOT),c_label_global_pt=[355.97,148.58],c_label_size_pt=7,unchanged_ab_subtrees=173,
        unchanged_ab_digest=hashlib.sha256(b''.join(preserved)).hexdigest(),canvas_expanded=False,a_b_rescaled=False,new_analysis=False,
        schematic_height_pt=74,schematic_bottom_pt=98,AP_axes_pt=[[43,91],[101,149]],
        schematic='Illustrative irregular filled step profiles and fine exon-intron genes; narrow annotation band/boundary ticks; not measured or to scale',
        label_rule='>=128 eligible bp overlap with union of independent input-controlled replicate-concordant peak cores',
        model_score='eligible-base-weighted region mean',rank_unit='one equal-weight gene-associated region',
        AP_row_spacing_pt=32,previous_AP_row_spacing_pt=61,AP_axis_y_pt=226,AP_title_y_pt=248.16,
        removed=['pastel schematic boxes','smooth signal outlines','excessive inter-row gaps','workflow arrows','region mean labels','ranking bars','observed label signs','AP arrow','titles','region/group metadata','enrichment','interval precision/recall']))
    print('PASS built compact genomic mini-schematics + frozen AP; exact canvas/c slot/a-b vectors preserved')
if __name__=='__main__':main()
