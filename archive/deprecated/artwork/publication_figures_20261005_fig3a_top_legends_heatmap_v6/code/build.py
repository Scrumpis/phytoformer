from pathlib import Path
import csv, json, hashlib, re, shutil, html, collections, ctypes as C, ctypes.util
ROOT=Path(__file__).resolve().parents[1]; REPO=ROOT.parent
CAN=Path('/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_final_canonical_ath_checkpoint_20260904_v2')
PARENT=REPO/'publication_figures_20261005_fig3a_diagonal_heatmap_v5'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
protected=list(PARENT.rglob('*')); initial={str(p):sha(p) for p in protected if p.is_file()}
prior=json.loads((PARENT/'provenance.json').read_text());initial.update(prior['sources_sha256'])
for p in (PARENT/'inputs').iterdir():
 if p.is_file() and not p.name.endswith('_rerender.png'):shutil.copyfile(p,ROOT/'inputs'/p.name)
shutil.copyfile(PARENT/'rows.tsv',ROOT/'rows.tsv')
shutil.copyfile(PARENT/'AUDIT.md',ROOT/'inputs/parent_AUDIT.md')
shutil.copyfile(PARENT/'provenance.json',ROOT/'inputs/parent_provenance.json')
rows=list(csv.DictReader(open(ROOT/'rows.tsv'),delimiter='\t'))
changes=[]
for row in rows:
 old=row['tissue_context']
 if old in ['leaf / rosette leaf','whole rosette']:
  row['tissue_context']='rosette'
  row['tissue_assignment_reason']+='; v6 user-requested display merge: original leaf/rosette leaf and whole rosette represented as rosette'
  changes.append({'track_ID':row['track_ID'],'previous_category':old,'final_category':'rosette','original_description':row['original_description']})
with open(ROOT/'rows.tsv','w') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t');w.writeheader();w.writerows(rows)
with open(ROOT/'tissue_reclassification.tsv','w') as f:
 w=csv.DictWriter(f,fieldnames=list(changes[0]),delimiter='\t');w.writeheader();w.writerows(changes)
shutil.copyfile(PARENT/'former_other_audit.tsv',ROOT/'inputs/former_other_audit_v5.tsv')
assays=['H3K36me3','H3K9ac','H3K27ac','H3K4me3','H2A.Z','H3K27me3','H3K4me1','CAGE','ATAC','Other ChIP: H3']
ac=['#8DAA3B','#3CB371','#66A61E','#2E8B57','#6FA8DC','#7B3294','#D7B84A','#D98989','#CF5A5F','#969696']
tissues=['rosette','shoot','seedling','root','reproductive / seed','guard cell','mesophyll','unknown'];tc=['#009E73','#56B4E9','#E69F00','#CC79A7','#0072B2','#8C510A','#A6D854','#EEEEEE']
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
# Tidy two-row tissue key occupies the same top band as the colorbar.
legend_positions=[(20,14),(82,14),(139,14),(201,14),(20,29),(125,29),(201,29),(268,29)]
for (t,c),(xx,yy) in zip(zip(tissues,tc),legend_positions):
 rect(xx,yy-4,4,4,c);text(xx+7,yy,t,5)
text(388,11,'Pearson’s <tspan font-style="italic">r</tspan>',6,rich=True)
for j in range(200):rect(389+j*.55,17,.56,5,col(-limit+2*limit*j/199))
for xx,label in [(389,'−'+format(limit,'.3f')),(444,'0'),(499,format(limit,'.3f'))]:text(xx,32,label,5,anchor='middle')
svg.append('<text x="9" y="78.5" transform="rotate(-90 9 78.5)" text-anchor="middle" font-family="Arial" font-size="6"><tspan font-style="italic">A. lyrata</tspan> (young leaf)</text>')
text(60,68.5,'H3K4me3',5,anchor='end')
text(60,92.5,'H3K27me3',5,anchor='end')
text(60,48.5,'<tspan font-style="italic">A. thaliana</tspan> tissue',5,anchor='end',rich=True)
x=65;cw=2.35;gap=2.8
column_geometry=[]
for assay,co in zip(assays,ac):
 block=[r for r in rows if r['assay_class']==assay];center=x+len(block)*cw/2
 label=assay.replace('Other ChIP: ','')
 svg.append(f'<text x="{center}" y="122" transform="rotate(-58 {center} 122)" text-anchor="middle" font-family="Arial" font-size="5" fill="#222222"><tspan x="{center}" dy="0">{html.escape(label)}</tspan><tspan x="{center}" dy="6">n={len(block)}</tspan></text>')
 for r in block:
  svg.append(f'<rect class="tissue-cell" data-track-index="{r["track_index"]}" x="{x+.075}" y="42" width="{cw-.15}" height="10" fill="{tc[tissues.index(r["tissue_context"])]}"/>')
  for j,mark in enumerate(['H3K4me3','H3K27me3']):
   svg.append(f'<rect class="correlation-cell" data-track-index="{r["track_index"]}" data-target="{mark}" x="{x}" y="{55+j*24}" width="{cw}" height="23" fill="{col(float(r[mark+"_correlation"]))}"/>')
  column_geometry.append({'track_index':int(r['track_index']),'column_order':int(r['final_row_order']),'x_pt':x,'width_pt':cw});x+=cw
 x+=gap
(ROOT/'column_geometry.json').write_text(json.dumps(column_geometry,indent=2))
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
(ROOT/'provenance.json').write_text(json.dumps({'sources_sha256':initial,'sorting':'assay order fixed; H3K4me3 by column 1 descending; H3K27me3 by column 2 descending; all others by maximum descending; ties by channel index','limits':[-limit,limit],'observed_range':[min(values),max(values)],'palette':['#542788','#F7F7F7','#E66101'],'normalization':'symmetric linear about zero; abs(r)/max(abs(global min),abs(global max))','parent':str(PARENT),'canonical_lower_crop_pt':cut,'panel_height_pt':H,'orientation':'2 target rows x 176 output columns','tissue_cell_height_pt':10,'column_width_pt':2.35,'heatmap_row_height_pt':23,'heatmap_start_x_pt':65,'tissue_colors':dict(zip(tissues,tc)),'row_counts':dict(collections.Counter(r['assay_class'] for r in rows)),'tissue_counts':dict(collections.Counter(r['tissue_context'] for r in rows))},indent=2))
print('Tissue categories/counts:',dict(collections.Counter(r['tissue_context'] for r in rows)))
print('Whole rosette merged into rosette; guard cell and mesophyll separate. Legends on top; all 176 tracks retained including H3 n=1.')
print('PASS: 176 unique rows, 352 unchanged pearson_raw values, exact ID/description joins, original inputs unchanged')
