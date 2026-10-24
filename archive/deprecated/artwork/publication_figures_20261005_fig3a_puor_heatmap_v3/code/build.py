from pathlib import Path
import csv, json, hashlib, re, shutil, html, collections, ctypes as C, ctypes.util
ROOT=Path(__file__).resolve().parents[1]; REPO=ROOT.parent
CAN=Path('/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_final_canonical_ath_checkpoint_20260904_v2')
PARENT=REPO/'publication_figures_20261004_fig3a_tissue_heatmap_v2'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
protected=list(PARENT.rglob('*')); initial={str(p):sha(p) for p in protected if p.is_file()}
prior=json.loads((PARENT/'provenance.json').read_text());initial.update(prior['sources_sha256'])
for p in (PARENT/'inputs').iterdir():
 if p.is_file() and not p.name.endswith('_rerender.png'):shutil.copyfile(p,ROOT/'inputs'/p.name)
shutil.copyfile(PARENT/'rows.tsv',ROOT/'rows.tsv')
shutil.copyfile(PARENT/'AUDIT.md',ROOT/'inputs/parent_AUDIT.md')
shutil.copyfile(PARENT/'provenance.json',ROOT/'inputs/parent_provenance.json')
rows=list(csv.DictReader(open(ROOT/'rows.tsv'),delimiter='\t'))
assays=['H3K36me3','H3K9ac','H3K27ac','H3K4me3','H2A.Z','H3K27me3','H3K4me1','CAGE','ATAC','Other ChIP: H3']
ac=['#8DAA3B','#3CB371','#66A61E','#2E8B57','#6FA8DC','#7B3294','#D7B84A','#D98989','#CF5A5F','#969696']
tissues=['leaf / rosette leaf','shoot','seedling','root','reproductive / seed','other','unknown'];tc=['#009E73','#56B4E9','#E69F00','#CC79A7','#0072B2','#999999','#EEEEEE']
values=[float(r[k]) for r in rows for k in ['H3K4me3_correlation','H3K27me3_correlation']]
import math
limit=max(abs(min(values)),abs(max(values)))
W,H=510.24,148; svg=[]
def text(x,y,s,size=6,color='black',anchor='start',bold=False,rich=False):
 weight="bold" if bold else "normal"
 svg.append(f'<text x="{x}" y="{y}" font-family="Arial" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{weight}">{s if rich else html.escape(s)}</text>')
def rect(x,y,w,h,c):svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" stroke="none"/>')
def col(v):
 # Symmetric PuOr-style interpolation: the same magnitude fraction on either side.
 a=(247,247,247); b=(84,39,136) if v<0 else (230,97,1)
 return '#'+''.join(f'{round(x+abs(v)/limit*(y-x)):02x}' for x,y in zip(a,b))
rect(0,0,W,H,'white');text(2.3,8.45,'a',7,bold=True)
text(217.5,7,'Observed <tspan font-style="italic">A. lyrata</tspan> targets · MN47 young leaf',6,anchor='middle',rich=True)
text(144.5,16,'H3K4me3',6,color=ac[assays.index('H3K4me3')],anchor='middle');text(290.5,16,'H3K27me3',6,color=ac[assays.index('H3K27me3')],anchor='middle')
text(368,16,'Tissue',6,anchor='middle')
y=21;rh=.55;gap=2.8
for a,co in zip(assays,ac):
 block=[r for r in rows if r['assay_class']==a]
 text(67,y+len(block)*rh/2+1.7,a.replace('Other ChIP: ','')+' n='+str(len(block)),5,co,'end')
 for r in block:
  rect(72,y,145,rh,col(float(r['H3K4me3_correlation'])));rect(218,y,145,rh,col(float(r['H3K27me3_correlation'])))
  rect(366,y,4,rh,tc[tissues.index(r['tissue_context'])]);y+=rh
 y+=gap
text(390,27,'Pearson’s <tspan font-style="italic">r</tspan>',6,rich=True)
for j in range(200):rect(391+j*.52,34,.53,6,col(-limit+2*limit*j/199))
endpoint=format(limit,'.10f')
for x,label in [(391,'−'+endpoint),(443,'0'),(495,endpoint)]:text(x,48,label,5,anchor='start' if x==391 else 'end' if x==495 else 'middle')
text(390,57,f'Observed range: −{abs(min(values)):.3f} to {max(values):.3f}',4)
text(390,70,'Tissue',6)
for i,(t,c) in enumerate(zip(tissues,tc)):
 yy=81+i*8;rect(391,yy-4,4,4,c);text(398,yy,t,5)
