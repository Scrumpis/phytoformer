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
from theme import ROLE_SIZE,FAMILY

H = Path(__file__).resolve().parents[1]
R = H.parents[1]
SVG = 'http://www.w3.org/2000/svg'
NS = {'s': SVG}
E.register_namespace('', SVG)
W, HEIGHT = 156.24, 330.55
PLOT_LEFT,PLOT_RIGHT=8,148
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
        self.text(1.97, 8.58, 'c', role='panel_tag', weight='bold', gid='panel_c')

    def text(self, x, y, text, role='annotation', color='#222222', anchor='start', weight='normal', gid=None):
        size=ROLE_SIZE[role]
        prop = FontProperties(fname=str(R/'plots'/('ArialBold.ttf' if weight=='bold' else 'arial.ttf')), size=size)
        tw, th, descent = TextToPath().get_text_width_height_descent(text, prop, False)
        left = x - {'start': 0, 'middle': tw/2, 'end': tw}[anchor]
        attrs = dict(x=x, y=y, fill=color, font_family=FAMILY, font_size=size,
                     font_weight=weight, text_anchor=anchor,data_text_role=role)
        if gid: attrs['id'] = gid
        node = add(self.root, 'text', **attrs); node.text = text
        self.bounds.append(dict(text=text, role=role, size=size, left=left, right=left+tw,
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
        self.line(12, 19, 16, 19, COLORS['H3K4me3'], 1.)
        self.line(16, 19, 20, 19, COLORS['H3K27me3'], 1.)
        self.text(23, 20.7, 'Predicted', role='legend')
        self.line(87, 19, 95, 19, ORANGE, 1.)
        self.text(98, 20.7, 'Measured', role='legend')

    @staticmethod
    def xp(g): return PLOT_LEFT + g / 12000 * (PLOT_RIGHT-PLOT_LEFT)

    def domain(self, mark, top, bottom):
        lo, hi = (1500, 5500) if mark=='H3K4me3' else (3500, 10500)
        x0, x1 = self.xp(lo), self.xp(hi)
        group = add(self.root, 'g', id=mark+'_domain', data_genomic_start=lo, data_genomic_end=hi)
        add(group, 'rect', x=x0, y=top, width=x1-x0, height=bottom-top,
            fill=COLORS[mark], fill_opacity=.065)
        # The pale band alone defines the annotation domain; no threshold/boundary lines.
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
        add(self.root,'path', d=d, fill=color, fill_opacity=.50,
            stroke=color, stroke_opacity=.8, stroke_width=.25, stroke_linejoin='round',
            id=f'{mark}_{role}_illustration', data_conceptual='true', data_amplitude_units='none',
            data_baseline=baseline)

    def gene(self, y, gid):
        group = add(self.root, 'g', id=gid, data_TSS=3500, data_gene_start=3500,
                    data_gene_end=10500, data_strand='+')
        # Minimal gene: three exons, one intron-direction chevron, one small TSS tick.
        add(group,'line',x1=self.xp(3500),x2=self.xp(10500),y1=y,y2=y,stroke='#777777',stroke_width=.3)
        for s,e in [(3500,4000),(6500,7150),(10000,10500)]:
            add(group,'rect',x=self.xp(s),y=y-1.6,width=self.xp(e)-self.xp(s),height=3.2,fill='#777777')
        for g in [8250]:
            x=self.xp(g)
            add(group,'path',d=f'M {x-1.35} {y-1.35} L {x+1.35} {y} L {x-1.35} {y+1.35}',
                fill='none',stroke='#777777',stroke_width=.3)
        # TSS tick: not a signal threshold or a call.
        self.line(self.xp(3500),y-5.5,self.xp(3500),y-1.6,color='#777777',width=.3)

    def refine(self):
        self.signal_key()
        self.AP_key()
        for i,mark in enumerate(COLORS):
            # Repeat the same internal geometry; whitespace alone separates assays.
            top=52+i*138
            self.text(PLOT_LEFT,top,mark,role='category',color=COLORS[mark])
            self.text(PLOT_RIGHT,top,'TSS ±2 kb' if i==0 else 'Gene body',color=COLORS[mark],role='region',anchor='end')
            self.domain(mark,top+10,top+49)
            # Same conceptual profiles, uniformly enlarged; no new signal examples.
            self.signal(mark,'predicted',top+33,20)
            self.signal(mark,'measured',top+33,18.4)
            self.line(self.xp(0),top+33,self.xp(12000),top+33,color='#AAAAAA',width=.2)
            self.gene(top+45,mark+'_gene')
            self.AP(mark,top+72)
            self.contexts.append(dict(mark=mark,header_y=top,prediction_baseline=top+33,
                measured_baseline=top+33,gene_y=top+45,AP_y=top+72))
        self.AP_axis()

    def AP_key(self):
        self.dot(13,33,COLORS['H3K4me3'],r=1.4)
        self.dot(17,33,COLORS['H3K27me3'],r=1.4)
        self.text(22,34.8,'Phytoformer',role='legend')
        self.dot(84,33,'#858585',r=1.5)
        self.text(89,34.8,'Position-only control',role='legend')

    def AP(self,mark,y):
        # Existing AP dumbbell, now placed directly under its annotation schematic.
        x0,x1=PLOT_LEFT,PLOT_RIGHT
        d=DATA[mark];model=d['AP']['model_mean'];control=d['AP'][d['selected_control']];random=d['prevalence']
        xp=x0+(x1-x0)*model;xc=x0+(x1-x0)*control;xr=x0+(x1-x0)*random
        self.line(xr,y-17,xr,y+7,color='#AAAAAA',width=.3,dash='1.5 1.5',gid=mark+'_random',value=random)
        self.line(xc,y,xp,y,color='#999999',width=.4)
        self.dot(xc,y,'#858585',r=2.2,gid=mark+'_control',value=control)
        self.dot(xp,y,COLORS[mark],r=2.8,gid=mark+'_model',value=model)
        self.text(xp,y-9,f'{model:.3f}',anchor='middle',gid=mark+'_model_value')
        self.text(xc,y+11,f'{control:.3f}',anchor='middle',color='#777777',gid=mark+'_control_value')
        self.text(xr,y+22,f'Random expectation {random:.3f}',anchor='middle',color='#777777',gid=mark+'_random_value')
        for key,value,x in [('model',model,xp),('control',control,xc),('random',random,xr)]:
            self.values.append(dict(mark=mark,metric=key,value=value,display=f'{value:.3f}',x=x,y=y))

    def AP_axis(self):
        x0,x1=PLOT_LEFT,PLOT_RIGHT
        self.line(x0,311,x1,311,color='#333333')
        for v in [0,.5,1]:
            x=x0+(x1-x0)*v;self.line(x,311,x,313,color='#333333')
            self.text(x,320,f'{v:g}',role='axis_text',anchor='end' if v==1 else 'middle')
        # Panel b title is at global y466.11; c's fixed origin is y140.
        self.text((x0+x1)/2,326.11,'Average precision',role='axis_title',anchor='middle')

def write(root,p): E.ElementTree(root).write(p,encoding='utf-8',xml_declaration=True)

def main():
    assert not list((H/'figures').glob('*.svg')), 'Preserve earlier attempts in a separate directory'
    base=E.parse(H/'source_data/BASE_ASSEMBLY.svg').getroot()
    assert base.get('viewBox')=='0 0 510.24 470.55'
    old=base.find('s:g[@id="revised_panel_c"]',NS);assert old is not None;base.remove(old)
    for kind in ['refined']:
        drawing=Drawing(kind);drawing.refine()
        # Native-size standalone is exactly the full composition's c footprint.
        write(drawing.root,H/'figures/Fig3c.svg')
        full=copy.deepcopy(base);g=add(full,'g',id='revised_panel_c',transform='translate(354 140)')
        for child in drawing.root:g.append(copy.deepcopy(child))
        write(full,H/'figures/Fig3.svg')
        (H/f'verification/TEXT_{kind}.json').write_text(json.dumps(drawing.bounds,indent=2)+'\n')
        (H/f'source_data/PLOTTED_VALUES_{kind}.json').write_text(json.dumps(drawing.values,indent=2)+'\n')
        (H/f'source_data/SCHEMATIC_{kind}.json').write_text(json.dumps(dict(conceptual=True,coordinate_unit='arbitrary illustrative bp',
            coordinate_span=[0,12000],gene=[3500,10500],TSS=3500,strand='+',H3K4me3=[1500,5500],H3K27me3=[3500,10500],contexts=drawing.contexts),indent=2)+'\n')
    print('PASS two schematic-AP modules; enlarged graphics, unchanged typography/statistics; preserved canvas and bottom title baseline')

if __name__=='__main__': main()
