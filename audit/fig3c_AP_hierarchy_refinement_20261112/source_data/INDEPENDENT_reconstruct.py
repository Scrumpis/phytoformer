"""Independent CPU verification from FASTA, GFF3, BigWigs and replicate MACS calls.

Imports no previous audit code and never reads a cached gene score or prediction array.
The old track inventory defines the frozen inclusion policy, checked against targets.txt.
"""
from pathlib import Path
import csv, json, hashlib, sys, platform, collections
import numpy as np
import scipy
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
from scipy.stats import spearmanr
import pyBigWig
from sklearn.metrics import average_precision_score

H=Path(__file__).resolve().parents[1]; R=H.parents[1]
A=Path('/mnt/gs21/scratch/john7932/enformer/alyrata')
AT=Path('/mnt/gs21/scratch/john7932/enformer/athaliana')
FA=A/'preprocess/Alyrata_384_v1_scaffolds1_15.fa'
GFF=A/'preprocess/Alyrata_384_v2.1.gene.gff3'
TARGET=AT/'preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap/targets.txt'
BW=Path('/mnt/gs21/scratch/john7932/phytoformer_fig3_boundary_corrected_20261025/corrected_full/predictions')
OBS=A/'revalidation/figure3_target_preprocessing_20260831/canonical_observed_bigwigs_exact_extremeclip'
PEAK=R/'revalidation/matched_assay_20261028/symmetric_mapq30/controlled'
INVENTORY=R/'audit/fig3c_genomewide_metadata_matched_20261108/TRACK_INVENTORY.tsv'
S=10**9; inputs={}
def read(p):
    with Path(p).open() as f:return list(csv.DictReader(f,delimiter='\t'))
def record(p,role):
    p=Path(p);h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(4*1024**2),b''):h.update(b)
    inputs[str(p)]=dict(path=str(p),role=role,bytes=p.stat().st_size,sha256=h.hexdigest())
def table(name,rows):
    rows=list(rows)
    if not rows:return
    keys=list(dict.fromkeys(k for x in rows for k in x))
    with (H/name).open('w') as f:
        w=csv.DictWriter(f,keys,delimiter='\t');w.writeheader();w.writerows(rows)
