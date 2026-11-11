"""Local audit mathematics; interval primitives snapshotted from the sealed parent."""
from intervals import *
from collections import defaultdict
from scipy.stats import rankdata

H=Path(__file__).resolve().parents[1]; R=H.parents[1]
GW=R/'audit/fig3c_peak_precision_recall_20261108'
BIN=R/'audit/fig3c_genomewide_metadata_matched_20261108'
PRE=R/'audit/fig3c_tss_window_repeat_assessment_20261108'
GFF=Path('/mnt/gs21/scratch/john7932/enformer/alyrata/preprocess/Alyrata_384_v2.1.gene.gff3')
FASTA=GFF.parent/'Alyrata_384_v1_scaffolds1_15.fa'

def covered(intervals,mask):
    if not len(intervals): return np.empty(0,dtype=np.int64)
    if not len(mask): return np.zeros(len(intervals),dtype=np.int64)
    prefix=np.r_[0,np.cumsum(mask[:,1]-mask[:,0])]
    def F(x):
        j=np.searchsorted(mask[:,0],x,side='right')-1;k=np.maximum(j,0)
        return np.where(j<0,0,prefix[k]+np.clip(x-mask[k,0],0,mask[k,1]-mask[k,0]))
    return F(intervals[:,1])-F(intervals[:,0])

def region(g,name,length):
    s,e,t=int(g['start']),int(g['end']),int(g['tss'])
    if name=='gene_body': a,b=s,e
    elif name=='gene_body_pm1kb': a,b=s-1000,e+1000
    elif name=='tss_minus1_plus2kb':
        a,b=(t-1000,t+2000) if g['strand']=='+' else (t-2000+1,t+1000+1)
    else:
        radius={'tss_pm1kb':1000,'tss_pm2kb':2000}[name];a,b=t-radius,t+radius
    return max(0,a),min(length,b)

def masked_stats(pred,ref,mask):
    pidx=np.flatnonzero(covered(pred,mask)>0); ridx=np.flatnonzero(covered(ref,mask)>0)
    p,r=pred[pidx],ref[ridx]; pw=np.diff(p,axis=1).ravel();rw=np.diff(r,axis=1).ravel()
    pc,rc=covered(p,mask),covered(r,mask);pi,ri,ov=edges(p,r)
    if len(pi): ov=covered(np.c_[np.maximum(p[pi,0],r[ri,0]),np.minimum(p[pi,1],r[ri,1])],mask)
    bp=int(pc.sum());rbp=int(rc.sum());ib=int(ov.sum());rows=[];flags={}
    for rule in ['any','reciprocal50']:
        hit=ov>0
        if rule=='reciprocal50': hit&=(2*ov>=pw[pi])&(2*ov>=rw[ri])
        ph=np.bincount(pi[hit],minlength=len(p))>0;rh=np.bincount(ri[hit],minlength=len(r))>0
        rows.append(dict(overlap_rule=rule,predicted_intervals=len(p),experimental_intervals=len(r),
            matched_predicted=int(ph.sum()),recovered_experimental=int(rh.sum()),
            precision=float(ph.mean()) if len(p) else None,recall=float(rh.mean()) if len(r) else None,
            unsupported_fraction=float((~ph).mean()) if len(p) else None,
            predicted_bp=bp,experimental_bp=rbp,intersection_bp=ib,
            bp_precision=ib/bp if bp else None,bp_recall=ib/rbp if rbp else None,
            bp_iou=ib/(bp+rbp-ib) if bp+rbp-ib else None,
            predicted_partially_observed=int((pc<pw).sum()),experimental_partially_observed=int((rc<rw).sum())))
        flags[rule]=(pidx,ph,ridx,rh)
    return rows,flags

