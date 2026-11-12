"""Presentation only: conceptual annotation domains above unchanged regional AP.

No data evaluation, prediction thresholding, or experimental labeling is performed.
All statistics are read at full precision from the independently validated snapshot.
"""
from pathlib import Path
import copy, hashlib, json, math
import xml.etree.ElementTree as E
import numpy as np
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextToPath

H = Path(__file__).resolve().parents[1]
R = H.parents[1]
SVG = 'http://www.w3.org/2000/svg'
NS = {'s': SVG}
E.register_namespace('', SVG)
W, HEIGHT = 156.24, 330.55
COLORS = {'H3K4me3': '#2E8B57', 'H3K27me3': '#7B3294'}
ORANGE = '#F28E1C'
DATA = json.loads((H / 'source_data/SUMMARY.json').read_text())

def add(p, kind, **attrs):
    return E.SubElement(p, '{'+SVG+'}'+kind,
                        {k.replace('_', '-'): str(v) for k, v in attrs.items()})

class Drawing:
    def __init__(self, candidate):
        self.root = E.Element('{'+SVG+'}svg', dict(width=f'{W}pt', height=f'{HEIGHT}pt',
                             viewBox=f'0 0 {W} {HEIGHT}', **{'data-candidate': candidate}))
        self.bounds, self.values, self.contexts = [], [], []
        add(self.root, 'rect', x=0, y=0, width=W, height=HEIGHT, fill='white')
        self.text(1.97, 8.58, 'c', size=7, weight='bold', gid='panel_c')
        self.text(W-9, 12, 'Schematic', size=5, color='#777777', anchor='end')

    def text(self, x, y, text, size=5.2, color='#222222', anchor='start', weight='normal', gid=None):
        prop = FontProperties(fname=str(R/'plots'/('ArialBold.ttf' if weight=='bold' else 'arial.ttf')), size=size)
        tw, th, descent = TextToPath().get_text_width_height_descent(text, prop, False)
        left = x - {'start': 0, 'middle': tw/2, 'end': tw}[anchor]
        attrs = dict(x=x, y=y, fill=color, font_family='Arial', font_size=size,
                     font_weight=weight, text_anchor=anchor)
        if gid: attrs['id'] = gid
        node = add(self.root, 'text', **attrs); node.text = text
        self.bounds.append(dict(text=text, size=size, left=left, right=left+tw,
                                top=y-th+descent, bottom=y+descent))

    def line(self, x1, y1, x2, y2, color='#777777', width=.3, dash=None, gid=None, value=None):
        attrs = dict(x1=x1, y1=y1, x2=x2, y2=y2, stroke=color, stroke_width=width)
        if dash: attrs['stroke_dasharray'] = dash
        if gid: attrs['id'] = gid
        if value is not None: attrs['data-value'] = f'{value:.17g}'
        return add(self.root, 'line', **attrs)

    def dot(self, x, y, color, r=1.8, gid=None, value=None):
        attrs = dict(cx=x, cy=y, r=r, fill=color)
        if gid: attrs['id'] = gid
        if value is not None: attrs['data-value'] = f'{value:.17g}'
        return add(self.root, 'circle', **attrs)

    def signal_key(self):
        self.line(12, 25, 16, 25, COLORS['H3K4me3'], 1.1)
        self.line(16, 25, 20, 25, COLORS['H3K27me3'], 1.1)
        self.text(23, 26.7, 'Predicted')
        self.line(79, 25, 87, 25, ORANGE, 1.1)
        self.text(90, 26.7, 'Measured')

    @staticmethod
    def xp(g): return 12 + g / 12000 * 132

    def domain(self, mark, top, bottom):
        lo, hi = (1500, 5500) if mark=='H3K4me3' else (3500, 10500)
        x0, x1 = self.xp(lo), self.xp(hi)
        group = add(self.root, 'g', id=mark+'_domain', data_genomic_start=lo, data_genomic_end=hi)
        add(group, 'rect', x=x0, y=top, width=x1-x0, height=bottom-top,
            fill=COLORS[mark], fill_opacity=.065)
        for x in [x0, x1]:
            add(group, 'line', x1=x, x2=x, y1=top, y2=bottom,
                stroke=COLORS[mark], stroke_opacity=.45, stroke_width=.25)
        return lo, hi

    def signal(self, mark, role, baseline, height):
        # Fictional, deterministic, irregular filled profiles; no experimental values.
        # Shared horizontal coordinate system is explicit; amplitudes have no units.
        g = np.linspace(0, 12000, 301)
        phase = .7 if role=='measured' else 0
        if mark=='H3K4me3':
            centers = [(3820, 350, .88), (4760, 235, .63), (9200, 380, .16)]
            if role=='measured': centers = [(4020, 285, .9), (4930, 260, .45), (8700, 260, .1)]
            env = sum(a*np.exp(-.5*((g-c)/s)**2) for c,s,a in centers)
        else:
            left, right = (3650, 9600) if role=='predicted' else (3950, 10000)
            env = .62/(1+np.exp(-(g-left)/200))/(1+np.exp((g-right)/300))
            env *= 1+.22*np.sin(g/630+phase)+.12*np.sin(g/267+phase)
        texture = 1+.18*np.sin(g/51+phase)+.12*np.sin(g/23+1.8*phase)+.07*np.cos(g/91)
        y = .018+.012*(1+np.sin(g/35+phase)) + env*texture
        y = y/y.max()*height
        pts = [(self.xp(v),baseline-a) for v,a in zip(g,y)]
        d = f'M {self.xp(0):.5f} {baseline:.5f} L ' + ' L '.join(f'{x:.5f} {z:.5f}' for x,z in pts)
        d += f' L {self.xp(12000):.5f} {baseline:.5f} Z'
        color = COLORS[mark] if role=='predicted' else ORANGE
        add(self.root,'path', d=d, fill=color, id=f'{mark}_{role}_illustration',
            data_conceptual='true', data_amplitude_units='none')
        self.line(self.xp(0),baseline,self.xp(12000),baseline,color='#B1B1B1',width=.2)

    def gene(self, y, gid):
        group = add(self.root, 'g', id=gid, data_TSS=3500, data_gene_start=3500,
                    data_gene_end=10500, data_strand='+')
        # One gene; four exons with introns and small transcription chevrons.
        add(group,'line',x1=self.xp(3500),x2=self.xp(10500),y1=y,y2=y,stroke='#777777',stroke_width=.3)
        for s,e in [(3500,3920),(4900,5350),(7100,7660),(10000,10500)]:
            add(group,'rect',x=self.xp(s),y=y-1.4,width=self.xp(e)-self.xp(s),height=2.8,fill='#707070')
        for g in [4350,6100,8700]:
            x=self.xp(g)
            add(group,'path',d=f'M {x-1} {y-1} L {x+1} {y} L {x-1} {y+1}',
                fill='none',stroke='#777777',stroke_width=.3)
        # TSS tick: not a signal threshold or a call.
        self.line(self.xp(3500),y-4,self.xp(3500),y-1.4,color='#777777',width=.3)
        self.text(self.xp(3500)-2,y-5.2,'TSS',size=5,color='#777777',anchor='end')

    def C1(self):
        self.signal_key()
        for i,mark in enumerate(COLORS):
            offset=i*78
            self.text(12,43+offset,'TSS ±2 kb' if i==0 else 'Gene body',color=COLORS[mark],size=5.8)
            self.domain(mark,48+offset,99+offset)
            self.signal(mark,'predicted',64+offset,13)
            self.signal(mark,'measured',82+offset,13)
            self.gene(94+offset,mark+'_gene')
            self.contexts.append(dict(mark=mark,prediction_baseline=64+offset,measured_baseline=82+offset,gene_y=94+offset))
        self.AP()

    def C2(self):
        self.signal_key()
        for i,mark in enumerate(COLORS):
            offset=i*58
            self.text(12,44+offset,'TSS ±2 kb' if i==0 else 'Gene body',color=COLORS[mark],size=5.8)
            self.domain(mark,49+offset,89+offset)
            self.signal(mark,'predicted',66+offset,13)
            self.signal(mark,'measured',85+offset,13)
            self.contexts.append(dict(mark=mark,prediction_baseline=66+offset,measured_baseline=85+offset,gene_y=166))
        self.gene(166,'shared_gene')
        self.AP()

    def AP(self):
        # Original B dumbbell; three-decimal typography, unchanged full-precision geometry.
        self.dot(5,201,COLORS['H3K4me3'],r=1.2)
        self.dot(9,201,COLORS['H3K27me3'],r=1.2)
        self.text(14,202.7,'Phytoformer')
        self.dot(78,201,'#858585',r=1.4)
        self.text(83,202.7,'Position-only control')
        x0,x1=55,144
        for i,mark in enumerate(COLORS):
            y=229+i*47
            d=DATA[mark];model=d['AP']['model_mean'];control=d['AP'][d['selected_control']];random=d['prevalence']
            xp=x0+(x1-x0)*model;xc=x0+(x1-x0)*control;xr=x0+(x1-x0)*random
            self.text(2,y+1.8,mark,size=6,color=COLORS[mark])
            self.line(xr,y-14,xr,y+5,color='#AAAAAA',width=.3,dash='1.5 1.5',gid=mark+'_random',value=random)
            self.line(xc,y,xp,y,color='#999999',width=.4)
            self.dot(xc,y,'#858585',r=1.7,gid=mark+'_control',value=control)
            self.dot(xp,y,COLORS[mark],r=2,gid=mark+'_model',value=model)
            self.text(xp,y-7,f'{model:.3f}',size=6,anchor='middle',gid=mark+'_model_value')
            self.text(xc,y+11,f'{control:.3f}',size=5.5,anchor='middle',color='#777777',gid=mark+'_control_value')
            self.text(xr,y+24,f'Random expectation {random:.3f}',size=5,anchor='middle',color='#777777',gid=mark+'_random_value')
            for key,value,x in [('model',model,xp),('control',control,xc),('random',random,xr)]:
                self.values.append(dict(mark=mark,metric=key,value=value,display=f'{value:.3f}',x=x,y=y))
        self.line(x0,311,x1,311,color='#333333')
        for v in [0,.5,1]:
            x=x0+(x1-x0)*v;self.line(x,311,x,313,color='#333333')
            self.text(x,320,f'{v:g}',anchor='end' if v==1 else 'middle')
        self.text((x0+x1)/2,329,'Average precision',size=5.8,anchor='middle')

