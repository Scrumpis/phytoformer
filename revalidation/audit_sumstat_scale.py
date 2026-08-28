#!/usr/bin/env python3
"""Read-only, training-only audit of Phytoformer target pooling and scale."""
from __future__ import annotations
import argparse, hashlib, json, subprocess, sys, time
from pathlib import Path
import numpy as np
import pandas as pd
import pyBigWig

BIN=128
CLIPS={"ATAC":256.0,"CHIP":32.0,"CAGE":64.0}

def sha(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  for b in iter(lambda:f.read(16<<20),b''): h.update(b)
 return h.hexdigest()

def statrow(x, **labels):
 x=np.asarray(x,dtype=np.float64).ravel(); q=np.quantile(x,[.5,.75,.9,.95,.99,.995,.999,.9999])
 return dict(**labels,n_bins=x.size,minimum=x.min(),maximum=x.max(),mean=x.mean(),median=np.median(x),sd=x.std(),
  nonzero_fraction=np.mean(x!=0),p50=q[0],p75=q[1],p90=q[2],p95=q[3],p99=q[4],p99_5=q[5],p99_9=q[6],p99_99=q[7],total_signal=x.sum())

def assay(desc): return desc.split(':',1)[0].upper()

def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('--training-tensor',required=True)
 ap.add_argument('--targets',required=True)
 ap.add_argument('--splits',required=True)
 ap.add_argument('--averaged-metadata',required=True)
 ap.add_argument('--human-targets',required=True)
 ap.add_argument('--output-dir',required=True)
 ap.add_argument('--direct-check-windows',type=int,default=4)
 a=ap.parse_args(); out=Path(a.output_dir); out.mkdir(parents=True,exist_ok=True)
 log=open(out/'audit.log','a'); stamp=lambda s: print(f"[{time.strftime('%Y-%m-%d %H:%M:%S %z')}] {s}",file=log,flush=True)
 stamp('COMMAND '+' '.join(sys.argv)); stamp('INDEPENDENCE: training tensor/regions and signal provenance only; no predictions, metrics, validation targets, or test targets')
 m=pd.read_csv(a.targets,sep='\t'); m['assay']=m.description.map(assay)
 s=pd.read_csv(a.splits,sep='\t',header=None,names=['chrom','start','end','split']); tr=s[s.split.eq('train')].reset_index(drop=True)
 assert (len(tr),(s.split=='valid').sum(),(s.split=='test').sum())==(473,46,46)
 assert np.all((tr.end-tr.start)==114688) and np.all((tr.end-tr.start)%BIN==0)
 x=np.load(a.training_tensor,mmap_mode='r'); assert x.shape==(473,896,176)
 # Recover unscaled raw mean/sum exactly from current linear representations.
 raw_stats=[]; ratios=[]; candidates=[]
 rng=np.random.default_rng(20260827); check_wi=np.sort(rng.choice(len(tr),size=a.direct_check_windows,replace=False))
 for li,r in m.iterrows():
  cur=np.asarray(x[:,:,li],dtype=np.float64); sc=float(r.scale)
  raw_sum=cur/sc if r.sum_stat=='sum' else cur/sc*BIN
  raw_mean=raw_sum/BIN
  for agg,v in [('sum',raw_sum),('mean',raw_mean)]: raw_stats.append(statrow(v,track_id=int(r['index']),identifier=r.identifier,assay=r.assay,aggregation=agg,scale=1.0,source='exact algebra from all training bins'))
  nz=raw_mean!=0; ratio=raw_sum[nz]/raw_mean[nz]
  # Independent direct BigWig checks on deterministic training windows.
  ds=[]; dm=[]; missing=0
  bw=pyBigWig.open(r.file)
  for wi in check_wi:
   w=tr.iloc[wi]
   sv=bw.stats(w.chrom,int(w.start),int(w.end),type='sum',nBins=896,exact=True)
   mv=bw.stats(w.chrom,int(w.start),int(w.end),type='mean',nBins=896,exact=True)
   missing += sum(v is None or not np.isfinite(v) for v in sv)+sum(v is None or not np.isfinite(v) for v in mv)
   ds.extend(0 if v is None or not np.isfinite(v) else v for v in sv); dm.extend(0 if v is None or not np.isfinite(v) else v for v in mv)
  bw.close(); ds=np.asarray(ds); dm=np.asarray(dm); dnz=dm!=0; dr=ds[dnz]/dm[dnz]
  ratios.append(dict(track_id=int(r['index']),identifier=r.identifier,assay=r.assay,n_training_bins=raw_sum.size,n_nonzero_bins=int(nz.sum()),
   algebra_ratio_mean=float(ratio.mean()) if len(ratio) else np.nan,algebra_ratio_sd=float(ratio.std()) if len(ratio) else np.nan,
   algebra_ratio_min=float(ratio.min()) if len(ratio) else np.nan,algebra_ratio_max=float(ratio.max()) if len(ratio) else np.nan,
   direct_check_windows=a.direct_check_windows,direct_check_bins=len(ds),direct_missing_values=missing,direct_nonzero_bins=int(dnz.sum()),
   direct_ratio_mean=float(dr.mean()) if len(dr) else np.nan,direct_ratio_sd=float(dr.std()) if len(dr) else np.nan,
   direct_ratio_min=float(dr.min()) if len(dr) else np.nan,direct_ratio_max=float(dr.max()) if len(dr) else np.nan,
   max_abs_direct_sum_minus_128mean=float(np.max(np.abs(ds-BIN*dm)))))
  for agg,v0 in [('mean',raw_mean),('sum',raw_sum)]:
   for scale_name,scale in [('scale_1',1.0),('current_scale',sc)]:
    v=v0*scale; row=statrow(v,track_id=int(r['index']),identifier=r.identifier,assay=r.assay,aggregation=agg,scale=scale,scale_choice=scale_name)
    row['diagnostic_clip_threshold_current_representation']=CLIPS[r.assay]; row['fraction_exceeding_diagnostic_clip']=float(np.mean(v>CLIPS[r.assay])); candidates.append(row)
 pd.DataFrame(raw_stats).to_csv(out/'raw_signal_statistics.tsv',sep='\t',index=False)
 pd.DataFrame(ratios).to_csv(out/'sum_vs_mean_statistics.tsv',sep='\t',index=False)
 pd.DataFrame(candidates).to_csv(out/'candidate_transform_statistics.tsv',sep='\t',index=False)

 # Provenance per track; canonical averaging metadata preserves avgN but not members.
 av=pd.read_csv(a.averaged_metadata,sep='\t'); avmap=av.set_index('Run')
 prov=[]; scale_rows=[]
 for _,r in m.iterrows():
  rep=int(r.identifier.rsplit('_avg',1)[1]) if '_avg' in r.identifier else 1
  ev='bam_cov production command: -m 10 -s 32 -g -f FASTA; avg_bw_groups.py basewise np.nanmean; identifier encodes replicate count'
  prov.append(dict(assay=r.assay,representative_track=r.identifier,generating_program='Basenji bam_cov.py -> avg_bw_groups.py',
   normalization='EM redistribution of multimappers; GC correction; no library-depth normalization; values <0.003 set zero',
   replicate_operation=f'basewise arithmetic mean of {rep} run-level BigWigs',
   inferred_units='mean GC-corrected fractional alignment-event weight per genomic base across replicate runs (float16-quantized)',evidence=ev,
   fragment_handling='no -c/shift_center and no -a/all_overlap: one alignment-end event per BAM alignment; paired mates contribute separately',
   provenance_confidence='HIGH for code/options and avgN; UNKNOWN exact group membership'))
  scale_rows.append(dict(track_id=int(r['index']),identifier=r.identifier,assay=r.assay,replicate_count=rep,current_scale=float(r.scale),null_scale=1.0,
   known_unit_conversion_requiring_current_scale='NO',replicate_average_requires_multiplication='NO',
   evidence='same scale within assay despite avg2-avg5; no library-depth, fragment-length, or replicate-count conversion in manifest generator',
   conclusion='scale=1 supported' if float(r.scale)==1 else 'scale=2 unsupported; copied assay-class constant'))
 pd.DataFrame(prov).to_csv(out/'bigwig_provenance.tsv',sep='\t',index=False)
 pd.DataFrame(scale_rows).to_csv(out/'scale_audit.tsv',sep='\t',index=False)

 # Local human convention, explicitly precedent rather than plant evidence.
 h=pd.read_csv(a.human_targets,sep='\t'); h['assay']=h.description.map(assay)
 h.groupby(['assay','sum_stat','scale','clip']).size().rename('n_tracks').reset_index().to_csv(out/'human_convention_summary.tsv',sep='\t',index=False)
 rec=pd.DataFrame([
  dict(assay='ATAC',current_sum_stat='sum',recommended_sum_stat='sum',current_scale=1,recommended_scale=1,confidence='MODERATE',rationale='BigWig stores alignment-event density; bin sum is integrated event weight in 128 bp. Mean is equivalent up to /128 but changes Poisson target units.',requires_clip_reaudit='no if unchanged; yes for any representation change'),
  dict(assay='CHIP',current_sum_stat='mean',recommended_sum_stat='sum',current_scale=2,recommended_scale=1,confidence='MODERATE',rationale='Same event-density BigWig generator as ATAC/CAGE; integrated event weight has a clearer count-like Poisson interpretation. No evidence supports x2. Mean remains mathematically defensible as average intensity but is arbitrary for these event tracks.',requires_clip_reaudit='YES'),
  dict(assay='CAGE',current_sum_stat='sum',recommended_sum_stat='sum',current_scale=1,recommended_scale=1,confidence='HIGH',rationale="Sum represents total 5-prime initiation-associated alignment-event weight per 128-bp bin; mean only divides by bin width.",requires_clip_reaudit='no if unchanged; yes for any representation change')])
 rec.to_csv(out/'recommendation.tsv',sep='\t',index=False)
 provenance={'command':sys.argv,'split':{'train':473,'valid_excluded':46,'test_excluded':46},'bin_width':128,'direct_check_window_indices':check_wi.tolist(),
  'inputs':{k:{'path':str(Path(v).resolve()),'sha256':sha(v)} for k,v in {'training_tensor':a.training_tensor,'targets':a.targets,'splits':a.splits,'averaged_metadata':a.averaged_metadata,'human_targets':a.human_targets}.items()},
  'independence':'No model prediction, metric, validation-target, or test-target file is accepted or read.'}
 (out/'provenance.json').write_text(json.dumps(provenance,indent=2)+'\n'); stamp('ANALYSIS COMPLETE'); log.close()
if __name__=='__main__': main()
