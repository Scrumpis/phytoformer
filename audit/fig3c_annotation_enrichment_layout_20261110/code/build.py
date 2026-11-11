"""New Fig3 candidates: verified region AP + unchanged legacy bin enrichment.

Layout-only computation in the documented Enformer image. No metric recomputation.
"""
from pathlib import Path
import csv, hashlib, json, math, re, shutil, copy
import xml.etree.ElementTree as ET
import numpy as np
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextToPath

H=Path(__file__).resolve().parents[1];R=H.parents[1]
OLD=R/'revalidation/fig3c_enrichment_frozen_style_v26_20261107'
AUD=R/'audit/fig3c_independent_publication_audit_20261110'
SVG='http://www.w3.org/2000/svg';ET.register_namespace('',SVG)
NS={'s':SVG};C={'H3K4me3':'#2E8B57','H3K27me3':'#7B3294'}
W,HEIGHT=510.24,470.55;SLOT=(354.,140.,156.24,330.55)
MARKS=['H3K4me3','H3K27me3'];TICKS=[.1,.2,.5,1,2,4,8,16,32]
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
    def __init__(self,layout,ap,curves,xmap):
        self.layout=layout;self.ap=ap;self.curves=curves;self.xmap=xmap;self.labels=[];self.metrics=[]
        self.root=ET.Element(tag('svg'),dict(width='156.24pt',height='330.55pt',viewBox='0 0 156.24 330.55'))
        self.root.set('data-layout',layout);self.root.set('data-evaluation','region AP and separately defined legacy bin enrichment')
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
    def ap_block(self):
        self.text(1.97,8.58,'c',size=7,weight='bold',gid='panel_c')
        self.text(15,8.58,'Gene-associated ranking',size=6)
        if self.layout=='A':
            for i,mark in enumerate(MARKS):
                off=i*82
                self.text(8,24+off,mark+(' · active' if i==0 else ' · repressive'),size=5.8,color=C[mark])
                self.text(8,33+off,('TSS ±2 kb · 29,994' if i==0 else 'Gene bodies · 29,987')+' regions · '+('15' if i==0 else '28')+' groups')
                self.null(mark,61,131,48+off,83+off,43+off)
                for metric,label,y in [('model_mean','Phytoformer mean',55),('position_mean','Position mean',67),('position_max','Position max',79)]:
                    self.lollipop(mark,metric,label,61,131,y+off,label_x=8)
                self.axis(61,131,87+off,[0,.5,1])
            self.text(96,184,'Average precision',size=5.7,anchor='middle')
        else:
            for i,mark in enumerate(MARKS):
                x0=45+i*58;x1=x0+45;center=(x0+x1)/2
                self.text(center,24,mark,size=5.8,anchor='middle',color=C[mark])
                self.text(center,32,'Active' if i==0 else 'Repressive',anchor='middle',color=C[mark])
                self.text(center,41,'TSS ±2 kb' if i==0 else 'Gene bodies',anchor='middle')
                self.text(center,51,'n=29,994; 15 groups' if i==0 else 'n=29,987; 28 groups',anchor='middle')
                self.null(mark,x0,x1,72,137,66,compact=True)
                for metric,y in [('model_mean',83),('position_mean',107),('position_max',131)]:
                    self.lollipop(mark,metric,'',x0,x1,y,above=True)
                self.axis(x0,x1,147,[0,.5,1])
            self.text(2,82,'Phytoformer');self.text(2,89,'mean')
            self.text(2,109,'Position mean');self.text(2,133,'Position max')
            self.text(99,164,'Average precision',size=5.7,anchor='middle')
    def enrichment(self):
        top1,bottom1,top2,bottom2=(211,255,268.05,312.05) if self.layout=='A' else (196,248,260.05,312.05)
        self.text(32.53,198 if self.layout=='A' else 183,'Bin enrichment · 95 windows',size=5.5)
        self.text(9,((top1+bottom2)/2),'Fold enrichment',size=5.7,anchor='middle',rotation=-90)
        def x(q):return self.xmap[0]*math.log2(q)+self.xmap[1]
        for mark,top,bottom in zip(MARKS,[top1,top2],[bottom1,bottom2]):
            def y(v):return bottom-(v+.4)/16.8*(bottom-top)
            for v in [0,8,16]:
                self.line(30.53,y(v),32.53,y(v),color='black')
                self.text(28.5,y(v)+1.65,str(v),anchor='end')
            self.line(32.53,top,32.53,bottom,color='black',width=.4)
            self.line(32.53,bottom,150.26,bottom,color='black',width=.4)
            self.line(32.53,y(1),150.26,y(1),color='#AAAAAA',dash='2 2',gid=mark+'_random_fold',value=1)
            self.text(36,top+7.5,mark,size=5.5,color=C[mark])
            rows=sorted([r for r in self.curves if r['mark']==mark],key=lambda r:float(r['threshold_pct']))
            points=[(x(float(r['threshold_pct'])),y(float(r['fold']))) for r in rows]
            add(self.root,'polyline',points=' '.join(f'{xx:.8f},{yy:.8f}' for xx,yy in points),fill='none',stroke=C[mark],stroke_width=.7,
                id=mark+'_enrichment',data_role='legacy_bin_enrichment',data_channel=rows[0]['channel'])
            for row,(xx,yy) in zip(rows,points):
                q=float(row['threshold_pct']);val=float(row['fold'])
                self.metrics.append(dict(layout=self.layout,task='legacy_bin_enrichment',mark=mark,metric='fold',threshold_pct=q,value=val,x=xx,y=yy,channel=int(row['channel'])))
                if q in TICKS:add(self.root,'circle',cx=xx,cy=yy,r=1.2,fill=C[mark],stroke='white',stroke_width=.3,data_mark=mark,data_q=q,data_fold=f'{val:.17g}')
        self.text(149.5,(bottom1+top2)/2+1.5,'Random = 1',anchor='end',color='#777777')
        for q in TICKS:
            self.line(x(q),bottom2,x(q),bottom2+2,color='black')
            self.text(x(q),319.32,f'{q:g}',anchor='middle')
        self.text(91.4,326.16,'Top predicted / observed bins (%)',size=5.7,anchor='middle')

