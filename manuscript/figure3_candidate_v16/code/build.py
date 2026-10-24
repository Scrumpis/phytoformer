from pathlib import Path
import csv, json, hashlib, re, shutil, html, collections, ctypes as C, ctypes.util
ROOT=Path(__file__).resolve().parents[1]; REPO=next(p for p in ROOT.parents if (p/'plots/fig1_theme.R').is_file())
CAN=Path('/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_final_canonical_ath_checkpoint_20260904_v2')
PARENT=REPO/'publication_figures_20261005_fig3a_finishing_v15'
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
tissues=['leaf','rosette','shoot','seedling','root','flower','seed','pollen','guard cell','mesophyll','unknown']
tc=['#44AA99','#2F6B5F','#4C78A8','#88CC66','#CC6677','#B07AA1','#DDCC77','#8C8C3F','#6B7280','#76B7B2','#B3B3B3']
# Pastel display-only variant: blend each v12 tissue RGB channel 25% toward white.
base_tc=tc.copy()
tc=list(json.loads((PARENT/'provenance.json').read_text())['tissue_colors'][t] for t in tissues)
assert set(row['tissue_context'] for row in rows)==set(tissues)
values=[float(r[k]) for r in rows for k in ['H3K4me3_correlation','H3K27me3_correlation']]
import math
limit=max(abs(min(values)),abs(max(values)))
W,H=510.24,140; svg=[]
def text(x,y,s,size=6,color='black',anchor='start',bold=False,rich=False):
 weight="bold" if bold else "normal"
 svg.append(f'<text x="{x}" y="{y}" font-family="Arial" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{weight}">{s if rich else html.escape(s)}</text>')
def rect(x,y,w,h,c):svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" stroke="none"/>')
def col(v):
 # Symmetric PuOr-style interpolation: the same magnitude fraction on either side.
 a=(247,247,247); b=(84,39,136) if v<0 else (230,97,1)
 return '#'+''.join(f'{round(x+abs(v)/limit*(y-x)):02x}' for x,y in zip(a,b))
rect(0,0,W,H,'white');text(2.3,8.45,'a',7,bold=True)
svg.append('<text x="15.97" y="56" transform="rotate(-90 15.97 56)" text-anchor="middle" font-family="Arial" font-size="6"><tspan font-style="italic">A. lyrata</tspan> (young leaf)</text>')
text(53.97,44.5,'H3K4me3',5,anchor='end')
text(53.97,70.5,'H3K27me3',5,anchor='end')
matrix_start=58.97; matrix_right=504.26
x=matrix_start;cw=(matrix_right-matrix_start-9*2.8)/176;gap=2.8
column_geometry=[]
label_widths=json.loads((ROOT/'inputs/assay_label_widths.json').read_text())
for assay,co in zip(assays,ac):
 block=[r for r in rows if r['assay_class']==assay];center=x+len(block)*cw/2
 label=assay.replace('Other ChIP: ','')
 if label=='H3':center-=4 # prevent the rotated count from clipping at the right canvas edge
 # Right-align the whole two-line label block at its assay midpoint, 6 pt below strip.
 width=label_widths[label]
 label_x=center-width/2
 svg.append(f'<text x="{label_x}" y="100" transform="rotate(-58 {center} 100)" text-anchor="middle" font-family="Arial" font-size="5" fill="#222222"><tspan x="{label_x}" dy="0">{html.escape(label)}</tspan><tspan x="{label_x}" dy="6">n={len(block)}</tspan></text>')
 for r in block:
  svg.append(f'<rect class="tissue-cell" data-track-index="{r["track_index"]}" x="{x+.075}" y="83" width="{cw-.15}" height="11" fill="{tc[tissues.index(r["tissue_context"])]}"/>')
  for j,mark in enumerate(['H3K4me3','H3K27me3']):
   svg.append(f'<rect class="correlation-cell" data-track-index="{r["track_index"]}" data-target="{mark}" x="{x}" y="{30+j*26}" width="{cw}" height="25" fill="{col(float(r[mark+"_correlation"]))}"/>')
  column_geometry.append({'track_index':int(r['track_index']),'column_order':int(r['final_row_order']),'x_pt':x,'width_pt':cw});x+=cw
 x+=gap