def dump(name,x):(H/name).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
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
def match_metrics(pred,ref):
    # Independent two-pointer traversal, retaining original interval identities/widths.
    pa=np.zeros(len(pred),bool);ra=np.zeros(len(ref),bool)
    pr=pa.copy();rr=ra.copy();bp=0;edges=0;pj=np.zeros(len(pred),int);rj=np.zeros(len(ref),int)
    j=0
    for i,(s,e) in enumerate(pred):
        while j<len(ref) and ref[j,1]<=s:j+=1
        k=j
        while k<len(ref) and ref[k,0]<e:
            ov=min(e,ref[k,1])-max(s,ref[k,0])
            if ov>0:
                pa[i]=ra[k]=True;bp+=ov;edges+=1;pj[i]+=1;rj[k]+=1
                if 2*ov>=e-s and 2*ov>=ref[k,1]-ref[k,0]:pr[i]=rr[k]=True
            k+=1
    return dict(predicted_intervals=len(pred),experimental_intervals=len(ref),matched_predicted=int(pa.sum()),
        recovered_experimental=int(ra.sum()),precision=float(pa.mean()),recall=float(ra.mean()),
        reciprocal_matched_predicted=int(pr.sum()),reciprocal_recovered_experimental=int(rr.sum()),
        precision_reciprocal50=float(pr.mean()),recall_reciprocal50=float(rr.mean()),intersection_bp=int(bp),
        predicted_bp=int(np.diff(pred).sum()),predicted_median_width=float(np.median(np.diff(pred))),
        overlap_edges=edges,pred_multi_partner=int((pj>1).sum()),ref_multi_partner=int((rj>1).sum()))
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
def main():
    record(FA,'primary FASTA');record(GFF,'primary gene GFF3');record(TARGET,'source output-order manifest');record(INVENTORY,'frozen eligibility policy')
    seqs={};name=None
    for l in FA.open():
        if l.startswith('>'):name=l[1:].split()[0];seqs[name]=[]
        else:seqs[name].append(l.strip().upper())
    seqs={k:''.join(v) for k,v in seqs.items()};lengths={k:len(v) for k,v in seqs.items()}
    coords=np.concatenate([enc(c)+np.arange(L//128)*128 for c,L in lengths.items()])
    acgt=np.concatenate([np.isin(np.frombuffer(s[:len(s)//128*128].encode(),np.uint8).reshape(-1,128),[65,67,71,84]).all(1) for s in seqs.values()])
    major=(coords//S<=8);del seqs
    tracks=[t for t in read(INVENTORY) if t['eligible']=='true'];targets=read(TARGET)
    arrays=[];valid=np.ones(len(coords),bool)
    for t in tracks:
        target=targets[int(t['channel_index'])]
        assert t['identifier']==target['identifier'] and t['histone_mark'] in target['description']
        v=read_bw(BW/(t['identifier']+'.pred.bin128.bw'),lengths);arrays.append(v);valid &= np.isfinite(v)
        print('BW',t['channel_index'],flush=True)
    for run in ['SRR1162929_avg2','SRR1162931_avg2']:
        v=read_bw(OBS/(run+'.sum1.softclip192.bin128.bw'),lengths);valid &= np.isfinite(v)
    use=major & valid & acgt;wholecoords=coords;coords=coords[use];runs=make_calls(coords,np.ones(len(coords),bool));bins=np.c_[coords,coords+128]
    table('results/ELIGIBLE_RUNS.tsv',[dict(scaffold=f'scaffold_{s//S}',start=s%S,end=e%S) for s,e in runs])
    population=dict(reference_bp=sum(lengths.values()),major_bp=sum(L for c,L in lengths.items() if int(c.split('_')[1])<=8),
        major_full_bins=int(major.sum()),major_finite_bins=int((major&valid).sum()),major_ACGT_finite_bins=int(use.sum()),
        eligible_bp=int(use.sum()*128),runs=len(runs),lengths=lengths)
    genes={};outside=0;features=collections.Counter();tx_per=collections.Counter()
    for l in GFF.open():
        if l.startswith('#') or not l.strip():continue
        f=l.rstrip().split('\t');features[f[2]]+=1
        attrs=dict(x.split('=',1) for x in f[8].split(';') if '=' in x)
        if f[2] in ['mRNA','transcript']:tx_per[attrs.get('Parent','')]+=1
        if f[2]!='gene':continue
        if f[0] not in lengths:outside+=1;continue
        s,e=int(f[3])-1,int(f[4]);assert 0<=s<e<=lengths[f[0]] and f[6] in ['+','-']
        key=(enc(f[0])+s,enc(f[0])+e,f[6]);genes.setdefault(key,[]).append(attrs['ID'])
    gkeys=sorted(genes);ids=[';'.join(sorted(genes[k])) for k in gkeys]
    body=arr([k[:2] for k in gkeys]);tss=np.asarray([s if st=='+' else e-1 for s,e,st in gkeys]);tss_unique=np.unique(tss)
    promoter=arr([[max(s//S*S,t-2000),min(s//S*S+lengths[f'scaffold_{s//S}'],t+2000)] for (s,e,st),t in zip(gkeys,tss)])
    mid=coords+63.5;j=np.searchsorted(tss_unique,mid)
    proximity=-np.minimum(abs(mid-tss_unique[np.maximum(0,j-1)]),abs(mid-tss_unique[np.minimum(j,len(tss_unique)-1)]))
    membership=cover(bins,merge(body))/128
    geneinfo=[];metricrows=[];intervalrows=[];scaffoldrows=[];baselines={};saved={};refinfo={};stratarows=[];technical=[];covariate_info=[]
    # Existing technical proxy is explicitly secondary evidence; not a formal mappability map.
    proxy_path=R/'audit/fig3c_tss_window_repeat_assessment_20261108/covariates/multiplicity.npy'
    proxy_coords=R/'audit/fig3c_peak_precision_recall_20261108/inputs/coords.npy'
    record(proxy_path,'retained technical proxy');record(proxy_coords,'technical-proxy coordinate binding')
    np.testing.assert_array_equal(coords,np.load(proxy_coords));nonunique=np.load(proxy_path)>1
    proxy_intervals=make_calls(coords,nonunique)
    for mark,reg,pos,rr,ext in [('H3K4me3',promoter,proximity,['SRR1162929','SRR1162930'],'narrowPeak'),('H3K27me3',body,membership,['SRR1162931','SRR1162932'],'broadPeak')]:
        ref,refmeta=consensus(*[peaks(PEAK/f'{mark}.{run}_peaks.{ext}') for run in rr]);ref=ref[cover(ref,runs)>0]
        np.testing.assert_array_equal(ref,np.load(R/f'audit/fig3c_peak_precision_recall_20261108/inputs/references/{mark}.mapq30_controlled_cores.npy'))
        refvisible=intersection(ref,runs);refinfo[mark]=dict(refmeta,retained=len(ref),masked_bp=int(np.diff(refvisible).sum()),
            partial=int((cover(ref,runs)<np.diff(ref).ravel()).sum()),median_width=float(np.median(np.diff(ref))))
        w=weights(reg,coords);bp=np.asarray(w.sum(1)).ravel();keep=bp>=128;w=w[keep];regions=reg[keep];keptids=np.asarray(ids)[keep]
        pm,px=summaries(w,pos);y=cover(regions,refvisible)>=128;length=np.diff(regions).ravel();eligbp=bp[keep]
        # Actual union/overlap at evaluation units, without treating neighbors as independent replicates.
        overlap=np.zeros(len(regions),bool);order=np.argsort(regions[:,0],kind='stable');maxend=-1;maxidx=-1
        for ix in order:
            if regions[ix,0]<maxend:overlap[ix]=True;overlap[maxidx]=True
            if regions[ix,1]>maxend:maxend=regions[ix,1];maxidx=ix
        repeatbp=cover(regions,proxy_intervals);rpfrac=repeatbp/eligbp
        qpath=R/f'audit/fig3c_tss_window_repeat_assessment_20261108/covariates/{mark}.read_start_counts.npy';record(qpath,'retained read-start proxy')
        qc=np.load(qpath);assert qc.shape[1]==len(coords)
        known=qc[:3].sum(0);q0=qc[0]
        covariate_info.append(dict(mark=mark,all_nonunique_fraction=float(nonunique.mean()),region_nonunique_fraction=float(np.sum(cover(bins,merge(regions))*nonunique)/cover(bins,merge(regions)).sum()),
            all_MAPQ0_fraction=float(q0.sum()/known.sum()),region_MAPQ0_fraction=float(np.dot(cover(bins,merge(regions))/128,q0)/np.dot(cover(bins,merge(regions))/128,known))))
        controls={'position_mean':pm,'position_max':px,'prevalence':np.zeros(len(y)),'annotation_length':np.log1p(eligbp)}
        dist={}
        for scoring,score in controls.items():
            value=ap(y,score);assert abs(value-average_precision_score(y,score))<2e-12
            dist[scoring]=dict(AP=value,unique=int(len(np.unique(score))),min=float(score.min()),max=float(score.max()),
                median=float(np.median(score)),positive_median=float(np.median(score[y])),negative_median=float(np.median(score[~y])),
                spearman_eligible_bp=float(spearmanr(score,eligbp).statistic) if np.ptp(score)>0 else None)
        if mark=='H3K27me3':
            for score_name,score in [('mean',pm),('max',px)]:
                table(f'results/{mark}_POSITION_{score_name.upper()}_TIES.tsv',[dict(score=float(v),n=int((score==v).sum()),positive=int(y[score==v].sum())) for v in np.unique(score)])
        N=len(y);P=int(y.sum());harmonic=np.sum(1/np.arange(1,N+1))
        baselines[mark]=dict(n=N,positive=P,prevalence=P/N,finite_random_AP_expectation=P/N+(N-P)/(N*(N-1))*(harmonic-1),
            controls=dist,regions_overlapping_another=int(overlap.sum()),union_bp=int(np.diff(merge(regions)).sum()),
            partial_regions=int((eligbp<length).sum()),length_quantiles=np.quantile(length,[0,.25,.5,.75,1]).tolist(),
            positive_length_median=float(np.median(length[y])),negative_length_median=float(np.median(length[~y])),
            max_below_one=int((px<1).sum()),max_below_one_positive=int(y[px<1].sum()) if mark=='H3K27me3' else None)
        for i,gid in enumerate(keptids):geneinfo.append(dict(mark=mark,gene_ids=gid,chrom=f'scaffold_{regions[i,0]//S}',start=int(regions[i,0]%S),end=int(regions[i,1]%S),
            eligible_bp=int(eligbp[i]),length=int(length[i]),positive=bool(y[i]),positive_overlap_bp=int(cover(regions[i:i+1],refvisible)[0]),
            position_mean=pm[i],position_max=px[i],nonunique_fraction=rpfrac[i],overlaps_another=bool(overlap[i])))
        scorelist=[];chlist=[];groupids=[]
        stratvar=pm if mark=='H3K4me3' else eligbp
        cuts=np.quantile(stratvar,[.25,.5,.75]);quart=np.searchsorted(cuts,stratvar,side='right')
        for t,vfull in zip(tracks,arrays):
            if t['histone_mark']!=mark:continue
            ch=int(t['channel_index']);group=t['independent_group'];v=vfull[use].astype(np.float64)
            mm,mx=summaries(w,v);scorelist.append(mm);chlist.append(ch);groupids.append(group)
            scores=dict(controls,model_mean=mm,model_max=mx)
            for scoring,score in scores.items():
                value=ap(y,score);assert abs(value-average_precision_score(y,score))<2e-12
                metricrows.append(dict(mark=mark,channel=ch,group=group,scoring=scoring,n=N,positive=P,AP=value,prevalence=P/N))
            for q in range(4):
                for ambiguous in [False,True]:
                    ix=(quart==q)&((rpfrac>0)==ambiguous)
                    for sc,score in scores.items():
                        stratarows.append(dict(mark=mark,channel=ch,group=group,quartile=q+1,nonunique_touch=ambiguous,scoring=sc,n=int(ix.sum()),positive=int(y[ix].sum()),AP=ap(y[ix],score[ix]),prevalence=float(y[ix].mean())))
            for chrom in range(1,9):
                ix=regions[:,0]//S==chrom
                for sc,score in scores.items():
                    scaffoldrows.append(dict(mark=mark,channel=ch,group=group,scaffold=chrom,scoring=sc,n=int(ix.sum()),positive=int(y[ix].sum()),AP=ap(y[ix],score[ix]),prevalence=float(y[ix].mean())))
            # Native rank-distribution quantile independently via the tied empirical CDF.
            unique,counts=np.unique(v,return_counts=True);cumulative=np.cumsum(counts)
            average_rank=(cumulative-counts+(counts+1)/2)/len(v)
            for pct in [.1,.5,1,2,5,10]:
                h=(len(v)-1)*(1-pct/100);lo=int(np.floor(h));hi=int(np.ceil(h));frac=h-lo
                ilo=np.searchsorted(cumulative,lo,side='right');ihi=np.searchsorted(cumulative,hi,side='right')
                ra,rb=average_rank[ilo],average_rank[ihi]
                rankcut=ra+(rb-ra)*frac if frac<.5 else rb-(rb-ra)*(1-frac)
                # Inclusive quantile selection: the score at ceil((N-1)*(1-q)).
                # Avoid rounding a repeated rank upward by a convex-combination ulp.
                rawcut=unique[ihi]
                select=v>=rawcut;pred=make_calls(coords,select)
                metrics=match_metrics(pred,ref)
                intervalrows.append(dict(mark=mark,channel=ch,group=group,threshold_pct=pct,raw_cutoff=float(rawcut),rank_cutoff=float(rankcut),
                    selected_bins=int(select.sum()),actual_fraction=float(select.mean()),boundary_tied_bins=int((v==rawcut).sum()),**metrics))
                if pct==5:
                    for chrom in range(1,9):
                        cp=pred[pred[:,0]//S==chrom];cr=ref[ref[:,0]//S==chrom]
                        scaffoldrows.append(dict(mark=mark,channel=ch,group=group,scaffold=chrom,scoring='interval',n=len(cp),positive=len(cr),**match_metrics(cp,cr)))
                    # Unsupported interval enrichment from original interval identity.
                    isupported=np.zeros(len(pred),bool);j=0
                    for i,(s,e) in enumerate(pred):
                        while j<len(ref) and ref[j,1]<=s:j+=1
                        isupported[i]=j<len(ref) and ref[j,0]<e
                    rep=cover(pred,proxy_intervals)/(pred[:,1]-pred[:,0])
                    lo=np.searchsorted(coords,pred[:,0]);hi=np.searchsorted(coords,pred[:,1])
                    kprefix=np.r_[0,np.cumsum(known,dtype=np.uint64)];qprefix=np.r_[0,np.cumsum(q0,dtype=np.uint64)]
                    kk=kprefix[hi]-kprefix[lo];qq=qprefix[hi]-qprefix[lo];qratio=np.divide(qq,kk,out=np.full(len(kk),np.nan),where=kk>0)
                    for cls,ix in [('supported',isupported),('unsupported',~isupported)]:
                        technical.append(dict(mark=mark,channel=ch,group=group,peak_class=cls,n=int(ix.sum()),nonunique_touch_fraction=float((rep[ix]>0).mean()),
                            mean_nonunique_fraction=float(rep[ix].mean()),MAPQ0_mean=float(np.nanmean(qratio[ix])),known_MAPQ_fraction=float(np.isfinite(qratio[ix]).mean())))
            print('metrics',mark,ch,flush=True)
        saved[mark]=dict(y=y,model_mean=np.asarray(scorelist),channels=np.asarray(chlist),groups=np.asarray(groupids),
            position_mean=pm,position_max=px,eligible_bp=eligbp,annotation_length=length,regions=regions,nonunique_fraction=rpfrac)
        np.savez_compressed(H/f'results/{mark}_INDEPENDENT_SCORES.npz',**saved[mark])
    table('results/REGIONS.tsv',geneinfo);table('results/CHANNEL_AP.tsv',metricrows);table('results/CHANNEL_INTERVALS.tsv',intervalrows)
    table('results/SCAFFOLD_RESULTS.tsv',scaffoldrows);table('results/STRATA_RESULTS.tsv',stratarows);table('results/TECHNICAL_RESULTS.tsv',technical)
    table('results/TECHNICAL_COMPOSITION.tsv',covariate_info);table('INPUT_HASHES.tsv',inputs.values());table('TRACK_INVENTORY.tsv',tracks)
    dump('results/RECONSTRUCTION.json',dict(population=population,annotation=dict(gene_units=len(genes),gene_records=sum(map(len,genes.values())),
        outside_reference_gene_features=outside,feature_counts=dict(features),genes_with_multiple_transcripts=sum(n>1 for g,n in tx_per.items() if any(g in x for x in genes.values())),
        unique_TSS=len(tss_unique)),references=refinfo,baselines=baselines,
        software=dict(python=sys.version,numpy=np.__version__,scipy=scipy.__version__,pyBigWig=pyBigWig.__version__,platform=platform.platform())))
    print('Independent reconstruction complete',population,flush=True)

if __name__=='__main__':main()
