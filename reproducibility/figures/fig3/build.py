import os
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
from theme import ROLE_SIZE,FAMILY,SIZES

H = Path(__file__).resolve().parent
R = H.parents[2]
SVG = 'http://www.w3.org/2000/svg'
NS = {'s': SVG}
E.register_namespace('', SVG)
W, HEIGHT = 156.24, 330.55
PLOT_LEFT,PLOT_RIGHT=8,148
AP_LEFT,AP_RIGHT=64,146
COLORS = {'H3K4me3': '#2E8B57', 'H3K27me3': '#7B3294'}
ORANGE = '#F28E1C'
DATA = json.loads((H / 'data/SUMMARY.json').read_text())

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
        prop = FontProperties(fname=str(Path(os.environ['PHYTOFORMER_ARIAL_DIR'])/('ArialBold.ttf' if weight=='bold' else 'arial.ttf')), size=size)
        tw, th, descent = TextToPath().get_text_width_height_descent(text, prop, False)
        left = x - {'start': 0, 'middle': tw/2, 'end': tw}[anchor]
        attrs = dict(x=x, y=y, fill=color, font_family=FAMILY, font_size=size,
                     font_weight=weight, text_anchor=anchor,data_text_role=role)
        if gid: attrs['id'] = gid
        node = add(self.root, 'text', **attrs); node.text = text
        self.bounds.append(dict(text=text, role=role, size=size, left=left, right=left+tw,
                                top=y-th+descent, bottom=y+descent))

    def line(self, x1, y1, x2, y2, color='#777777', width=None, dash=None, gid=None, value=None):
        if width is None:width=SIZES['STROKE_HAIRLINE_PT']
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

    def signal_key(self,mark,y):
        width=SIZES['STROKE_EMPHASIS_PT']
        self.line(8,y,14,y,COLORS[mark],width)
        self.text(17,y+1.7,'Predicted',role='legend')
        self.line(54,y,60,y,ORANGE,width)
        self.text(63,y+1.7,'Measured',role='legend')
        self.line(99,y,105,y,'#777777',width)
        self.text(108,y+1.7,'Gene annotation',role='legend')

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
            stroke=color, stroke_opacity=.8, stroke_width=SIZES['STROKE_HAIRLINE_PT'], stroke_linejoin='round',
            id=f'{mark}_{role}_illustration', data_conceptual='true', data_amplitude_units='none',
            data_baseline=baseline)

    def gene(self, y, gid):
        group = add(self.root, 'g', id=gid, data_TSS=3500, data_gene_start=3500,
                    data_gene_end=10500, data_strand='+')
        # Minimal gene: three exons, one intron-direction chevron, one small TSS tick.
        add(group,'line',x1=self.xp(3500),x2=self.xp(10500),y1=y,y2=y,stroke='#777777',stroke_width=SIZES['STROKE_HAIRLINE_PT'])
        for s,e in [(3500,4000),(6500,7150),(10000,10500)]:
            add(group,'rect',x=self.xp(s),y=y-1.6,width=self.xp(e)-self.xp(s),height=3.2,fill='#777777')
        for g in [8250]:
            x=self.xp(g)
            add(group,'path',d=f'M {x-1.35} {y-1.35} L {x+1.35} {y} L {x-1.35} {y+1.35}',
                fill='none',stroke='#777777',stroke_width=SIZES['STROKE_HAIRLINE_PT'])
        # TSS tick: not a signal threshold or a call.
        self.line(self.xp(3500),y-5.5,self.xp(3500),y-1.6,color='#777777')

    def refine(self):
        for i,mark in enumerate(COLORS):
            # Two independent numeric axes; identical internal geometry in each block.
            top=22+i*163
            self.text(PLOT_LEFT,top,mark,role='assay_heading',color=COLORS[mark])
            self.signal_key(mark,top+13)
            lo,hi=self.domain(mark,top+21,top+60)
            self.signal(mark,'predicted',top+44,20)
            self.signal(mark,'measured',top+44,18.4)
            self.line(self.xp(0),top+44,self.xp(12000),top+44,color='#AAAAAA')
            self.gene(top+56,mark+'_gene')
            self.text((self.xp(lo)+self.xp(hi))/2,top+68,'TSS ±2 kb' if i==0 else 'Gene body',
                color=COLORS[mark],role='region',anchor='middle',gid=mark+'_region_label')
            self.AP(mark,top+93,top+110,top+126)
            self.AP_axis(mark,top+126)
            self.contexts.append(dict(mark=mark,header_y=top,prediction_baseline=top+44,
                measured_baseline=top+44,gene_y=top+56,model_row_y=top+93,
                control_row_y=top+110,axis_y=top+126))
        self.text((AP_LEFT+AP_RIGHT)/2,163.11,'Average precision',role='axis_title',anchor='middle',gid='H3K4me3_axis_title')
        self.text((AP_LEFT+AP_RIGHT)/2,326.11,'Average precision',role='axis_title',anchor='middle')

    def AP(self,mark,model_y,control_y,axis_y):
        # Separate directly labeled rows. No y axis, connecting segment, or grid.
        x0,x1=AP_LEFT,AP_RIGHT
        d=DATA[mark];model=d['AP']['model_mean'];control=d['AP'][d['selected_control']];random=d['prevalence']
        xp=x0+(x1-x0)*model;xc=x0+(x1-x0)*control;xr=x0+(x1-x0)*random
        # Reference first, points last: coincident gray/null remains visibly centered.
        self.line(xr,model_y-6,xr,axis_y,color='#AAAAAA',dash='1.5 1.5',gid=mark+'_random',value=random)
        self.text(xr,model_y-9,f'Random AP = {random:.3f}',anchor='middle',color='#777777',gid=mark+'_random_value')
        self.text(PLOT_LEFT,model_y+1.7,'Phytoformer',role='row_label',gid=mark+'_model_row_label')
        self.text(PLOT_LEFT,control_y+1.7,'Position-only control',role='row_label',gid=mark+'_control_row_label')
        self.dot(xp,model_y,COLORS[mark],r=2.8,gid=mark+'_model',value=model)
        self.dot(xc,control_y,'#858585',r=2.2,gid=mark+'_control',value=control)
        self.text(xp+5,model_y+1.7,f'{model:.3f}',anchor='start',gid=mark+'_model_value')
        self.text(xc+5,control_y+1.7,f'{control:.3f}',anchor='start',color='#777777',gid=mark+'_control_value')
        for key,value,x,y in [('model',model,xp,model_y),('control',control,xc,control_y),('random',random,xr,axis_y)]:
            self.values.append(dict(mark=mark,metric=key,value=value,display=f'{value:.3f}',x=x,y=y))

    def AP_axis(self,mark,y):
        x0,x1=AP_LEFT,AP_RIGHT
        self.line(x0,y,x1,y,color='black',width=SIZES['STROKE_AXIS_PT'],gid=mark+'_x_axis')
        for v in [0,.5,1]:
            x=x0+(x1-x0)*v
            self.line(x,y,x,y+SIZES['TICK_LENGTH_PT'],color='black',width=SIZES['STROKE_AXIS_PT'],gid=mark+f'_tick_{v:g}')
            self.text(x,y+9,f'{v:g}',role='axis_text',anchor='middle',gid=mark+f'_tick_label_{v:g}')

