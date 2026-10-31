#!/usr/bin/env python3
"""Independent interval/control audit. No imports from existing caller/calibration code."""
import csv,json,hashlib,bisect,heapq,sys
from pathlib import Path
from dataclasses import dataclass
from collections import defaultdict,deque,Counter
import numpy as np
P=Path(__file__).resolve().parents[1];R=P.parents[1];A=R/'revalidation/fig3c_readiness_20261028';OLD=R/'revalidation/matched_assay_20261028';CRE=R/'revalidation/phytoformer_cre_model_20261027'
SOURCE=Path('/mnt/gs21/scratch/john7932/enformer/alyrata/preprocess')
@dataclass(frozen=True)
class I:
 ch:str;s:int;e:int;name:str='';summit:int=-1
 @property
 def width(self):return self.e-self.s

def read(p):return list(csv.DictReader(p.open(),delimiter='\t'))
def save(name,rows):
 if not rows:return
 keys=list(dict.fromkeys(k for r in rows for k in r))
 with (P/'results'/name).open('w') as f:w=csv.DictWriter(f,keys,delimiter='\t');w.writeheader();w.writerows(rows)
def bed(p):
 out=[]
 for line in p.open():
  if line.startswith('#'):continue
  f=line.split();out.append(I(f[0],int(f[1]),int(f[2]),f[3] if len(f)>3 else ''))
 return out
def asiv(r):return I(r['chrom'],int(r['start']),int(r['end']),summit=int(r.get('summit',-1)))
def ov(a,b):return max(0,min(a.e,b.e)-max(a.s,b.s)) if a.ch==b.ch else 0

def graph(pred,ref,q=0):
 """Sweep-line intersection graph; positive half-open overlap, exact reciprocal fraction."""
 events=defaultdict(list)
 for side,rr in enumerate([pred,ref]):
  for i,v in enumerate(rr):events[v.ch].append((v.s,side,i))
 adj=[[] for _ in pred]
 for ch,ev in events.items():
  active=[{},{}];ends=[[],[]]
  for start,side,idx in sorted(ev):
   for t in [0,1]:
    while ends[t] and ends[t][0][0]<=start:
     _,k=heapq.heappop(ends[t]);active[t].pop(k,None)
   v=[pred,ref][side][idx]
   for j,u in active[1-side].items():
    a,b=(v,u) if side==0 else (u,v);o=ov(a,b)
    if o>0 and o>=q*a.width and o>=q*b.width:adj[idx if side==0 else j].append(j if side==0 else idx)
   active[side][idx]=v;heapq.heappush(ends[side],(v.e,idx))
 for i,jj in enumerate(adj):jj.sort(key=lambda j:(-ov(pred[i],ref[j])/(pred[i].width+ref[j].width-ov(pred[i],ref[j])),j))
 return adj

def matching(adj,nref):
 """Hopcroft–Karp; cardinality independent of edge ordering. IoU only orders ties."""
 left=[-1]*len(adj);right=[-1]*nref;INF=len(adj)+1
 sys.setrecursionlimit(max(2000,len(adj)+10))
 while True:
  d=[0 if x<0 else INF for x in left];todo=deque(i for i,x in enumerate(left) if x<0);reachable=False
  while todo:
   u=todo.popleft()
   for v in adj[u]:
    z=right[v]
    if z<0:reachable=True
    elif d[z]==INF:d[z]=d[u]+1;todo.append(z)
  if not reachable:break
  def dfs(u):
   for v in adj[u]:
    z=right[v]
    if z<0 or (d[z]==d[u]+1 and dfs(z)):
     left[u]=v;right[v]=u;return True
   d[u]=INF;return False
  for u,x in enumerate(left):
   if x<0:dfs(u)
 return {i:j for i,j in enumerate(left) if j>=0}

def union(rr):
 out=[]
 for v in sorted(rr,key=lambda x:(x.ch,x.s,x.e)):
  if out and v.ch==out[-1].ch and v.s<=out[-1].e:out[-1]=I(v.ch,out[-1].s,max(v.e,out[-1].e))
  else:out.append(I(v.ch,v.s,v.e))
 return out

def bp(pred,ref):
 pp=union(pred);tt=union(ref);adj=graph(pp,tt);inter=sum(ov(pp[i],tt[j]) for i,jj in enumerate(adj) for j in jj);pa=sum(x.width for x in pp);ta=sum(x.width for x in tt)
 return dict(pred_bp=pa,ref_bp=ta,intersection_bp=inter,bp_precision=inter/pa if pa else None,bp_recall=inter/ta if ta else None,jaccard=inter/(pa+ta-inter) if pa+ta-inter else None)
def metrics(pred,ref,q=0):
 m=matching(graph(pred,ref,q),len(ref));n=len(pred);nr=len(ref);tp=len(m)
 return dict(n_pred=n,n_ref=nr,TP=tp,FP=n-tp,FN=nr-tp,precision=tp/n if n else None,recall=tp/nr if nr else None,F1=2*tp/(n+nr) if n+nr else None,**bp(pred,ref)),m