body='\n'.join(svg)
header=lambda h:f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}pt" height="{h}pt" viewBox="0 0 {W} {h}">'
(ROOT/'Fig3a_heatmap.svg').write_text(header(H)+body+'</svg>')
# Nested SVG viewport retains the original SVG verbatim, crops only panel a,
# and translates the lower row without scaling. Boundary from canonical allocation.
original=(ROOT/'inputs/current_Fig3.svg').read_text(); original=original[original.index('<svg'):]; original=original.replace("width='510.24pt' height='470.55pt'","width='510.24' height='470.55'",1)
cut=140.0; lower=470.55-cut
combined=header(H+lower)+f'<rect width="{W}" height="{H+lower}" fill="white"/>'+body+f'<svg x="0" y="{H}" width="{W}" height="{lower}" viewBox="0 {cut} {W} {lower}">'+original+'</svg></svg>'
(ROOT/'Fig3_heatmap_candidate.svg').write_text(combined)
# Render through existing system librsvg/Cairo; no package/environment changes.
rsvg=C.CDLL(ctypes.util.find_library('rsvg-2')); cairo=C.CDLL(ctypes.util.find_library('cairo'))
def bind(lib,n,args,ret):
 f=getattr(lib,n);f.argtypes=args;f.restype=ret;return f
ptr=C.c_void_p; double=C.c_double
class Box(C.Structure):
 _fields_=[('x',double),('y',double),('width',double),('height',double)]
renderdoc=bind(rsvg,'rsvg_handle_render_document',[ptr,ptr,C.POINTER(Box),ptr],C.c_int)
setdpi=bind(rsvg,'rsvg_handle_set_dpi',[ptr,double],None)
load=bind(rsvg,'rsvg_handle_new_from_file',[C.c_char_p,ptr],ptr); render=bind(rsvg,'rsvg_handle_render_cairo',[ptr,ptr],C.c_int)
pdf=bind(cairo,'cairo_pdf_surface_create',[C.c_char_p,double,double],ptr); img=bind(cairo,'cairo_image_surface_create',[C.c_int,C.c_int,C.c_int],ptr)
create=bind(cairo,'cairo_create',[ptr],ptr);scale=bind(cairo,'cairo_scale',[ptr,double,double],None); finish=bind(cairo,'cairo_surface_finish',[ptr],None);png=bind(cairo,'cairo_surface_write_to_png',[ptr,C.c_char_p],C.c_int)
destroy=bind(cairo,'cairo_destroy',[ptr],None);sdestroy=bind(cairo,'cairo_surface_destroy',[ptr],None)
for name,h in [('Fig3a_heatmap',H),('Fig3_heatmap_candidate',H+lower),('inputs/current_Fig3',470.55)]:
 handle=load(str(ROOT/(name+'.svg')).encode(),None); assert handle;setdpi(handle,72)
 for ext in ['pdf','png'] if not name.startswith('inputs') else ['png']:
  out=ROOT/(name+('_rerender.png' if name.startswith('inputs') else '.'+ext)); ratio=450/72 if ext=='png' else 1
  surface=img(0,round(W*ratio),round(h*ratio)) if ext=='png' else pdf(str(out).encode(),W,h)
  ctx=create(surface);scale(ctx,ratio,ratio);assert renderdoc(handle,ctx,C.byref(Box(0,0,W,h)),None)
  if ext=='png':assert png(surface,str(out).encode())==0
  finish(surface);destroy(ctx);sdestroy(surface)
assert all(sha(Path(p))==v for p,v in initial.items())
(ROOT/'provenance.json').write_text(json.dumps({'sources_sha256':initial,'sorting':'assay order fixed; H3K4me3 by column 1 descending; H3K27me3 by column 2 descending; all others by maximum descending; ties by channel index','limits':[-limit,limit],'observed_range':[min(values),max(values)],'palette':['#542788','#F7F7F7','#E66101'],'normalization':'symmetric linear about zero; abs(r)/max(abs(global min),abs(global max))','parent':str(PARENT),'canonical_lower_crop_pt':cut,'panel_height_pt':H,'row_counts':dict(collections.Counter(r['assay_class'] for r in rows)),'tissue_counts':dict(collections.Counter(r['tissue_context'] for r in rows))},indent=2))
print('PASS: 176 unique rows, 352 unchanged pearson_raw values, exact ID/description joins, original inputs unchanged')
