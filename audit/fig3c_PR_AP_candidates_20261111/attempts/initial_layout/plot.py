"""Two fresh schematic-free designs from independently recomputed regional statistics."""
from pathlib import Path
import csv,json,hashlib,copy,math
import xml.etree.ElementTree as E
import numpy as np
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextToPath
H=Path(__file__).resolve().parents[1];R=H.parents[1];SVG='http://www.w3.org/2000/svg';NS={'s':SVG};E.register_namespace('',SVG)
C={'H3K4me3':'#2E8B57','H3K27me3':'#7B3294'};MARKS=list(C);STANDALONE_W=89/25.4*72
DATA=json.loads((H/'results/SUMMARY.json').read_text())
def tag(t):return '{'+SVG+'}'+t
def add(p,t,**attrs):return E.SubElement(p,tag(t),{k.replace('_','-'):str(v) for k,v in attrs.items()})
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
class Canvas:
    def __init__(self,w,h,kind,inset=False):
        self.w=w;self.h=h;self.kind=kind;self.inset=inset;self.bounds=[];self.values=[];self.plots=[]
        self.root=E.Element(tag('svg'),dict(width=f'{w}pt',height=f'{h}pt',viewBox=f'0 0 {w} {h}',**{'data-candidate':kind}))
        add(self.root,'rect',x=0,y=0,width=w,height=h,fill='white')
        self.text(1.97,8.58,'c',size=7 if inset else 8,weight='bold',gid='panel_c')
    def text(self,x,y,t,size=5.2,color='#222222',anchor='start',weight='normal',rotate=0,gid=None):
        prop=FontProperties(fname=str(R/'plots'/('ArialBold.ttf' if weight=='bold' else 'arial.ttf')),size=size)
        w,h,d=TextToPath().get_text_width_height_descent(t,prop,False);left=x-{'start':0,'middle':w/2,'end':w}[anchor]
        corners=np.array([[left,y-h+d],[left+w,y-h+d],[left,y+d],[left+w,y+d]])
        if rotate:
            a=math.radians(rotate);matrix=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]])
            corners=(corners-[x,y])@matrix.T+[x,y]
        attrs=dict(x=x,y=y,fill=color,font_family='Arial',font_size=size,font_weight=weight,text_anchor=anchor)
        if rotate:attrs['transform']=f'rotate({rotate} {x} {y})'
        if gid:attrs['id']=gid
        node=add(self.root,'text',**attrs);node.text=t
        self.bounds.append(dict(text=t,size=size,left=float(corners[:,0].min()),right=float(corners[:,0].max()),top=float(corners[:,1].min()),bottom=float(corners[:,1].max())))
        return node
    def line(self,x1,y1,x2,y2,color='#777777',width=.3,dash=None,gid=None,**meta):
        attrs=dict(x1=x1,y1=y1,x2=x2,y2=y2,stroke=color,stroke_width=width)
        if dash:attrs['stroke_dasharray']=dash
        if gid:attrs['id']=gid
        for k,v in meta.items():attrs['data_'+k]=v
        return add(self.root,'line',**attrs)
    def dot(self,x,y,color,r=1.8,gid=None,**meta):
        attrs=dict(cx=x,cy=y,r=r,fill=color)
        if gid:attrs['id']=gid
        for k,v in meta.items():attrs['data_'+k]=v
        return add(self.root,'circle',**attrs)
    def axis(self,x0,x1,y):
        self.line(x0,y,x1,y,color='#333333')
        for v in [0,.5,1]:
            xx=x0+(x1-x0)*v;self.line(xx,y,xx,y+2,color='#333333')
            self.text(xx,y+9,f'{v:g}',anchor='end' if v==1 else 'middle')
    def AP(self):
        # One category key, assay-specific model colors; no repeated control rows.
        self.dot(3,20,C['H3K4me3'],r=1.25);self.dot(7,20,C['H3K27me3'],r=1.25)
        self.text(12,21.7,'Phytoformer');self.dot(76,20,'#858585',r=1.4);self.text(81,21.7,'Position-only control')
        x0=55 if self.inset else 62;x1=self.w-12
        for i,m in enumerate(MARKS):
            y=52+i*53;d=DATA[m];p=d['AP']['model_mean'];ctrl=d['AP'][d['selected_control']];prev=d['prevalence']
            xp=x0+(x1-x0)*p;xc=x0+(x1-x0)*ctrl;xr=x0+(x1-x0)*prev
            self.text(2,y-4,m,size=6.2,color=C[m]);self.text(2,y+7,'TSS ±2 kb' if i==0 else 'Gene bodies',size=5.2)
            self.line(xr,y-15,xr,y+16,color='#AAAAAA',width=.3,dash='1.5 1.5',gid=m+'_prevalence',value=f'{prev:.17g}')
            self.text(xr,y+27,f'Prevalence {prev:.4f}',color='#777777',anchor='middle',gid=m+'_prevalence_label')
            self.line(xc,y,xp,y,color='#999999',width=.4)
            self.dot(xc,y,'#858585',r=1.7,gid=m+'_control',value=f'{ctrl:.17g}')
            self.dot(xp,y,C[m],r=2.,gid=m+'_model',value=f'{p:.17g}')
            self.text(xp,y-7,f'{p:.4f}',size=6,anchor='middle',gid=m+'_model_value')
            self.text(xc,y+11,f'{ctrl:.4f}',size=5.5,anchor='middle',color='#777777',gid=m+'_control_value')
            for k,v,xx in [('model',p,xp),('control',ctrl,xc),('prevalence',prev,xr)]:self.values.append(dict(mark=m,metric=k,value=v,x=xx,y=y))
        self.axis(x0,x1,146);self.text((x0+x1)/2,168,'Average precision',size=5.8,anchor='middle')
    def PR_plot(self,m,x0,x1,y0,y1,header_y):
        d=DATA[m];col=C[m];z=np.load(H/f'results/{m}_PLOT_PR.npz');grid=z['recall_edges']
        self.text((x0+x1)/2,header_y,m,size=6.2,color=col,anchor='middle')
        self.text((x0+x1)/2,header_y+9,'TSS ±2 kb' if m=='H3K4me3' else 'Gene bodies',anchor='middle')
        self.line(x0,y0,x0,y1,color='#333333');self.axis(x0,x1,y1)
        for v in [0,.5,1]:
            yy=y1-(y1-y0)*v;self.line(x0-2,yy,x0,yy,color='#333333');self.text(x0-4,yy+1.7,f'{v:g}',anchor='end')
        defs=add(self.root,'defs');clip=add(defs,'clipPath',id=m+'_plot_clip');add(clip,'rect',x=x0,y=y0,width=x1-x0,height=y1-y0)
        for key,color,value in [('control_precision','#858585',d['AP'][d['selected_control']]),('model_precision',col,d['AP']['model_mean'])]:
            q=z[key];changes=np.r_[0,np.flatnonzero(q[1:]!=q[:-1])+1,len(q)]
            pts=[(x0,y0)] # conventional no-predictions endpoint: recall0, precision1
            for a,b in zip(changes[:-1],changes[1:]):
                yy=y1-(y1-y0)*q[a];pts.extend([(x0+(x1-x0)*grid[a],yy),(x0+(x1-x0)*grid[b],yy)])
            pts.append((x1,y1-(y1-y0)*d['prevalence'])) # all-regions endpoint, zero-width drop
            path='M '+' L '.join(f'{xx:.9f} {yy:.9f}' for xx,yy in pts)
            add(self.root,'path',d=path,fill='none',stroke=color,stroke_width=.65 if key=='model_precision' else .55,
                clip_path=f'url(#{m}_plot_clip)',id=m+'_'+key,data_AP=f'{value:.17g}',data_exact_step='true',data_equal_value_runs_only='true')
        yr=y1-(y1-y0)*d['prevalence'];self.line(x0,yr,x1,yr,color='#555555',width=.35,dash='2 1.7',gid=m+'_prevalence',value=f'{d["prevalence"]:.17g}')
        legend_y=y1+16
        for text,color,dash,ap in [('Phytoformer','#2E8B57' if m=='H3K4me3' else '#7B3294',None,d['AP']['model_mean']),('Position-only control','#858585',None,d['AP'][d['selected_control']]),('Prevalence','#555555','2 1.7',d['prevalence'])]:
            self.line(x0,legend_y-1.6,x0+7,legend_y-1.6,color=color,width=.55,dash=dash)
            label=f'{text}  AP {ap:.4f}' if text!='Prevalence' else f'{text} {ap:.4f}'
            self.text(x0+10,legend_y,label,size=5.0 if self.inset else 5.0);legend_y+=10
        self.plots.append(dict(mark=m,x0=x0,x1=x1,y0=y0,y1=y1,grid_file=f'{m}_PLOT_PR.npz'))
    def PR(self):
        if self.inset:
            for i,m in enumerate(MARKS):self.PR_plot(m,30,149,42+i*154,118+i*154,24+i*154)
            self.text(8,157,'Precision',size=5.6,anchor='middle',rotate=-90)
            self.text(89.5,326.16,'Recall',size=5.8,anchor='middle')
        else:
            for i,m in enumerate(MARKS):self.PR_plot(m,30+i*124,126+i*124,44,126,24)
            self.text(8,85,'Precision',size=5.6,anchor='middle',rotate=-90)
            self.text(self.w/2,176,'Recall',size=5.8,anchor='middle')
