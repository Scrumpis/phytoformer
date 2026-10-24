from pathlib import Path
import csv, json, hashlib, re, shutil, html, collections, ctypes as C, ctypes.util
ROOT=Path(__file__).resolve().parents[1]; REPO=ROOT.parent
CAN=Path('/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_final_canonical_ath_checkpoint_20260904_v2')
sources={'metadata.tsv':REPO/'preprocess/athaliana_tair10_targets.txt','H3K4me3_rankings.tsv':CAN/'evaluation_whole_genome/per_target/idx1__SRR1162929_avg2/rankings.tsv','H3K27me3_rankings.tsv':CAN/'evaluation_whole_genome/per_target/idx0__SRR1162931_avg2/rankings.tsv','current_Fig3.svg':CAN/'figure/Fig3.svg','current_Fig3.pdf':CAN/'figure/Fig3.pdf','current_Fig3.png':CAN/'figure/Fig3.png','EVALUATION_SUMMARY.json':CAN/'figure/EVALUATION_SUMMARY.json'}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
initial={str(p):sha(p) for p in sources.values()}
for name,p in sources.items(): shutil.copyfile(p,ROOT/'inputs'/name)
read=lambda name:list(csv.DictReader(open(ROOT/'inputs'/name),delimiter='\t'))
meta=read('metadata.tsv'); grids=[{int(r['pred_idx']):r for r in read(m+'_rankings.tsv')} for m in ['H3K4me3','H3K27me3']]
assert len(meta)==176 and all(set(g)==set(range(176)) for g in grids)
assays=['H3K36me3','H3K9ac','H3K27ac','H3K4me3','H2A.Z','H3K27me3','H3K4me1','CAGE','ATAC','Other ChIP: H3']
ac=['#8DAA3B','#3CB371','#66A61E','#2E8B57','#6FA8DC','#7B3294','#D7B84A','#D98989','#CF5A5F','#969696']
tissues=['leaf / rosette leaf','shoot','seedling','root','reproductive / seed','other','unknown']; tc=['#009E73','#56B4E9','#E69F00','#CC79A7','#0072B2','#999999','#EEEEEE']
exps=['standard / no explicit perturbation','environmental or biological treatment','mutant / transgenic / genetic perturbation','unclear']; ec=['#D9D9D9','#D55E00','#332288','#FFFFFF']
rows=[]
for m in meta:
 i=int(m['index']); d=m['description']; s=d.lower(); parts=s.split(':'); context=parts[-1].strip(); notes=[]
 assay=d.split(':')[1] if d.startswith('CHIP:') else d.split(':')[0]
 assay={'H2AZ':'H2A.Z','H3':'Other ChIP: H3'}.get(assay,assay); assert assay in assays
 if re.search(r'\broot',context): t='root'; reason='explicit root (organ takes precedence over seedling qualifier)'
 elif 'leaf' in context: t=tissues[0]; reason='explicit leaf'
 elif 'shoot' in context: t='shoot'; reason='explicit shoot'
 elif re.search(r'seedling',context): t='seedling'; reason='explicit seedling; age not used'
 elif re.search(r'\bseed\b|germinating_seed|endosperm|flower|pollen|sperm|microspore',context): t='reproductive / seed'; reason='explicit seed/reproductive identity'
 elif 'guard_cell' in context or 'mesophyll' in context: t='other'; reason='named cell type without explicit leaf source'; notes.append('guard cell/mesophyll retained as other, not inferred leaf')
 elif 'whole_rossette' in context: t='other'; reason='whole rosette does not specify isolated leaf'; notes.append('whole_rossette preserved as other')
 else: t='unknown'; reason='no explicit organ/developmental identity'; notes.append('germination process alone does not establish sampled tissue' if 'germination' in context else 'missing/ambiguous tissue')
 genetic=re.search(r'mutant|transgenic|ddm1|hta6712|eyfp-zf|35s_suc2',s)
 treatment=re.search(r'alcohol|coldtreatment|vernalization|infected|aba_|flg22|\d+ppm_co2_\d+h|6h_4c_then',s)
 ambiguous=re.search(r'\bk27\b|pollinated_styles_pgm|57h_light|6h_light|26h_light|constant_light|24_0h|27c',s)
 if genetic: e=exps[2]; er='explicit genetic marker: '+genetic.group()
 elif treatment: e=exps[1]; er='explicit treatment token: '+treatment.group()
 elif ambiguous: e='unclear'; er='ambiguous condition token: '+ambiguous.group(); notes.append(er)
 elif context: e=exps[0]; er='description present; no explicit perturbation token (not evidence of an untreated control)'
 else: e='unclear'; er='missing context'
 if 'strat_' in s: notes.append('stratification recorded as cultivation preparation, not treatment by itself')
 if 'humidity' in s: notes.append('humidity value alone does not establish perturbation')
 vals=[]
 for g in grids:
  r=g[i]; assert r['pred_identifier']==m['identifier'] and r['pred_description']==d
  vals.append(r['pearson_raw'])
 rows.append(dict(track_index=i,track_ID=m['identifier'],original_description=d,assay_class=assay,tissue_context=t,experimental_context=e,H3K4me3_correlation=vals[0],H3K27me3_correlation=vals[1],tissue_assignment_reason=reason,experimental_assignment_reason=er,ambiguity_notes='; '.join(notes)))
