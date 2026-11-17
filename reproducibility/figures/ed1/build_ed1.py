import os
"""Faithful, native-vector reconstruction of the V1 Word workflow bitmap.

No analysis, learned model or canonical figure builder is called. Coordinates use
the original 540 x 960 diagram. Plant silhouettes and decorative signal profiles
are hand-reconstructed approximations, not recovered PowerPoint geometry/data.
Run in the documented Enformer SIF; --out must be a new directory.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import sys

import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt, font_manager
from matplotlib.patches import PathPatch, Rectangle, Circle, Ellipse, FancyArrowPatch, Polygon
from matplotlib.path import Path as MPath
from matplotlib.textpath import TextPath
from matplotlib.transforms import Affine2D

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p/'plots/fig1_theme.R').is_file())
THEME = ROOT / 'plots/fig1_theme.R'
REGULAR = Path(os.environ['PHYTOFORMER_ARIAL_DIR']) / 'arial.ttf'
BOLD = Path(os.environ['PHYTOFORMER_ARIAL_DIR']) / 'ArialBold.ttf'
for f in (REGULAR, BOLD):
    if not f.is_file():
        raise FileNotFoundError(f)
    font_manager.fontManager.addfont(str(f))
THEME_TEXT = THEME.read_text()
def theme_number(name):
    return float(re.search(r'^' + name + r'\s*<-\s*([\d.]+)', THEME_TEXT, re.M)[1])

plt.rcParams.update({'font.family':'Arial','svg.fonttype':'none',
                     'pdf.fonttype':42,'ps.fonttype':42,'svg.hashsalt':'phytoformer-ed1-v1',
                     'savefig.facecolor':'white','path.simplify':False})
BLUE='#2184b4'; PINK='#ee87bc'; RED='#ff1631'; PURPLE='#7131a4'
GREY='#b4b4b4'; GREEN='#00ba4a'; YELLOW='#ffbf00'
LABELS=[]

def build(out,include_phylogenetic_extension=False):
    LABELS.clear()
    out.mkdir(parents=True,exist_ok=False)
    # Crop only the bottom: preserve scale and coordinates of every main panel.
    width=theme_number('NATURE_SINGLE_COLUMN_MM')
    canvas_height=960 if include_phylogenetic_extension else 770
    height=width*canvas_height/540
    fig=plt.figure(figsize=(width/25.4,height/25.4))
    ax=fig.add_axes([0,0,1,1]);ax.set(xlim=(0,540),ylim=(canvas_height,0));ax.axis('off')
    def text(x,y,s,size=None,bold=False,italic=False,color='black',ha='left',va='center'):
        size=theme_number('AXIS_TITLE_SIZE') if size is None else size
        prop=font_manager.FontProperties(fname=str(BOLD if bold else REGULAR),
                                         size=size,weight='bold' if bold else 'normal',
                                         style='italic' if italic else 'normal')
        # Arial regular/bold are the exact shared fonts. For italic labels use
        # an explicit vector oblique transform, consistently in SVG/PDF/PNG,
        # rather than silently substituting an unavailable italic typeface.
        if italic and '\n' not in s:
            glyphs=TextPath((0,0),s,prop=prop,size=size)
            native_per_pt=540/(width/25.4*72)
            skew=Affine2D().skew_deg(12,0)
            bb=skew.transform_path(glyphs).get_extents()
            dx=(0 if ha=='left' else -.5 if ha=='center' else -1)*bb.width*native_per_pt
            baseline=y if va=='baseline' else y+(bb.y0+bb.y1)*native_per_pt/2
            transform=skew.scale(native_per_pt,-native_per_pt).translate(x+dx-bb.x0*native_per_pt,baseline)
            a=PathPatch(glyphs,transform=transform+ax.transData,facecolor=color,edgecolor='none',zorder=5)
            ax.add_patch(a)
        else:
            a=ax.text(x,y,s,fontproperties=prop,color=color,ha=ha,va=va,
                      linespacing=1.13,clip_on=False,zorder=5)
        a.set_gid('label_'+str(len(LABELS)))
        LABELS.append(dict(text=s,x=x,y=y,size_pt=size,bold=bold,italic=italic))
        return a
    def pearson_label(x,y):
        # Keep a common baseline: roman phrase followed by outlined italic r.
        baseline=y+4.5
        roman=text(x,baseline,'Pearson’s ',size=6.2,va='baseline')
        bbox=roman.get_window_extent(fig.canvas.get_renderer())
        right=ax.transData.inverted().transform((bbox.x1,bbox.y0))[0]
        text(right,baseline,'r',size=6.2,italic=True,va='baseline')
    def line(x,y,xx,yy,c='black',lw=.6,dash=None):
        a,=ax.plot([x,xx],[y,yy],color=c,lw=lw,solid_capstyle='butt')
        if dash:a.set_dashes(dash)
        return a
    def path(vertices,codes,c='black',lw=.6,fill=None):
        p=PathPatch(MPath(vertices,codes),facecolor=fill or 'none',edgecolor=c,lw=lw)
        ax.add_patch(p);return p
    def arrow(x,y,xx,yy,c='black',lw=1,scale=8,arc=0):
        a=FancyArrowPatch((x,y),(xx,yy),arrowstyle='-|>',mutation_scale=scale,
                          connectionstyle=f'arc3,rad={arc}',linewidth=lw,color=c,
                          shrinkA=0,shrinkB=0)
        ax.add_patch(a);return a
    def peaks(x,y,w,h,color,profile=0):
        # Decorative profiles copied schematically, never measurements.
        profiles=[[(.08,.35),(.15,.65),(.21,.42),(.28,.9),(.34,.3),(.54,.65),(.60,.42)],
                  [(.06,.25),(.12,.55),(.31,.9),(.39,.55),(.64,.3),(.72,.85)],
                  [(.04,.3),(.11,.8),(.16,.5),(.24,.2),(.36,.75),(.46,.35),(.55,.6)],
                  # Fine-tuned schematic: close to observed profile0, with
                  # small positional/amplitude differences and one weak extra peak.
                  [(.08,.33),(.15,.61),(.215,.40),(.28,.87),(.34,.33),(.54,.62),(.605,.46),(.78,.14)]]
        vv=[(x,y)]
        for a,b in profiles[profile%len(profiles)]:vv.extend([(x+(a-.025)*w,y),(x+a*w,y-b*h),(x+(a+.025)*w,y)])
        vv.append((x+w,y));ax.add_patch(Polygon(vv,closed=True,color=color,lw=0))
        line(x,y,x+w,y,color,.35)
    shaded=None;shaded_labels=[]
    def network(y,finetune=False):
        nonlocal shaded
        layers=[[(22,y+20),(22,y+42)],[(64,y+9),(64,y+31),(64,y+53)],
                [(106,y+9),(106,y+31),(106,y+53)],[(148,y+9),(148,y+31),(148,y+53)],
                [(190,y+20),(190,y+42)]]
        if finetune:
            shaded=Rectangle((38,y-25),162,118,facecolor='#ffe4eb',edgecolor='none')
            ax.add_patch(shaded)
            text(117,y-13,'Fine-tuned',size=theme_number('LARGE_TEXT_SIZE'),ha='center')
        for i in range(4):
            for a in layers[i]:
                for b in layers[i+1]:line(*a,*b,'#565656' if finetune else 'black',.85)
        for i,layer in enumerate(layers):
            for x,yy in layer:
                ax.add_patch(Circle((x,yy),9.1,facecolor='#7898bd' if finetune and i else BLUE,
                                    edgecolor='#092837',lw=.6,zorder=4))
        if finetune:
            for x in [39,160,201]:line(x,y-2,x,y+86,'black',.5,(1,1.6))
            shaded_labels.extend([text(106,y+80,'Trunk',ha='center'),text(182,y+80,'Head',ha='center')])
        return layers
    def signal_grid(x,y,values,color,finetune=False):
        cw=27.4; w=cw*5;h=76
        ax.add_patch(Rectangle((x,y),w,h,fill=False,lw=.65))
        for j in range(1,5):line(x+j*cw,y,x+j*cw,y+h,lw=.55)
        peaks(x+6,y+25,w-10,18,color,3 if finetune else 1)
        peaks(x+6,y+47,w-10,20,RED,0)
        for j,s in enumerate(values):text(x+(j+.5)*cw,y+66,s,size=5.4,bold=True,ha='center')
    def leaf(cx,cy,length,width,angle,color,serrated=False):
        a=math.radians(angle);u=(math.cos(a),math.sin(a));v=(-u[1],u[0])
        def pt(t,s):return (cx+t*u[0]+s*v[0],cy+t*u[1]+s*v[1])
        if serrated:
            vv=[pt(0,0)]
            for k in range(1,13):
                t=length*k/13;ww=width*math.sin(math.pi*k/13)*(.68 if k%2 else 1)
                vv.append(pt(t,ww))
            vv.append(pt(length,0))
            for k in range(12,0,-1):
                t=length*k/13;ww=width*math.sin(math.pi*k/13)*(.68 if k%2 else 1)
                vv.append(pt(t,-ww))
            ax.add_patch(Polygon(vv,facecolor=color,edgecolor='white',lw=.12))
        else:
            vv=[pt(0,0),pt(length*.3,width),pt(length*.85,width*.7),pt(length,0),
                pt(length*.85,-width*.7),pt(length*.3,-width),pt(0,0)]
            path(vv,[MPath.MOVETO]+[MPath.CURVE4]*6,c='white',lw=.15,fill=color)
    def flower(x,y,color,rad=2):
        for a in range(0,360,72):
            q=math.radians(a);ax.add_patch(Circle((x+rad*.9*math.cos(q),y+rad*.9*math.sin(q)),rad*.65,color=color,lw=0))
        ax.add_patch(Circle((x,y),rad*.35,color=color,lw=0))
    def arabidopsis(cx,base,variant=0):
        for j,a in enumerate([-165,-145,-120,-70,-40,-18]):
            leaf(cx,base,29+(j%3)*3,5.5,a,'#00b549')
        path([(cx,base),(cx+5,base-25),(cx+4,base-45),(cx+8,base-63)],
             [MPath.MOVETO]+[MPath.CURVE4]*3,c='#00a54a',lw=.45)
        for dx,dy in [(-10,-40),(7,-56),(-7,-65)]:
            line(cx+4,base-26,cx+dx,base+dy,'#00aa4d',.35)
            for xx,yy in [(-4,0),(2,-5),(6,1)]:flower(cx+dx+xx,base+dy+yy,'#bfc0bf',2.8)
    # Pre-processing: retain the original wording and grouping.
    text(270,15,'Pre-process',size=8,bold=True,italic=True,color=GREY,ha='center')
    for x,s in [(65,'Download'),(249,'QC & Align'),(437,'Tensors')]:text(x,60,s,size=7.4,bold=True,ha='center')
    cloud=[(43,128),(20,128),(14,99),(40,95),(40,72),(64,72),(76,89),
           (97,83),(113,112),(99,124),(84,125)]
    path(cloud,[MPath.MOVETO]+[MPath.CURVE4]*9+[MPath.LINETO],c='#7d7e7b',lw=2.3)
    ax.add_patch(Polygon([(52,95),(72,95),(72,118),(85,118),(62,142),(41,118),(52,118)],color='#7d7e7b',lw=0))
    arrow(138,113,176,113,lw=1.5,scale=12)
    for i,yy in enumerate([96,118,140]):peaks(197,yy,99,20,RED,i)
    arrow(315,113,353,113,lw=1.5,scale=12)
    text(416,81,'ATAC  ChIP  ...',size=6.5)
    for y,s in [(100,'bin1  0.12  0.05'),(119,'bin2  0.18  0.02'),(139,'bin3  0.00  0.11'),(159,'...')]:text(374,y,s,size=6.2)
    text(28,201,'A. thaliana genome',size=7.2,bold=True,italic=True)
    line(227,205,475,205,lw=1.0);arrow(301,196,322,196,lw=.8,scale=6)
    ax.add_patch(Rectangle((275,190),4,42,fill=False,edgecolor='#103746',lw=.5))
    path([(276,231),(272,260),(297,260),(279,231)],
         [MPath.MOVETO,MPath.LINETO,MPath.LINETO,MPath.LINETO],c='black',lw=.5)
    line(276,232,297,258,'black',.4,(1,1.5))
    text(145,264,'Input windows\n(196,608bp)',size=6.5,ha='center')
    line(221,259,429,259,lw=.95,dash=(9,3))
    line(433,259,455,259,GREEN,1.0);line(458,259,483,259,YELLOW,1.0)
    text(318,284,'Training/Fine-tuning\n0.8',size=6.4,ha='center')
    text(447,238,'Validation\n0.1',size=6.5,color=GREEN,ha='center')
    text(483,282,'Testing\n0.1',size=6.5,color=YELLOW,ha='center')
    line(0,314,540,314,GREY,.6,(3,2.5))
    # Zero-shot.
    text(270,331,'Zero-shot',size=8,bold=True,italic=True,color=GREY,ha='center')
    text(110,366,'Enformer',size=7.4,bold=True,ha='center')
    network(376)
    line(197,394,234,363,lw=1,dash=(4,2));line(198,428,224,442,lw=1,dash=(4,2))
    text(234,366,'Human tracks',size=7.4,bold=True)
    for y,s in [(386,'1:ATAC:lung'),(406,'2:ChIP:H3K27me3:lung'),(426,'...'),(446,'5313:ATAC:kidney')]:text(234,y,s,size=6.1)
    peaks(402,391,126,12,BLUE,1);peaks(402,410,126,12,BLUE,2)
    signal_grid(397,422,['0','0','0.3','0','0.1'],BLUE)
    text(241,469,'True A. thaliana ATAC',size=6.3,italic=True)
    pearson_label(305,489)
    path([(452,501),(452,510),(465,510),(465,514),(466,510),(480,510),(480,501)],
         [MPath.MOVETO]+[MPath.LINETO]*6,lw=.4)
    text(465,534,'Prediction bin\n(128bp)',size=5.8,ha='center')
    line(0,569,540,569,GREY,.6,(3,2.5))
    # Fine-tuning: original head/trunk grouping and table values retained.
    text(270,586,'Fine-tune',size=8,bold=True,italic=True,color=GREY,ha='center')
    network(624,True)
    line(197,634,234,613,lw=1,dash=(4,2));line(198,675,224,690,lw=1,dash=(4,2))
    text(234,616,'A. thaliana tracks',size=7.3,bold=True,italic=True)
    for y,s in [(636,'1:ChIP:H3K27me3:leaf'),(656,'2:ChIP:H3K4me3:leaf'),(677,'...'),(694,'176:ATAC:root')]:text(234,y,s,size=6.1)
    peaks(404,638,126,13,PINK,3);peaks(404,657,126,12,PINK,0)
    signal_grid(397,673,['0.7','0.5','0.6','0.7','0.6'],PINK,finetune=True)
    text(241,719,'True A. thaliana ATAC',size=6.3,italic=True)
    pearson_label(305,740)
    def draw_phylogenetic_extension():
        # Applicability footer. These are conceptual species icons, not results.
        arrow(130,785,151,785,PURPLE,lw=2,scale=8)
        text(274,787,'Increasing phylogenetic distance',size=5.8,bold=True,color=PURPLE,ha='center')
        arrow(388,785,410,785,PURPLE,lw=2,scale=8)
        for xx,yy,curv in [(154,820,.18),(231,821,.16),(317,821,.14),(396,821,.11),(474,821,.09)]:
            arrow(69,821,xx,yy,PURPLE,lw=.8,scale=4,arc=-curv)
        arabidopsis(67,900);arabidopsis(151,901,1)
        # Brassica: lobed basal leaves and a yellow inflorescence.
        for a,l in [(-145,34),(-100,28),(-70,29),(-35,36)]:leaf(233,903,l,8,a,'#20572f',True)
        line(233,902,233,849,'#3c9b3b',.7)
        for dx,dy in [(-8,-10),(0,-18),(7,-9),(-5,-3),(5,2),(0,7)]:flower(233+dx,849+dy,'#ffdf00',2.6)
        # Original Poplar icon is a stylized yellow columnar crown.
        line(318,903,318,871,'#768824',.8)
        for x,y,w,h in [(318,858,27,73),(310,869,18,43),(326,868,17,44),(318,835,12,25)]:
            ax.add_patch(Ellipse((x,y),w,h,facecolor='#ffc600',edgecolor='none'))
        # Clover, with trifoliate green leaves and yellow upper foliage.
        for x,y,col in [(386,868,'#6eae25'),(406,881,'#5b9c25'),(412,846,'#cbdc00')]:
            line(390,903,x,y,'#68a22c',.55)
            for a in [-150,-90,-30]:leaf(x,y,17,6,a,col)
        # Tomato fruit and calyx.
        ax.add_patch(Ellipse((479,885),56,48,facecolor='#ed061f',edgecolor='none'))
        for a in [-170,-145,-110,-70,-35,-10]:leaf(478,864,22,3.3,a,'#329b2b')
        line(479,865,483,853,'#368e28',1)
        for x,s in [(65,'A. thaliana'),(151,'A. lyrata'),(233,'Brassica'),(318,'Poplar'),(394,'Clover'),(479,'Tomato')]:
            text(x,923,s,size=5.8,bold=True,italic=s.startswith('A.'),ha='center')
    if include_phylogenetic_extension:
        draw_phylogenetic_extension()
    # Assert label bounds, including the source's long assay descriptions.
    fig.canvas.draw();renderer=fig.canvas.get_renderer();wpx,hpx=fig.canvas.get_width_height()
    clipped=[]
    for a in ax.texts:
        b=a.get_window_extent(renderer)
        if b.x0<-.5 or b.y0<-.5 or b.x1>wpx+.5 or b.y1>hpx+.5:clipped.append(a.get_text())
    if clipped:raise RuntimeError(f'Text outside canvas: {clipped}')
    box=shaded.get_window_extent(renderer)
    shade_checks={}
    for label in shaded_labels:
        bb=label.get_window_extent(renderer)
        shade_checks[label.get_text()]=bool(box.x0<=bb.x0 and box.y0<=bb.y0 and box.x1>=bb.x1 and box.y1>=bb.y1)
    assert all(shade_checks.values()),shade_checks
    assert len([l for l in LABELS if l['text']=='Pearson’s ' and not l['italic']])==2
    assert len([l for l in LABELS if l['text']=='r' and l['italic']])==2
    assert not any(l['text']=='Pearson’s R' or 'Prediction Bin' in l['text'] for l in LABELS)
    for ext in ['svg','pdf','png']:
        meta={'Creator':'Phytoformer reproducible ED1 reconstruction'}
        if ext=='svg':meta['Date']=None
        if ext=='pdf':meta.update(CreationDate=None,ModDate=None)
        fig.savefig(out/f'Extended_data_fig1.{ext}',dpi=theme_number('FIGURE_PREVIEW_DPI'),metadata=meta)
    (out/'LABELS.json').write_text(json.dumps(LABELS,indent=2))
    def ident(p):return dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size)
    manifest=dict(status='STAGED_NOT_PROMOTED',command=sys.argv,python=sys.version,
        matplotlib=matplotlib.__version__,width_mm=width,height_mm=height,
        original_coordinates=[540,960],canvas_coordinates=[540,canvas_height],
        include_phylogenetic_extension=include_phylogenetic_extension,
        shaded_label_containment=shade_checks,qc_peak_height=20,
        schematic_profile_ids={'zero_shot':1,'fine_tuned':3,'observed':0},
        base_source=json.loads((HERE/'BASE_SOURCE.json').read_text()),
        theme=ident(THEME),fonts=[ident(REGULAR),ident(BOLD)],
        source=ident(Path(__file__).resolve()),text_objects=len(LABELS),text_outside_canvas=clipped,
        limitations=['No editable PowerPoint original located in bounded project search',
                     'Hand-reconstructed plant silhouettes, cloud outline, and decorative signal profiles',
                     'Original bitmap does not encode exact paths, original font settings, or icon sources',
                     'Italic labels are editable vector outlines with a 12-degree oblique transform; other labels remain SVG text',
                     'Illustrative profiles edited by author request; numeric example values unchanged; no scientific result recomputed'])
    manifest['exports']=[ident(out/f'Extended_data_fig1.{e}') for e in ['svg','pdf','png']]
    (out/'BUILD_MANIFEST.json').write_text(json.dumps(manifest,indent=2))
    plt.close(fig);print(json.dumps(manifest,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True)
    p.add_argument('--include-phylogenetic-extension',action='store_true',
                   help='Restore the reusable species/phylogenetic footer and full canvas.')
    args=p.parse_args();build(args.out.resolve(),args.include_phylogenetic_extension)