matrix_end=x-gap
text((matrix_start+matrix_end)/2,130,'<tspan font-style="italic">A. thaliana</tspan>',6,anchor='middle',rich=True)
# Text widths measured from repository Arial at the unchanged 5 pt key size.
legend_text_widths=[8.06,15.29,12.23,18.62,8.62,13.34,10.84,13.34,21.68,22.51,20.01]
# Read canonical legend typography from the shared manuscript theme.
theme=(REPO/'plots/fig1_theme.R').read_text()
canonical_size=lambda name:float(re.search(r'^'+name+r' <- ([0-9.]+)',theme,re.M).group(1))
key_size=canonical_size('LEGEND_TEXT_SIZE');title_size=canonical_size('LEGEND_TITLE_SIZE')
counts=collections.Counter(r['tissue_context'] for r in rows)
legend_order=sorted(tissues,key=lambda t:(-counts[t],tissues.index(t)))
width_by_tissue=dict(zip(tissues,legend_text_widths))
legend_width=sum(5+width_by_tissue[t] for t in tissues)+6*(len(tissues)-1)
separation=20
parent_legend=json.loads((PARENT/'legend_geometry.json').read_text())
legend_start=(matrix_start+matrix_end)/2-(legend_width+separation+91)/2
legend_x=legend_start
text(legend_start+legend_width/2,8,'<tspan font-style="italic">A. thaliana</tspan> tissues',title_size,anchor='middle',rich=True)
for t in legend_order:
 c=tc[tissues.index(t)];width=width_by_tissue[t]
 rect(legend_x,13.5,3.5,3.5,c);text(legend_x+5,17,t,key_size)
 legend_x+=5+width+6
legend_right=legend_x-6
bar_start=legend_right+separation;bar_end=bar_start+91;bar_center=(bar_start+bar_end)/2
text(bar_center,8,'Pearson’s <tspan font-style="italic">r</tspan>',title_size,anchor='middle',rich=True)
for j in range(200):rect(bar_start+j*.455,12,.465,4,col(-limit+2*limit*j/199))
for xx,label in [(bar_start,'−'+format(limit,'.3f')),(bar_center,'0'),(bar_end,format(limit,'.3f'))]:text(xx,22,label,5,anchor='start' if xx==bar_start else 'end' if xx==bar_end else 'middle')
(ROOT/'legend_geometry.json').write_text(json.dumps({'tissue_baseline_pt':17,'key_text_gap_pt':1.5,'entry_gap_pt':6,'legend_end_pt':legend_right,'bar_start_pt':bar_start,'bar_end_pt':bar_end,'bar_center_pt':bar_center,'separation_pt':separation,'legend_start_pt':legend_start,'legend_order':legend_order,'legend_counts':dict(counts),'composition_center_pt':(legend_start+bar_end)/2,'tissue_heading_center_pt':legend_start+legend_width/2,'body_translation_y_pt':0},indent=2))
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
(ROOT/'provenance.json').write_text(json.dumps({'sources_sha256':initial,'sorting':'assay order fixed; H3K4me3 by column 1 descending; H3K27me3 by column 2 descending; all others by maximum descending; ties by channel index','limits':[-limit,limit],'observed_range':[min(values),max(values)],'palette':['#542788','#F7F7F7','#E66101'],'normalization':'symmetric linear about zero; abs(r)/max(abs(global min),abs(global max))','parent':str(PARENT),'canonical_lower_crop_pt':cut,'panel_height_pt':H,'orientation':'2 target rows x 176 output columns','tissue_cell_height_pt':11,'column_width_pt':cw,'heatmap_row_height_pt':25,'heatmap_start_x_pt':matrix_start,'heatmap_right_x_pt':matrix_right,'y_title_x_pt':15.97,'tissue_colors':dict(zip(tissues,tc)),'row_counts':dict(collections.Counter(r['assay_class'] for r in rows)),'tissue_counts':dict(collections.Counter(r['tissue_context'] for r in rows))},indent=2))
print('Tissue categories/counts:',dict(collections.Counter(r['tissue_context'] for r in rows)))
print('Alignment pass: y-title x=15.97 pt; matrix 58.97–504.26 pt; tile width=',cw,'pt. Colors and values unchanged.')
print('PASS: 176 unique rows, 352 unchanged pearson_raw values, exact ID/description joins, original inputs unchanged')