def write_svg(root,p):E.ElementTree(root).write(p,encoding='utf-8',xml_declaration=True)
def main():
    out=H/'figures';assert not list(out.glob('*.svg')),'Preserve earlier render attempts'
    base=E.parse(H/'source_data/BASE_ASSEMBLY.svg').getroot();assert base.get('viewBox')=='0 0 510.24 470.55'
    previous=base.find('s:g[@id="revised_panel_c"]',NS);assert previous is not None;base.remove(previous)
    builds=[]
    for kind in ['PR','AP']:
        height=180 if kind=='PR' else 172
        standalone=Canvas(STANDALONE_W,height,kind);getattr(standalone,kind)();write_svg(standalone.root,out/f'Fig3c_{kind}.svg')
        ih=330.55 if kind=='PR' else 172
        inset=Canvas(156.24,ih,kind,inset=True);getattr(inset,kind)();write_svg(inset.root,out/f'Fig3c_{kind}_inset.svg')
        full=copy.deepcopy(base);origin_y=140 if kind=='PR' else 140+(330.55-ih)/2
        g=add(full,'g',id='revised_panel_c',transform=f'translate(354 {origin_y})')
        for child in inset.root:g.append(copy.deepcopy(child))
        write_svg(full,out/f'Fig3_{kind}.svg')
        for name,drawing in [('standalone',standalone),('inset',inset)]:
            (H/f'verification/TEXT_{kind}_{name}.json').write_text(json.dumps(drawing.bounds,indent=2)+'\n')
            if drawing.plots:(H/f'source_data/PLOT_GEOMETRY_{kind}_{name}.json').write_text(json.dumps(drawing.plots,indent=2)+'\n')
            if drawing.values:(H/f'source_data/PLOTTED_AP_{name}.json').write_text(json.dumps(drawing.values,indent=2)+'\n')
        builds.append(dict(candidate=kind,standalone_pt=[STANDALONE_W,height],inset_pt=[156.24,ih],composite_origin_pt=[354,origin_y],panel_label_size_pt_standalone=8,panel_label_size_pt_composite=7))
    (H/'verification/BUILD.json').write_text(json.dumps(dict(status='PASS',canvas_pt=[510.24,470.55],standalone_width_mm=89,builds=builds,
        no_schematics=True,means_from='independently recomputed results/SUMMARY.json',AP_control_selection='higher AP of prior mean/max for each assay'),indent=2)+'\n')
    print('PASS fresh PR and AP candidates,89mm standalone and unscaled-font composite insets; a/b unchanged')
if __name__=='__main__':main()
