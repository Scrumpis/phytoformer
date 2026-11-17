"""Independent raw-input reconstruction primitives; primary region AP only.

No threshold interpolation or cached gene-score implementation is used.
"""
import numpy as np
import pyBigWig
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
S=10**9

def record(path,role):
    raise RuntimeError("Bind the verified input recorder before reading data")

def enc(c):return int(c.split('_')[1])*S

def arr(a):return np.asarray(a,dtype=np.int64).reshape(-1,2)

def merge(a):
    out=[]
    for s,e in sorted(map(tuple,a)):
        if out and s<=out[-1][1]:out[-1][1]=max(out[-1][1],e)
        else:out.append([s,e])
    return arr(out)

def integral(x,iv):
    if not len(iv):return np.zeros(np.shape(x),dtype=np.int64)
    cum=np.r_[0,np.cumsum(iv[:,1]-iv[:,0])]
    j=np.searchsorted(iv[:,0],x,side='right')-1
    k=np.maximum(j,0)
    return np.where(j<0,0,cum[k]+np.minimum(x-iv[k,0],iv[k,1]-iv[k,0]))

def cover(a,iv):return integral(a[:,1],iv)-integral(a[:,0],iv)

def intersection(a,b):
    out=[];i=j=0
    while i<len(a) and j<len(b):
        lo=max(a[i,0],b[j,0]);hi=min(a[i,1],b[j,1])
        if hi>lo:out.append([lo,hi])
        if a[i,1]<b[j,1]:i+=1
        else:j+=1
    return merge(out)

def make_calls(coords,select):
    v=coords[select]; br=np.r_[0,np.where(np.diff(v)>128)[0]+1,len(v)]
    return np.c_[v[br[:-1]],v[br[1:]-1]+128] if len(v) else arr([])

def ap(y,s):
    # Group every equal score before adding recall mass; never break ties by gene order.
    order=np.argsort(-s,kind='stable');sy=np.asarray(y,dtype=np.int64)[order];ss=s[order]
    end=np.r_[np.flatnonzero(ss[1:]!=ss[:-1])+1,len(ss)]
    tp=np.cumsum(sy)[end-1];new=np.diff(np.r_[0,tp])
    return float(np.sum(new*(tp/end))/sy.sum())

def read_bw(p,lengths):
    record(p,'primary BigWig');out=[];bw=pyBigWig.open(str(p));assert bw.chroms()==lengths
    for c,L in lengths.items():
        v=np.full(L//128,np.nan,np.float32);seen=np.zeros(len(v),bool)
        for s,e,x in bw.intervals(c) or []:
            assert s>=0 and e<=L and s%128==0 and 0<e-s<=128
            if e-s<128:assert e==L;continue
            i=s//128;assert not seen[i];seen[i]=True;v[i]=x
        out.append(v)
    bw.close();return np.concatenate(out)

def peaks(p):
    record(p,'replicate MACS peaks');record(p.with_suffix('.xls'),'executed MACS header')
    out=[]
    for l in p.read_text().splitlines():
        if not l or l.startswith('#'):continue
        f=l.split();s,e=int(f[1]),int(f[2]);assert 0<=s<e;out.append([enc(f[0])+s,enc(f[0])+e])
    a=arr(sorted(out));assert np.all(a[1:,0]>=a[:-1,1]);return a

def consensus(a,b):
    ri=[];ci=[];j=0
    for i,(s,e) in enumerate(a):
        while j<len(b) and b[j,1]<=s:j+=1
        k=j
        while k<len(b) and b[k,0]<e:
            ov=min(e,b[k,1])-max(s,b[k,0])
            if 2*ov>=e-s and 2*ov>=b[k,1]-b[k,0]:ri.append(i);ci.append(k)
            k+=1
    graph=csr_matrix((np.ones(len(ri)),(ri,ci)),shape=(len(a),len(b)))
    partner=maximum_bipartite_matching(graph,perm_type='column')
    cores=arr(sorted([max(a[i,0],b[j,0]),min(a[i,1],b[j,1])] for i,j in enumerate(partner) if j>=0))
    return cores,dict(edges=len(ri),ambiguous_left=int((np.diff(graph.indptr)>1).sum()),
        ambiguous_right=int((np.bincount(ci,minlength=len(b))>1).sum()),rep1=len(a),rep2=len(b),pairs=len(cores))

def weights(reg,coords):
    ii=[];jj=[];ww=[]
    for i,(s,e) in enumerate(reg):
        lo=np.searchsorted(coords,s-127);hi=np.searchsorted(coords,e)
        ix=np.arange(lo,hi);w=np.minimum(e,coords[ix]+128)-np.maximum(s,coords[ix])
        assert (w>0).all();ii.extend([i]*len(ix));jj.extend(ix);ww.extend(w)
    return csr_matrix((np.array(ww,dtype=np.float64),(ii,jj)),shape=(len(reg),len(coords)))

def summaries(w,v):
    den=np.asarray(w.sum(1)).ravel();mean=np.divide(w@v,den,out=np.full(len(den),np.nan),where=den>0)
    mx=np.full(len(den),np.nan)
    for i in np.flatnonzero(den):mx[i]=np.max(v[w.indices[w.indptr[i]:w.indptr[i+1]]])
    return mean,mx
