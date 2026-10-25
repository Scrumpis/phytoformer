"""Update only the two c curves and their labels in the accepted v16 SVG.

Uses the established librsvg/Cairo vector export, leaving a/b SVG bytes intact.
Run with system Python and repository fontconfig, after Slurm completion checks.
"""
from pathlib import Path
import csv
import ctypes as C
import ctypes.util
import hashlib
import json
import math
import re
import xml.etree.ElementTree as ET

OUT=Path(__file__).resolve().parents[1]
REPO=OUT.parents[1]
PARENT=REPO/'manuscript/figure3_candidate_v16'
TICKS=[0.1,0.2,0.5,1,2,4,8,16,32]
COLORS={'H3K4me3':'#2E8B57','H3K27me3':'#7B3294'}

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def read(p):
    with Path(p).open() as f:
        return list(csv.DictReader(f,delimiter='\t'))

def fit(x,y):
    xm,ym=sum(x)/len(x),sum(y)/len(y)
    slope=sum((a-xm)*(b-ym) for a,b in zip(x,y))/sum((a-xm)**2 for a in x)
    return slope,ym-slope*xm

def export(svg_path,w,h):
    rsvg=C.CDLL(ctypes.util.find_library('rsvg-2'))
    cairo=C.CDLL(ctypes.util.find_library('cairo'))
    ptr=C.c_void_p; double=C.c_double
    class Box(C.Structure):
        _fields_=[('x',double),('y',double),('width',double),('height',double)]
    def bind(lib,name,args,ret):
        f=getattr(lib,name);f.argtypes=args;f.restype=ret;return f
    load=bind(rsvg,'rsvg_handle_new_from_file',[C.c_char_p,ptr],ptr)
    setdpi=bind(rsvg,'rsvg_handle_set_dpi',[ptr,double],None)
    render=bind(rsvg,'rsvg_handle_render_document',[ptr,ptr,C.POINTER(Box),ptr],C.c_int)
    pdf=bind(cairo,'cairo_pdf_surface_create',[C.c_char_p,double,double],ptr)
    img=bind(cairo,'cairo_image_surface_create',[C.c_int,C.c_int,C.c_int],ptr)
    create=bind(cairo,'cairo_create',[ptr],ptr)
    scale=bind(cairo,'cairo_scale',[ptr,double,double],None)
    finish=bind(cairo,'cairo_surface_finish',[ptr],None)
    png=bind(cairo,'cairo_surface_write_to_png',[ptr,C.c_char_p],C.c_int)
    destroy=bind(cairo,'cairo_destroy',[ptr],None)
    sdestroy=bind(cairo,'cairo_surface_destroy',[ptr],None)
    handle=load(str(svg_path).encode(),None);assert handle
    setdpi(handle,72)
    for ext in ['pdf','png']:
        dest=svg_path.with_suffix('.'+ext)
        assert not dest.exists(),dest
        ratio=450/72 if ext=='png' else 1
        surface=img(0,round(w*ratio),round(h*ratio)) if ext=='png' else pdf(str(dest).encode(),w,h)
        ctx=create(surface);scale(ctx,ratio,ratio)
        assert render(handle,ctx,C.byref(Box(0,0,w,h)),None)
        if ext=='png':assert png(surface,str(dest).encode())==0
        finish(surface);destroy(ctx);sdestroy(surface)