def main():
    out=H/'figures';assert not list(out.glob('*.svg')),'Preserve previous candidate renders before rebuilding'
    def retained(path,local):return path if path.is_file() else H/'source_data'/local
    base_svg=retained(OLD/'Fig3_v26.svg','BASE_ASSEMBLY.svg')
    base_png=retained(OLD/'Fig3_v26.png','BASE_ASSEMBLY.png')
    base_pdf=retained(OLD/'Fig3_v26.pdf','BASE_ASSEMBLY.pdf')
    curve_source=retained(OLD/'source_data/curve_primary.tsv','CURVE_PRIMARY.tsv')
    ap_source=retained(AUD/'results/AP_SUMMARY.tsv','AP_PRIMARY_SUMMARY.tsv')
    inputs=[]
    for p,role in [(base_svg,'selected assembled geometry and unchanged a/b'),(base_png,'actual selected appearance'),
        (base_pdf,'actual selected PDF'),(curve_source,'unchanged legacy enrichment'),
        (ap_source,'independently verified AP means'),(AUD/'results/RECONSTRUCTION.json','verified region/label definitions'),
        (AUD/'REPORT.md','scientific interpretation'),(R/'plots/arial.ttf','Arial regular'),(R/'plots/ArialBold.ttf','Arial bold'),(R/'plots/fontconfig-phytoformer.conf','original italic-aware rendering')]:
        inputs.append(dict(path=str(p),role=role,bytes=p.stat().st_size,sha256=sha(p)))
    for name,src in [('AP_PRIMARY_SUMMARY.tsv',ap_source),('CURVE_PRIMARY.tsv',curve_source)]:
        if src.resolve()!=(H/'source_data'/name).resolve():shutil.copyfile(src,H/'source_data'/name)
    ap={mark:{r['scoring']:float(r['mean']) for r in read(ap_source) if r['mark']==mark} for mark in MARKS}
    expected={'H3K4me3':[.8756,.6853,.6382,.6163],'H3K27me3':[.6246,.1781,.2122,.2122]}
    for m in MARKS:assert [round(ap[m][k],4) for k in ['model_mean','position_mean','position_max','prevalence']]==expected[m]
    curves=read(H/'source_data/CURVE_PRIMARY.tsv');assert len(curves)==34
    base=H/'source_data/BASE_ASSEMBLY.svg'
    # Local byte-identical snapshot preserves a/b even if the historical untracked
    # presentation directory is unavailable in a later checkout.
    if not base.exists():shutil.copyfile(OLD/'Fig3_v26.svg',base)
    assert sha(base)==next(r['sha256'] for r in inputs if r['role']=='selected assembled geometry and unchanged a/b')
    original=ET.parse(base).getroot();assert original.get('viewBox')=='0 0 510.24 470.55'
    inner=original.findall('.//s:svg/s:g',NS)[0];assert len(inner)==232
    assert ''.join(inner[172].itertext()).strip()=='b' and ''.join(inner[231].itertext()).strip()=='c'
    # First173subtrees contain all retained a/b content; later subtrees contain old c only.
    preserved=[ET.tostring(n) for n in list(inner)[:173]]
    oldcurves=original.findall('.//s:polyline[@data-role="computed-enrichment-curve"]',NS);assert len(oldcurves)==2
    points=np.array([list(map(float,p.split(','))) for p in oldcurves[0].get('points').split()])
    rr=sorted([r for r in curves if r['mark']=='H3K4me3'],key=lambda r:float(r['threshold_pct']))
    xmap=np.polyfit([math.log2(float(r['threshold_pct'])) for r in rr],points[:,0]-354,1)
    assert np.max(np.abs(np.polyval(xmap,[math.log2(float(r['threshold_pct'])) for r in rr])-(points[:,0]-354)))<1e-6
    for node in list(inner)[173:]:inner.remove(node)
    retained_digest=hashlib.sha256(b''.join(preserved)).hexdigest()
    for layout in ['A','B']:
        drawing=Drawing(layout,ap,curves,xmap);drawing.ap_block();drawing.enrichment()
        panel=out/f'Fig3c_{layout}.svg';ET.ElementTree(drawing.root).write(panel,encoding='utf-8',xml_declaration=True)
        assembled=copy.deepcopy(original);keep=assembled.findall('.//s:svg/s:g',NS)[0]
        assert [ET.tostring(n) for n in keep]==preserved
        group=add(assembled,'g',id='revised_panel_c',transform='translate(354 140)')
        for child in drawing.root:group.append(copy.deepcopy(child))
        ET.ElementTree(assembled).write(out/f'Fig3_{layout}.svg',encoding='utf-8',xml_declaration=True)
        table(H/'source_data'/f'PLOTTED_VALUES_{layout}.tsv',drawing.metrics)
        dump(H/'verification'/f'TEXT_BOUNDS_{layout}.json',drawing.labels)
    table(H/'source_data/SOURCE_PROVENANCE.tsv',inputs)
    dump(H/'verification/BUILD.json',dict(status='PASS',base=inputs[0],canvas_pt=[W,HEIGHT],canvas_mm=[W/72*25.4,HEIGHT/72*25.4],
        c_slot_pt=list(SLOT),c_label_global_pt=[355.97,148.58],c_label_size_pt=7,old_bottom_x_title_y=466.16,new_bottom_x_title_y=466.16,
        unchanged_ab_subtrees=173,unchanged_ab_digest=retained_digest,new_curve_x_mapping=xmap.tolist(),
        a_b_rescaled=False,canvas_expanded=False,new_analysis=False,model_scores='region mean',
        lower_task='Historical validation-selected42/81; independently top-q predicted/processed observed bins; not annotation-restricted or input-controlled peak recovery'))
    print('PASS built A/B in exact old c slot; a/b subtrees and bottom axis alignment preserved')

if __name__=='__main__':main()