def write(root,p): E.ElementTree(root).write(p,encoding='utf-8',xml_declaration=True)

def main():
    assert not list((H/'figures').glob('*.svg')), 'Preserve earlier attempts in a separate directory'
    base=E.parse(H/'source_data/BASE_ASSEMBLY.svg').getroot()
    assert base.get('viewBox')=='0 0 510.24 470.55'
    old=base.find('s:g[@id="revised_panel_c"]',NS);assert old is not None;base.remove(old)
    for kind in ['C1','C2']:
        drawing=Drawing(kind);getattr(drawing,kind)()
        # Native-size standalone is exactly the full composition's c footprint.
        write(drawing.root,H/f'figures/Fig3c_{kind}.svg')
        full=copy.deepcopy(base);g=add(full,'g',id='revised_panel_c',transform='translate(354 140)')
        for child in drawing.root:g.append(copy.deepcopy(child))
        write(full,H/f'figures/Fig3_{kind}.svg')
        (H/f'verification/TEXT_{kind}.json').write_text(json.dumps(drawing.bounds,indent=2)+'\n')
        (H/f'source_data/PLOTTED_VALUES_{kind}.json').write_text(json.dumps(drawing.values,indent=2)+'\n')
        (H/f'source_data/SCHEMATIC_{kind}.json').write_text(json.dumps(dict(conceptual=True,coordinate_unit='arbitrary illustrative bp',
            coordinate_span=[0,12000],gene=[3500,10500],TSS=3500,strand='+',H3K4me3=[1500,5500],H3K27me3=[3500,10500],contexts=drawing.contexts),indent=2)+'\n')
    print('PASS C1/C2 built from identical validated statistics; fixed canvas and original tall c slot')

if __name__=='__main__': main()