def main():
    validation=json.loads((OUT/'results/validation.json').read_text())
    assert validation['status']=='PASS'
    # This acceptance file is written only after sacct confirms COMPLETED/0:0.
    job=json.loads((OUT/'logs/job_acceptance.json').read_text())
    assert job['state']=='COMPLETED' and job['exit_code']=='0:0'
    assert str(job['job_id'])==validation['job_id']
    old=(PARENT/'Fig3_heatmap_candidate.svg').read_text()
    new=old
    rows=read(OUT/'results/enrichment_all_thresholds.tsv')
    previous=read(OUT/'audit/existing_results.tsv')
    transforms={}; changes=[]
    for mark,color in COLORS.items():
        before=sorted([r for r in previous if r['chromatin_mark']==mark],key=lambda r:float(r['peak_top_percent']))
        data=sorted([r for r in rows if r['chromatin_mark']==mark],key=lambda r:float(r['threshold_pct']))
        assert len(data)==17 and {float(r['threshold_pct']) for r in data}>=set(TICKS)
        candidates=[s for s in re.findall(r'<polyline\b[^>]+/>',old) if color in s and len(re.search(r"points=['\"]([^'\"]+)",s).group(1).split())==12]
        assert len(candidates)==1
        original=candidates[0]
        pts=[tuple(map(float,p.split(','))) for p in re.search(r"points=['\"]([^'\"]+)",original).group(1).split()]
        sx,ox=fit([math.log2(float(r['peak_top_percent'])) for r in before],[p[0] for p in pts])
        sy,oy=fit([float(r['fold_enrichment_over_random']) for r in before],[p[1] for p in pts])
        # Recover only the existing affine display mapping, not scientific data.
        transforms[mark]=dict(x_log2_slope=sx,x_offset=ox,y_slope=sy,y_offset=oy,maximum_original_mapping_residual_pt=max(max(abs(sx*math.log2(float(r['peak_top_percent']))+ox-x),abs(sy*float(r['fold_enrichment_over_random'])+oy-y)) for r,(x,y) in zip(before,pts)))
        assert transforms[mark]['maximum_original_mapping_residual_pt']<.01
        assert max(float(r['enrichment_fold']) for r in data) <= (16 if mark=='H3K4me3' else 15)
        points=[];markers=[]
        for r in data:
            q,fold=float(r['threshold_pct']),float(r['enrichment_fold'])
            assert math.isfinite(fold) and fold>=0
            x,y=sx*math.log2(q)+ox,sy*fold+oy
            points.append(f'{x:.6f},{y:.6f}')
            if q in TICKS:
                markers.append(f'<circle class="measured-threshold" data-mark="{mark}" data-threshold-pct="{q:g}" data-enrichment-fold="{fold:.17g}" cx="{x:.6f}" cy="{y:.6f}" r="1.25" style="fill: {color}; stroke: white; stroke-width: 0.35;"/>')
        replacement=re.sub(r"points=['\"][^'\"]+['\"]",'points="'+' '.join(points)+'"',original)
        replacement=replacement.replace('<polyline ',f'<polyline data-mark="{mark}" data-role="computed-enrichment-curve" ',1)+'\n'+'\n'.join(markers)
        assert new.count(original)==1
        new=new.replace(original,replacement)
        changes.append((original,replacement))
    label=re.search(r'<text\b[^>]*>Signal threshold \(%\)</text>',new)
    assert label
    replacement=re.sub(r' textLength="[^"]+"| textLength=\x27[^\x27]+\x27| lengthAdjust="[^"]+"| lengthAdjust=\x27[^\x27]+\x27','',label.group()).replace('Signal threshold (%)','Top predicted / observed bins (%)')
    new=new.replace(label.group(),replacement);changes.append((label.group(),replacement))
    baselines=re.findall(r'<text\b[^>]*>Random</text>',new)
    assert len(baselines)==2
    for label in baselines:
        replacement=re.sub(r' textLength="[^"]+"| textLength=\x27[^\x27]+\x27| lengthAdjust="[^"]+"| lengthAdjust=\x27[^\x27]+\x27','',label).replace('>Random<','>Random = 1<')
        # Center the annotation so it does not intersect the low-q rising curve.
        replacement=re.sub(r' x=[\x27"][^\x27"]+[\x27"]',' x="445.40" text-anchor="middle"',replacement,count=1)
        new=new.replace(label,replacement);changes.append((label,replacement))
    # Reversing the five targeted substitutions must recover every input byte.
    restored=new
    for a,b in reversed(changes):restored=restored.replace(b,a)
    assert restored==old
    full=OUT/'Fig3_v17.svg';assert not full.exists();full.write_text(new)
    panel=OUT/'Fig3c_v17.svg';assert not panel.exists()
    panel.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="156.24pt" height="330.55pt" viewBox="354 140 156.24 330.55">'+new+'</svg>')
    export(full,510.24,470.55)
    export(panel,156.24,330.55)
    (OUT/'plot_provenance.json').write_text(json.dumps(dict(parent_svg=str(PARENT/'Fig3_heatmap_candidate.svg'),parent_sha256=sha(PARENT/'Fig3_heatmap_candidate.svg'),data_source='results/enrichment_all_thresholds.tsv',data_sha256=sha(OUT/'results/enrichment_all_thresholds.tsv'),transforms=transforms,markers_per_mark=9,curve_vertices_per_mark=17,axis_label='Top predicted / observed bins (%)',baseline='Expected overlap for independent random sets of the actual selected sizes = 1',five_targeted_substitutions_only=True,other_svg_bytes_unchanged=True,export='system librsvg/Cairo, Arial fontconfig, PDF vector, PNG 450 dpi'),indent=2)+'\n')
    print('PASS: 34 computed vertices, 18 measured-tick markers; a/b SVG bytes preserved.')

if __name__=='__main__':
    main()