def pr_curve(y,score,weight=None):
    """AP is sum(delta recall * precision), grouping exact score ties."""
    y=np.asarray(y,bool);score=np.asarray(score,float)
    w=np.ones(len(y)) if weight is None else np.asarray(weight,float)
    assert len(y)==len(score)==len(w) and np.isfinite(score).all() and (w>0).all()
    total=float(w.sum());positive=float(w[y].sum())
    if not positive: return None,np.array([]),np.array([]),np.array([])
    order=np.argsort(-score,kind='stable');s=score[order];ww=w[order];yy=y[order]
    ends=np.r_[np.flatnonzero(s[1:]!=s[:-1]),len(s)-1]
    tp=np.cumsum(ww*yy)[ends]; pp=np.cumsum(ww)[ends]
    recall=tp/positive;precision=tp/pp
    ap=float(np.sum(np.diff(np.r_[0,recall])*precision))
    return ap,recall,precision,s[ends]

def tie_hash(coords):
    x=np.asarray(coords,dtype=np.uint64)+np.uint64(20261109)
    with np.errstate(over='ignore'):
        x=(x^(x>>np.uint64(30)))*np.uint64(0xbf58476d1ce4e5b9)
        x=(x^(x>>np.uint64(27)))*np.uint64(0x94d049bb133111eb)
    return x^(x>>np.uint64(31))

def budget_selection(score,weights,budget,keys):
    order=np.lexsort((tie_hash(keys),-score));cum=np.r_[0,np.cumsum(weights[order])]
    k=int(np.argmin(np.abs(cum-budget)));sel=np.zeros(len(score),bool);sel[order[:k]]=True
    assert abs(int(weights[sel].sum())-budget)<=128
    return sel

def expected_topk(y,score,k):
    """Expected positive count under uniform ties at a label-independent cutoff."""
    if not k:return None,0.
    cut=np.partition(score,len(score)-k)[len(score)-k]
    above=score>cut;tie=score==cut
    tp=float(y[above].sum()+(k-int(above.sum()))*y[tie].mean())
    return tp/k,tp/float(y.sum()) if y.any() else None

def gene_summaries(coords,values,regions,runs):
    """Exact overlap-weighted mean, max, count; no zero imputation at gaps."""
    means=[];maxima=[];bp=[]
    for s,e in regions:
        lo=np.searchsorted(coords,s-127);hi=np.searchsorted(coords,e)
        weights=np.maximum(0,np.minimum(coords[lo:hi]+128,e)-np.maximum(coords[lo:hi],s))
        n=int(weights.sum());bp.append(n)
        means.append(float(np.dot(values[lo:hi],weights)/n) if n else np.nan)
        maxima.append(float(values[lo:hi].max()) if n else np.nan)
    return np.array(means),np.array(maxima),np.array(bp)

def aggregate(rows,keys,metrics,prefix):
    cells=defaultdict(list)
    for row in rows: cells[tuple(row[k] for k in keys)+(row['independent_group'],)].append(row)
    groups=[]
    for key,rr in cells.items():
        d=dict(zip(keys,key[:-1]));d.update(independent_group=key[-1],n_outputs=len(rr),channels=','.join(str(x['channel_index']) for x in rr))
        for m in metrics:
            v=[r[m] for r in rr if r.get(m) is not None and np.isfinite(r[m])]
            d[m]=float(np.mean(v)) if v else None;d['n_defined_'+m]=len(v)
        groups.append(d)
    table(H/'results'/f'{prefix}_BY_STUDY_GROUP.tsv',groups)
    cells=defaultdict(list)
    for g in groups: cells[tuple(g[k] for k in keys)].append(g)
    summary=[]
    for key,rr in cells.items():
        d=dict(zip(keys,key));expected=15 if d['mark']=='H3K4me3' else 28
        for m in metrics:
            v=np.array([g[m] for g in rr if g[m] is not None]);n=len(v)
            summary.append(dict(d,metric=m,mean=float(v.mean()) if n else None,
                sd=float(v.std(ddof=1)) if n>1 else None,se=float(v.std(ddof=1)/np.sqrt(n)) if n>1 else None,
                n_groups=n,expected_groups=expected,missing_groups=expected-n))
    table(H/'results'/f'{prefix}_SUMMARY.tsv',summary)
    return groups,summary

def seal(folder):
    n=0
    for line in (folder/'SHA256SUMS').read_text().splitlines():
        h,p=line.split('  ',1);assert sha(folder/p)==h,(folder,p);n+=1
    return dict(path=str(folder),entries=n,seal_sha256=sha(folder/'SHA256SUMS'))
