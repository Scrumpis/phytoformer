"""Exact base-weighted ranking for piecewise constant model scores."""
import numpy as np

def from_counts(positive, negative):
    """Descending tied-score group counts; AP uses noninterpolated step integration."""
    p=np.asarray(positive,float);n=np.asarray(negative,float);P=p.sum();N=n.sum()
    if P<=0 or N<=0:
        return dict(auroc=np.nan,ap=np.nan,prevalence=P/(P+N) if P+N else np.nan)
    tp=np.cumsum(p);fp=np.cumsum(n)
    precision=np.divide(tp,tp+fp,out=np.zeros_like(tp),where=(tp+fp)>0)
    return dict(auroc=float(np.sum(p*(N-fp+.5*n))/(P*N)),
                ap=float(np.sum((p/P)*precision)),prevalence=float(P/(P+N)))

def grouped(scores, positive, total, clusters):
    scores=np.asarray(scores,float);positive=np.asarray(positive,float);total=np.asarray(total,float)
    assert np.all(np.isfinite(scores)) and np.all(positive>=0) and np.all(total>=positive)
    unique=np.unique(scores);group=len(unique)-1-np.searchsorted(unique,scores)
    names,ci=np.unique(clusters,return_inverse=True)
    p=np.zeros((len(names),len(unique)));n=np.zeros_like(p)
    np.add.at(p,(ci,group),positive);np.add.at(n,(ci,group),total-positive)
    return unique[::-1],p,n,names

def summarize(scores,positive,total,clusters,multiplicities=None):
    levels,p,n,names=grouped(scores,positive,total,clusters)
    point=from_counts(p.sum(0),n.sum(0))
    point.update(positive_bp=float(p.sum()),eligible_bp=float(p.sum()+n.sum()),clusters=len(names),
                 ap_lift=point['ap']/point['prevalence'] if point['prevalence'] else np.nan)
    samples=[]
    if multiplicities is not None:
        assert multiplicities.shape[1]==len(names)
        for counts in multiplicities:
            z=from_counts(counts@p,counts@n);samples.append([z['auroc'],z['ap'],z['prevalence']])
        samples=np.asarray(samples)
        for k,key in enumerate(['auroc','ap','prevalence']):
            point[key+'_lo'],point[key+'_hi']=np.nanquantile(samples[:,k],[.025,.975]).tolist()
        point['bootstrap_valid']=int(np.isfinite(samples[:,0]).sum())
    return point,samples,(levels,p.sum(0),n.sum(0))

def weighted_quantiles(values,weights,quantiles=(0,.25,.5,.75,1)):
    v=np.asarray(values);w=np.asarray(weights);keep=w>0;v=v[keep];w=w[keep]
    if not len(v):return [np.nan]*len(quantiles)
    idx=np.argsort(v,kind='stable');v=v[idx];w=w[idx]
    return v[np.minimum(np.searchsorted(np.cumsum(w),np.asarray(quantiles)*w.sum(),side='left'),len(v)-1)].tolist()
