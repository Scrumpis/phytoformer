"""Unmodified primary AP/overlap functions from the hash-verified producer."""
import numpy as np
def covered(intervals,mask):
    if not len(intervals): return np.empty(0,dtype=np.int64)
    if not len(mask): return np.zeros(len(intervals),dtype=np.int64)
    prefix=np.r_[0,np.cumsum(mask[:,1]-mask[:,0])]
    def F(x):
        j=np.searchsorted(mask[:,0],x,side='right')-1;k=np.maximum(j,0)
        return np.where(j<0,0,prefix[k]+np.clip(x-mask[k,0],0,mask[k,1]-mask[k,0]))
    return F(intervals[:,1])-F(intervals[:,0])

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