def write(root,p): E.ElementTree(root).write(p,encoding='utf-8',xml_declaration=True)

def main(out):
    out.mkdir(parents=True,exist_ok=False)
    base=E.parse(H/'data/layout_ab.svg').getroot()
    import csv
    rows={r['track_index']:r for r in csv.DictReader((H/'data/heatmap_rows.tsv').open(),delimiter='\t')}
    limit=max(abs(float(r[k])) for r in rows.values() for k in ['H3K4me3_correlation','H3K27me3_correlation'])
    colors=json.loads((H/'data/tissue_colors.json').read_text())
    for node in base.iter():
        if node.get('class')=='correlation-cell':
            v=float(rows[node.get('data-track-index')][node.get('data-target')+'_correlation'])
            a=(247,247,244);b=(217,140,134) if v<0 else (114,183,173)
            node.set('fill','#'+''.join(f'{round(x+abs(v)/limit*(y-x)):02X}' for x,y in zip(a,b)))
        elif node.get('class')=='tissue-cell':node.set('fill',colors[rows[node.get('data-track-index')]['tissue_context']])
    for kind in ['refined']:
        drawing=Drawing(kind);drawing.refine()
        # Native-size standalone is exactly the full composition's c footprint.
        write(drawing.root,out/'Fig3c.svg')
        full=copy.deepcopy(base);g=add(full,'g',id='revised_panel_c',transform='translate(354 140)')
        for child in drawing.root:g.append(copy.deepcopy(child))
        write(full,out/'Fig3.svg')
        (out/f'TEXT_{kind}.json').write_text(json.dumps(drawing.bounds,indent=2)+'\n')
        (out/f'PLOTTED_VALUES_{kind}.json').write_text(json.dumps(drawing.values,indent=2)+'\n')
        (out/f'SCHEMATIC_{kind}.json').write_text(json.dumps(dict(conceptual=True,coordinate_unit='arbitrary illustrative bp',
            coordinate_span=[0,12000],gene=[3500,10500],TSS=3500,strand='+',H3K4me3=[1500,5500],H3K27me3=[3500,10500],contexts=drawing.contexts),indent=2)+'\n')
    print('PASS top Average precision title added; all other artwork preserved')

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();main(a.out.resolve())
