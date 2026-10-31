#!/usr/bin/env python3
"""Frozen-signal diagnostic audit; no inference, fitting, new calling or tuning."""
import argparse,bisect,csv,gzip,hashlib,json,struct,sys
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
import pyBigWig
from scipy.stats import pearsonr,spearmanr
import metrics

P=Path(__file__).resolve().parent;ROOT=P.parents[1]
OLD=ROOT/'revalidation/fig3c_final_source_only_assessment_20261031'
sys.path.insert(0,str(OLD))
import assess as e
a=e.a
OBS=Path('/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_target_preprocessing_20260831/canonical_observed_bigwigs_exact_extremeclip/SRR1162929_avg2.sum1.softclip192.bin128.bw')
FASTA=e.PRE/'Alyrata_384_v1_scaffolds1_15.fa'

def read(path):
    with path.open() as f:return list(csv.DictReader(f,delimiter='\t'))

def label_bp(bins,intervals):
    graph=a.graph(bins,intervals)
    return np.array([sum(a.ov(bins[i],intervals[j]) for j in js) for i,js in enumerate(graph)],int)

def fasta_sequence(path,index,chrom,start,end):
    length,offset,linebases,linebytes=index[chrom]
    assert 0<=start<end<=length
    first=offset+(start//linebases)*linebytes+start%linebases
    last=offset+((end-1)//linebases)*linebytes+(end-1)%linebases+1
    with path.open('rb') as f:f.seek(first);seq=f.read(last-first).replace(b'\n',b'').replace(b'\r',b'').upper()
    assert len(seq)==end-start
    return seq

def bam_index_counts(bam):
    """Read only BAM header and BAI pseudo-bin counts; never traverse alignments."""
    with gzip.open(bam,'rb') as f:
        assert f.read(4)==b'BAM\x01'
        ntext=struct.unpack('<i',f.read(4))[0];text=f.read(ntext).decode()
        nref=struct.unpack('<i',f.read(4))[0];names=[]
        for _ in range(nref):
            n=struct.unpack('<i',f.read(4))[0];name=f.read(n)[:-1].decode();length=struct.unpack('<i',f.read(4))[0]
            names.append((name,length))
    counts={}
    with Path(str(bam)+'.bai').open('rb') as f:
        assert f.read(4)==b'BAI\x01';assert struct.unpack('<i',f.read(4))[0]==nref
        for name,length in names:
            mapped=unmapped=None
            for _ in range(struct.unpack('<i',f.read(4))[0]):
                b,n=struct.unpack('<Ii',f.read(8));chunks=[struct.unpack('<QQ',f.read(16)) for j in range(n)]
                if b==37450:
                    assert n==2;mapped,unmapped=chunks[1]
            n=struct.unpack('<i',f.read(4))[0];f.seek(8*n,1)
            counts[name]=dict(length=length,mapped=mapped,unmapped=unmapped)
    return counts,text

def signal_stats(score,weights):
    weights=np.asarray(weights);s=float(weights.sum())
    return dict(bp=s,mean=float(np.dot(score,weights)/s) if s else None,
                **dict(zip(['min','q25','median','q75','max'],metrics.weighted_quantiles(score,weights))))

def choose_median(values,key):
    values=sorted(values,key=key)
    return values[(len(values)-1)//2] if values else None

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--out',type=Path,default=P/'run');args=parser.parse_args()
    out=args.out.resolve();out.mkdir(parents=True,exist_ok=False)
    sources=[]
    def record(path,role,expected=None):
        digest=e.sha(path)
        if expected:assert digest==expected,(str(path),digest)
        sources.append(dict(path=str(path),role=role,sha256=digest,bytes=path.stat().st_size))
    record(P/'POLICY.json','diagnostic specification before outcomes')
    for path in [P/'audit.py',P/'metrics.py']:record(path,'executed code')
    # Verify entire previous package seal; read all old outputs without altering them.
    oldseal=OLD/'SHA256SUMS'
    for line in oldseal.read_text().splitlines():
        digest,name=line.split('  ',1);assert e.sha(ROOT/name)==digest,name
    for row in json.loads((OLD/'run/inputs.json').read_text()):
        if row['role'] in ['frozen channel11 corrected predictions','assembly dictionary','95 held-out target windows']:
            record(Path(row['path']),row['role'],row['sha256'])
    record(OBS,'experimental normalized signal','d274648c339e8d7a80582e4571f98eef2652994fd809a6a2ab1a255c6c4f4bce')
    record(FASTA,'local assembly sequence','b5875028bc45727df0fd9755c1d9c8228a30b5caf10d5515eed563f39ee551a5')
    windows=a.bed(OLD/'run/beds/test_windows.bed');mask=a.bed(OLD/'run/beds/evaluation_mask.bed');refs=a.bed(OLD/'run/beds/reference_cores.bed')
    with gzip.open(OLD/'run/prediction_bins.tsv.gz','rt') as f:cache=list(csv.DictReader(f,delimiter='\t'))
    bins=[a.I(r['chrom'],int(r['start']),int(r['end'])) for r in cache];score=np.array([float(r['score']) for r in cache])
    clusters=np.array([v.ch for v in bins]);windowid=np.array([r['window'] for r in cache])
    total=np.array([v.width for v in bins]);positive=label_bp(bins,refs)
    assert len(bins)==84160 and sum(total)==10772480 and sum(positive)==532061
    assert all(v.width==128 and v.s%128==0 for v in bins)
    bywindow=defaultdict(list)
    for i,w in enumerate(windowid):bywindow[w].append(i)
    observed=np.full(len(bins),np.nan);raw={};trackdict={}
    with pyBigWig.open(str(e.PRED)) as bw,pyBigWig.open(str(OBS)) as obw:
        assert bw.chroms()==obw.chroms()
        for w in windows:
            ids=bywindow[f'{w.ch}:{w.s}-{w.e}'];values=obw.values(w.ch,w.s,w.e,numpy=True)
            for i in ids:
                v=bins[i];r=bw.intervals(v.ch,v.s,v.e)
                assert r and len(r)==1 and r[0][0]<=v.s and r[0][1]>=v.e and r[0][2]==score[i]
                observed[i]=np.mean(values[v.s-w.s:v.e-w.s]);assert np.isfinite(observed[i])
    print('Exact cached-score coordinates and experimental coverage verified',flush=True)
    for runid in ['SRR1162929','SRR1162930']:
        path=e.PRE/runid/f'{runid}.dedup.bw';record(path,'original replicate coverage diagnostic')
        x=np.full(len(bins),np.nan)
        with pyBigWig.open(str(path)) as bw:
            trackdict[runid]=bw.chroms()
            for w in windows:
                if w.ch not in bw.chroms():continue
                vals=bw.values(w.ch,w.s,w.e,numpy=True)
                for i in bywindow[f'{w.ch}:{w.s}-{w.e}']:
                    v=bins[i];z=vals[v.s-w.s:v.e-w.s]
                    # Sparse raw coverage gaps treated as zero ONLY for this raw-coverage diagnostic.
                    x[i]=np.nan_to_num(z,nan=0).mean()
        raw[runid]=x
    bamcounts={};bamrows=[]
    for runid in ['SRR1162929','SRR1162930']:
        path=ROOT/f'revalidation/matched_assay_20261028/symmetric_mapq30/alignments/{runid}.q30.primary.bam'
        record(Path(str(path)+'.bai'),'existing MAPQ30 alignment index')
        counts,header=bam_index_counts(path);bamcounts[runid]=counts
        (out/f'{runid}.header.sam').write_text(header)
    fastaindex={f[0]:tuple(map(int,f[1:5])) for f in (l.split() for l in Path(str(FASTA)+'.fai').read_text().splitlines())}
    seqGC=np.zeros(len(bins));seqN=np.zeros(len(bins))
    for w in windows:
        seq=fasta_sequence(FASTA,fastaindex,w.ch,w.s,w.e)
        for i in bywindow[f'{w.ch}:{w.s}-{w.e}']:
            v=bins[i];z=seq[v.s-w.s:v.e-w.s];seqGC[i]=(z.count(b'G')+z.count(b'C'))/128;seqN[i]=1-sum(z.count(t) for t in [b'A',b'C',b'G',b'T'])/128
    tss=defaultdict(list)
    for v in a.bed(OLD/'run/beds/complete_gene_TSS.bed'):tss[v.ch].append(v.s)
    tss={ch:sorted(set(v)) for ch,v in tss.items()}
    distance=np.array([min((abs((v.s+v.e)//2-p) for p in tss.get(v.ch,[])),default=10**9) for v in bins],float)
    fixed=a.bed(OLD/'run/beds/promoter_fixed500.bed');p349=a.bed(OLD/'run/beds/promoter_coverage_matched_q10.bed')
    scopes={'all':(total,positive),'fixed500_promoters':(label_bp(bins,fixed),label_bp(bins,e.intersect(refs,fixed))),
            'fixed349_promoters':(label_bp(bins,p349),label_bp(bins,e.intersect(refs,p349)))}
    nclusters=len(set(clusters));rng=np.random.default_rng(20261031)
    boot=rng.multinomial(nclusters,[1/nclusters]*nclusters,size=1000)
    rankrows=[];deltas=[];curves=[];distrows=[];corr=[]
    for scope,(wt,pos) in scopes.items():
        estimates={};samples={}
        for name,s in [('phytoformer_ch11',score),('annotation_negative_midpoint_TSS_distance',-distance)]:
            z,sample,curve=metrics.summarize(s,pos,wt,clusters,boot);estimates[name]=z;samples[name]=sample
            rankrows.append(dict(scope=scope,predictor=name,**z))
            lv,pp,nn=curve;tp=np.cumsum(pp);fp=np.cumsum(nn)
            for threshold,p,n,t,f in zip(lv,pp,nn,tp,fp):
                if t+f:curves.append(dict(scope=scope,predictor=name,score=threshold,positive_bp=p,negative_bp=n,recall=t/pos.sum(),precision=t/(t+f),fpr=f/(wt.sum()-pos.sum())))
        md=samples['phytoformer_ch11']-samples['annotation_negative_midpoint_TSS_distance']
        for k,metric in enumerate(['auroc','ap']):
            lo,hi=np.nanquantile(md[:,k],[.025,.975]);deltas.append(dict(scope=scope,metric=metric,difference=estimates['phytoformer_ch11'][metric]-estimates['annotation_negative_midpoint_TSS_distance'][metric],lo=lo,hi=hi))
        for label,weight in [('inside_reference',pos),('outside_reference',wt-pos)]:
            distrows.append(dict(scope=scope,signal='prediction',label=label,**signal_stats(score,weight)))
            distrows.append(dict(scope=scope,signal='experimental_normalized_bin_mean',label=label,**signal_stats(observed,weight)))
        use=wt>0
        corr.append(dict(scope=scope,bins=int(use.sum()),pearson=float(pearsonr(score[use],observed[use]).statistic),
                         spearman=float(spearmanr(score[use],observed[use]).statistic),note='bin-mean descriptive correlation; no iid-bin inference'))
    # Exact binary promoter membership comparator uses two groups, including partial-bin boundaries.
    wp,pp=scopes['fixed500_promoters'];z=metrics.from_counts([pp.sum(),positive.sum()-pp.sum()],[(wp-pp).sum(),((total-positive)-(wp-pp)).sum()])
    rankrows.append(dict(scope='all',predictor='existing_fixed500_promoter_binary',**z,positive_bp=int(positive.sum()),eligible_bp=int(total.sum())))
    for name,(wt,pos) in list(scopes.items())[1:]:rankrows.append(dict(scope=name,predictor='constant_membership_within_promoter',**metrics.from_counts([pos.sum()],[wt.sum()-pos.sum()])))
    e.table(out/'RANKING.tsv',rankrows);e.table(out/'paired_ranking_differences.tsv',deltas)
    e.table(out/'score_distributions.tsv',distrows);e.table(out/'continuous_correlations.tsv',corr);e.table(out/'ranking_curves.tsv',curves)
    print('Continuous ranking and scaffold-cluster bootstrap complete',flush=True)

    reppeaks=[]
    for runid in ['SRR1162929','SRR1162930']:
        path=ROOT/f'revalidation/matched_assay_20261028/symmetric_mapq30/controlled/H3K4me3.{runid}_peaks.narrowPeak'
        expected=next(r['sha256'] for r in json.loads((OLD/'run/additional_input_checks.json').read_text()) if r['path']==str(path))
        record(path,'original controlled replicate peaks',expected);reppeaks.append(a.bed(path))
    top=a.bed(OLD/'run/beds/phytoformer_ch11_q01.bed');toprows=[]
    for i,v in enumerate(top):
        ids=[j for j,b in enumerate(bins) if b.ch==v.ch and v.s<=b.s and b.e<=v.e]
        z=score[ids];summit=min(j for j in ids if score[j]==max(z));seq=fasta_sequence(FASTA,fastaindex,v.ch,v.s,v.e)
        row=dict(chrom=v.ch,start=v.s,end=v.e,width=v.width,window=windowid[ids[0]],summit=bins[summit].s+64,
                 pred_min=float(z.min()),pred_median=float(np.median(z)),pred_mean=float(z.mean()),pred_max=float(z.max()),
                 observed_mean=float(observed[ids].mean()),observed_max=float(observed[ids].max()),reference_bp=int(positive[ids].sum()),
                 gc_fraction=(seq.count(b'G')+seq.count(b'C'))/len(seq),nonACGT_fraction=1-sum(seq.count(t) for t in [b'A',b'C',b'G',b'T'])/len(seq),
                 TSS_distance=e.distance(v,tss),inside_mask=any(v.ch==m.ch and m.s<=v.s<v.e<=m.e for m in mask))
        if not np.isfinite(row['TSS_distance']):row['TSS_distance']='unannotated_scaffold'
        for k,runid in enumerate(raw):
            row[runid+'_raw_coverage_mean']=float(raw[runid][ids].mean())
            row[runid+'_peak_overlaps']=len(a.graph([v],reppeaks[k])[0])
        toprows.append(row)
    e.table(out/'TOP1_INTERVALS.tsv',toprows)
    scaffoldrows=[];windowrows=[]
    for ch in sorted(set(clusters)):
        ids=clusters==ch;select=ids&(score>=404)
        row=dict(chrom=ch,bins=int(ids.sum()),positive_bp=int(positive[ids].sum()),top1_bins=int(select.sum()),top1_intervals=sum(v.ch==ch for v in top),
                 pred_mean=float(score[ids].mean()),pred_median=float(np.median(score[ids])),pred_q99=float(np.quantile(score[ids],.99)),pred_max=float(score[ids].max()),
                 observed_mean=float(observed[ids].mean()),observed_nonzero_bins=int(sum(observed[ids]>0)),mean_GC=float(seqGC[ids].mean()),mean_nonACGT=float(seqN[ids].mean()))
        for runid in raw:
            row[runid+'_raw_mean']=float(np.nanmean(raw[runid][ids]));row[runid+'_q30_mapped_records']=bamcounts[runid].get(ch,{}).get('mapped')
        scaffoldrows.append(row)
    e.table(out/'scaffold_diagnostics.tsv',scaffoldrows)
    for w in windows:
        ids=np.array(bywindow[f'{w.ch}:{w.s}-{w.e}'],int)
        windowrows.append(dict(chrom=w.ch,start=w.s,end=w.e,bins=len(ids),top1_bins=int(sum(score[ids]>=404)),positive_bp=int(positive[ids].sum()),pred_mean=float(np.mean(score[ids])) if len(ids) else None,observed_mean=float(np.mean(observed[ids])) if len(ids) else None))
    e.table(out/'window_diagnostics.tsv',windowrows)
    e.table(out/'sequence_context.tsv',[dict(group=label,bins=int(keep.sum()),mean_GC=float(np.mean(seqGC[keep])),mean_nonACGT=float(np.mean(seqN[keep])),**signal_stats(score[keep],total[keep])) for label,keep in [('top1',score>=404),('rest',score<404)]])

    geometry=[];degrees=[];pairs_by_tag={};pred_by_tag={}
    previous=read(OLD/'run/RESULTS.tsv')
    for tag in ['q01','q05','q10']:
        pred=a.bed(OLD/f'run/beds/phytoformer_ch11_{tag}.bed');pred_by_tag[tag]=pred
        adj=a.graph(pred,refs);rev=a.graph(refs,pred);recip=a.graph(pred,refs,.5)
        m=a.matching(adj,len(refs));mr=a.matching(recip,len(refs));pairs_by_tag[tag]=m
        r=next(z for z in previous if z['method']=='phytoformer_ch11' and z['budget']==tag and z['criterion']=='any_positive_overlap')
        assert len(m)==int(r['TP']) and a.bp(pred,refs)['intersection_bp']==int(r['intersection_bp'])
        row=dict(budget=tag,n_pred=len(pred),n_ref=len(refs),one_to_one_TP=len(m),reciprocal_TP=len(mr),
                 predictions_hit_any=sum(bool(js) for js in adj),references_recovered_any=sum(bool(js) for js in rev),
                 predictions_overlap_multiple_refs=sum(len(js)>1 for js in adj),references_overlap_multiple_preds=sum(len(js)>1 for js in rev),
                 max_refs_per_prediction=max(map(len,adj)),max_predictions_per_ref=max(map(len,rev)),
                 **a.bp(pred,refs),**e.width_stats(pred))
        geometry.append(row)
        for role,ivs,gg in [('prediction',pred,adj),('reference',refs,rev)]:
            for i,(v,js) in enumerate(zip(ivs,gg)):
                degrees.append(dict(budget=tag,role=role,index=i,chrom=v.ch,start=v.s,end=v.e,width=v.width,overlap_degree=len(js)))
    e.table(out/'GEOMETRY.tsv',geometry);e.table(out/'overlap_degrees.tsv',degrees)
    # Deterministic category representatives, fixed 8kb views; no evaluation modification.
    selected=[]
    first=choose_median(toprows,lambda r:(r['pred_max'],r['chrom'],r['start'],r['end']))
    selected.append(('median_top1_failure',a.I(first['chrom'],first['start'],first['end'])))
    other=sorted([r for r in toprows if r['chrom']!=first['chrom']],key=lambda r:(r['chrom'],r['start'],r['end']))
    if other:selected.append(('different_scaffold_top1_failure',a.I(other[0]['chrom'],other[0]['start'],other[0]['end'])))
    pred=pred_by_tag['q10'];adj=a.graph(pred,refs);rev=a.graph(refs,pred)
    saved=read(OLD/'run/matched_pairs.tsv');saved=[r for r in saved if r['method']=='phytoformer_ch11' and r['budget']=='q10' and float(r['criterion'])==.5]
    r=choose_median(saved,lambda r:(int(r['overlap_bp'])/(int(r['pred_end'])-int(r['pred_start'])+int(r['ref_end'])-int(r['ref_start'])-int(r['overlap_bp'])),r['chrom'],int(r['pred_start'])))
    if r:selected.append(('median_reciprocal_success',a.I(r['chrom'],int(r['ref_start']),int(r['ref_end']))))
    split=choose_median([i for i,js in enumerate(rev) if len(js)>=2],lambda i:(len(rev[i]),refs[i].ch,refs[i].s,refs[i].e))
    if split is not None:selected.append(('reference_fragmented_by_calls',refs[split]))
    merge=choose_median([i for i,js in enumerate(adj) if len(js)>=2],lambda i:(pred[i].width,pred[i].ch,pred[i].s,pred[i].e))
    if merge is not None:selected.append(('prediction_spanning_multiple_cores',pred[merge]))
    missed=choose_median([i for i,js in enumerate(rev) if not js],lambda i:(refs[i].width,refs[i].ch,refs[i].s,refs[i].e))
    if missed is not None:selected.append(('median_width_missed_core',refs[missed]))
    locusrows=[]
    for category,v in selected:
        m=next(m for m in mask if m.ch==v.ch and m.s<=v.s<v.e<=m.e)
        center=(v.s+v.e)//2;s=max(m.s,center-4000);t=min(m.e,center+4000)
        locusrows.append(dict(category=category,chrom=v.ch,start=s,end=t,feature_start=v.s,feature_end=v.e,feature_width=v.width))
    e.table(out/'selected_loci.tsv',locusrows)
    # Save audit arrays for independent verification and vector plotting.
    np.savez_compressed(out/'bins.npz',chrom=clusters,start=np.array([v.s for v in bins]),end=np.array([v.e for v in bins]),window=windowid,
                        prediction=score,experimental=observed,positive_bp=positive,total_bp=total,promoter500_bp=wp,
                        promoter500_positive_bp=pp,promoter349_bp=scopes['fixed349_promoters'][0],promoter349_positive_bp=scopes['fixed349_promoters'][1],tss_distance=distance,
                        gc=seqGC,nonACGT=seqN,**raw)
    e.dump(out/'input_provenance.json',sources)
    e.dump(out/'verification.json',dict(status='PASS',old_package_seal_files=len(oldseal.read_text().splitlines()),
           all_cached_scores_equal_actual_BigWig=True,all_bins_width128_and_origin_aligned=True,experimental_missing_bins=0,
           no_coordinate_or_mask_changes=True,unchanged_thresholds=[404,104.5,78.5],n_bins=len(bins),positive_bp=int(positive.sum()),
           scaffold_clusters=nclusters,bootstrap_replicates=1000,seed=20261031,top1_intervals=len(top),top1_reference_bp=int(sum(r['reference_bp'] for r in toprows)),
           raw_coverage_dictionaries=trackdict))
    print('PASS: continuous, top1, geometry, reference and coordinate diagnostics complete',flush=True)

if __name__=='__main__':main()