def key(r):
 a=r['assay_class']; v=[float(r['H3K4me3_correlation']),float(r['H3K27me3_correlation'])]
 return (assays.index(a),-(v[0] if a=='H3K4me3' else v[1] if a=='H3K27me3' else max(v)),r['track_index'])
rows.sort(key=key)
for n,r in enumerate(rows,1):r['final_row_order']=n
with open(ROOT/'rows.tsv','w') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t');w.writeheader();w.writerows(rows)
W,H=510.24,320; svg=[]
def text(x,y,s,size=6,color='black',anchor='start'):
 svg.append(f'<text x="{x}" y="{y}" font-family="Arial" font-size="{size}" fill="{color}" text-anchor="{anchor}">{html.escape(s)}</text>')
def rect(x,y,w,h,c):svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" stroke="none"/>')
def col(v):
 # ColorBrewer PuOr, purple negative / orange positive, symmetric +/-1.
 a=(247,247,247); b=(94,60,153) if v<0 else (230,97,1)
 return '#'+''.join(f'{round(x+abs(v)*(y-x)):02x}' for x,y in zip(a,b))
rect(0,0,W,H,'white');text(2.3,8.45,'a',7)
text(95,15,'176 A. thaliana outputs → A. lyrata MN47',7)
text(150,27,'A. lyrata H3K4me3 — young leaf',6,anchor='middle');text(289,27,'A. lyrata H3K27me3 — young leaf',6,anchor='middle')
text(219,37,'Both targets: 16 h light / 8 h dark; 22.5 °C',5,anchor='middle')
text(370,27,'Tissue',5,anchor='middle');text(387,37,'Context',5,anchor='middle')
y=45; rh=1.15
for a,co in zip(assays,ac):
 block=[r for r in rows if r['assay_class']==a];text(91,y+len(block)*rh/2+1.7,a.replace('Other ChIP: ','')+'  n='+str(len(block)),5,co,'end')
 for r in block:
  rect(96,y,136,rh,col(float(r['H3K4me3_correlation'])));rect(234,y,136,rh,col(float(r['H3K27me3_correlation'])))
  rect(376,y,7,rh,tc[tissues.index(r['tissue_context'])]);rect(389,y,7,rh,ec[exps.index(r['experimental_context'])]);y+=rh
 y+=2
text(402,55,"Pearson’s r",6)
for j in range(100):rect(406,64+j*.65,8,.66,col(1-2*j/99))
for yy,label in [(67,'1'),(98.5,'0'),(131,'−1')]:text(418,yy,label,5)
# Legends below matrix, two columns, with full conservative labels.
text(96,277,'Tissue / context',6)
for i,(t,c) in enumerate(zip(tissues,tc)):
 x=96 if i<4 else 219; yy=288+(i if i<4 else i-4)*8
 rect(x,yy-4,5,5,c);text(x+8,yy,t,5)
text(338,277,'Experimental context',6)
for i,(e,c) in enumerate(zip(exps,ec)):
 yy=288+i*8;rect(338,yy-4,5,5,c);text(346,yy,e.replace(' / genetic perturbation',''),5)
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
(ROOT/'provenance.json').write_text(json.dumps({'sources_sha256':initial,'sorting':'assay order fixed; H3K4me3 by column 1 descending; H3K27me3 by column 2 descending; all others by maximum descending; ties by channel index','limits':[-1,1],'canonical_lower_crop_pt':cut,'panel_height_pt':H,'row_counts':dict(collections.Counter(r['assay_class'] for r in rows)),'tissue_counts':dict(collections.Counter(r['tissue_context'] for r in rows)),'experimental_counts':dict(collections.Counter(r['experimental_context'] for r in rows))},indent=2))
print('PASS: 176 unique rows, 352 unchanged pearson_raw values, exact ID/description joins, original inputs unchanged')
