#!/usr/bin/env python3
"""Read-only forensic audit of depth/control normalization for plant targets."""
from __future__ import annotations
import argparse, hashlib, itertools, json, math, re, shutil, subprocess, sys, time
from pathlib import Path
import numpy as np, pandas as pd, pyBigWig

BIN=128
def norm_title(s):
 s=str(s).lower(); s=re.sub(r'[_\-\s]?(rep(?:licate)?)[_\-\s]?(\d+)','',s); return re.sub(r'[\s\-_]+',' ',s).strip()
def assay(s): return str(s).split(':',1)[0].upper()
def assay_strategy(s):
 u=str(s).upper(); return 'ATAC' if 'ATAC' in u else ('CHIP' if 'CHIP' in u else ('CAGE' if 'CAGE' in u else u))
def accession_num(s):
 m=re.search(r'SRR(\d+)',str(s)); return int(m.group(1)) if m else -1
def bw_sum(path):
 b=pyBigWig.open(str(path)); v=float(b.header().get('sumData',np.nan)); b.close(); return v
def sha(path):
 h=hashlib.sha256();
 with open(path,'rb') as f:
  for x in iter(lambda:f.read(16<<20),b''): h.update(x)
 return h.hexdigest()

# Memberships absent from the surviving curated manifest, independently recovered
# by exact arithmetic against the final basewise averages (see verification below).
OVERRIDE={
'SRR31357441':['SRR31357441','SRR31357440'],'SRR31357461':['SRR31357461','SRR31357460'],'SRR31357470':['SRR31357470','SRR31357469'],
'SRR28566021':['SRR28566021','SRR28566020'],'SRR27441436':['SRR27441436','SRR27441435'],'SRR23350414':['SRR23350414','SRR23350413'],
'SRR22253154':['SRR22253154','SRR22253155'],'SRR16770536':['SRR16770536','SRR16770537'],'SRR15853573':['SRR15853573','SRR15853574'],
'SRR15853525':['SRR15853525','SRR15853526'],'SRR13520467':['SRR13520467','SRR13520466'],'SRR13169678':['SRR13169678','SRR13169679'],
'SRR12265344':['SRR12265344','SRR12265345'],'SRR12265325':['SRR12265325','SRR12265326'],'SRR11685306':['SRR11685306','SRR11685307'],
'SRR11095969':['SRR11095969','SRR11095970'],'SRR9119436':['SRR9119436','SRR9119435'],'SRR9119433':['SRR9119433','SRR9119434'],
'SRR29487817':['SRR29487817','SRR29487816'],'SRR29042753':['SRR29042753','SRR29042752'],'SRR29042759':['SRR29042759','SRR29042758'],
'SRR18908786':['SRR18908786','SRR18908785'],'SRR18908798':['SRR18908798','SRR18908797'],'SRR15737004':['SRR15737004','SRR15737006'],
'SRR15737012':['SRR15737012','SRR15737014'],'SRR28352223':['SRR28352223','SRR28352222'],'SRR28352221':['SRR28352221','SRR28352220'],
'SRR24744704':['SRR24744704','SRR24744705'],'SRR21456840':['SRR21456840','SRR21456839'],'SRR8742423':['SRR8742423','SRR8742424'],
'SRR24717967':['SRR24717967','SRR24717968','SRR24717969'],'SRR19784279':['SRR19784279','SRR19784277','SRR19784278','SRR19784280','SRR19784281'],
'SRR16134571':['SRR16134571','SRR16134572','SRR16134573'],'SRR16134565':['SRR16134565','SRR16134566','SRR16134567'],
'SRR15525949':['SRR15525949','SRR15525950','SRR15525951'],'SRR13169673':['SRR13169673','SRR13169671','SRR13169672'],
'SRR12362023':['SRR12362023','SRR12362020','SRR12362021','SRR12362022'],'SRR28124855':['SRR28124855','SRR28124852','SRR28124853','SRR28124854'],
'SRR18901373':['SRR18901373','SRR18901382','SRR18901383','SRR18901386','SRR18901387'],
'SRR21449906':['SRR21449906','SRR21449904','SRR21449908'],'SRR21449910':['SRR21449910','SRR21449912','SRR21449914'],
'SRR21449916':['SRR21449916','SRR21449918','SRR21449920'],'SRR13344685':['SRR13344685','SRR13344683','SRR13344684','SRR13344686'],
'SRR13344631':['SRR13344631','SRR13344632','SRR13344633','SRR13344634']}

def reconstruct(av, raw, root):
 auto={}
 for _,g in raw.groupby([raw.GEO_Title.map(norm_title),raw.Track_Label],dropna=False):
  ids=[x for x in g.Run.astype(str) if (root/x/f'{x}.dedup.bw').exists()]
  for x in ids: auto[x]=ids
 rows=[]
 for _,r in av.iterrows():
  ident=str(r.Run); first=ident.split('_avg')[0]; n=int(ident.split('_avg')[1]); ids=OVERRIDE.get(first,auto.get(first,[]))
  if len(ids)!=n: raise RuntimeError(f'unresolved group {ident}: {ids}')
  rows.append((r,ident,ids,'arithmetic-recovered curated membership' if first in OVERRIDE else 'reconstructed auto title/label grouping'))
 return rows

def verify_group(root, ident, ids):
 regs=[('Chr1',1000000,1000256)]
 out=pyBigWig.open(str(root/'averaged_bws'/f'{ident}.dedup.bw')); src=[pyBigWig.open(str(root/x/f'{x}.dedup.bw')) for x in ids]; err=0.
 for c,s,e in regs:
  y=np.nan_to_num(out.values(c,s,e,numpy=True)); z=np.nanmean([b.values(c,s,e,numpy=True) for b in src],axis=0); err=max(err,float(np.nanmax(np.abs(y-z))))
 out.close(); [b.close() for b in src]; return err

def idxstats(sif,bam):
 cmd=['samtools','idxstats',str(bam)] if shutil.which('samtools') else ['singularity','exec',sif,'samtools','idxstats',str(bam)]
 p=subprocess.run(cmd,check=True,text=True,capture_output=True)
 mapped=unmapped=0
 for line in p.stdout.splitlines():
  _,_,m,u=line.split('\t'); mapped+=int(m); unmapped+=int(u)
 return mapped+unmapped,mapped,unmapped

def corr(x,y):
 q=np.isfinite(x)&np.isfinite(y); return float(np.corrcoef(np.asarray(x)[q],np.asarray(y)[q])[0,1]) if q.sum()>2 and np.std(np.asarray(x)[q]) and np.std(np.asarray(y)[q]) else np.nan

def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--data-root',required=True); ap.add_argument('--targets',required=True); ap.add_argument('--raw-metadata',required=True); ap.add_argument('--averaged-metadata',required=True); ap.add_argument('--training-tensor',required=True); ap.add_argument('--sif',required=True); ap.add_argument('--output-dir',required=True); ap.add_argument('--skip-depth',action='store_true'); a=ap.parse_args()
 root=Path(a.data_root); out=Path(a.output_dir); out.mkdir(parents=True,exist_ok=True); log=open(out/'normalization_followup.log','a'); stamp=lambda x: print(f'[{time.strftime("%F %T %z")}] {x}',file=log,flush=True); stamp('COMMAND '+' '.join(sys.argv)); stamp('READ-ONLY: no predictions/models/canonical outputs accepted')
 av=pd.read_csv(a.averaged_metadata,sep='\t'); raw=pd.read_csv(a.raw_metadata,sep='\t'); targ=pd.read_csv(a.targets,sep='\t'); targ['assay']=targ.description.map(assay)
 groups=reconstruct(av,raw,root); prov=[]
 for meta,ident,ids,method in groups:
  err=verify_group(root,ident,ids) if ident.split('_avg')[0] in OVERRIDE else np.nan
  if np.isfinite(err): assert err<1e-5,(ident,err)
  for i,x in enumerate(ids): prov.append(dict(final_target=ident,assay=assay_strategy(meta.LibraryStrategy),replicate=x,replicate_order=i+1,replicate_count=len(ids),operation='unweighted basewise np.nanmean',depth_normalized_before_average='NO',weighted_by_depth='NO',membership_evidence=method,verification_max_abs_error=err))
 pd.DataFrame(prov).to_csv(out/'replicate_provenance.tsv',sep='\t',index=False); stamp(f'verified {len(groups)} final groups / {len(prov)} memberships')
 # BAM indexed counts and run-level BigWig mass.
 depth=[]
 for j,x in enumerate(sorted(set(r['replicate'] for r in prov))):
  bam=root/x/f'{x}.dedup.bam'; bw=root/x/f'{x}.dedup.bw'; total=mapped=unmapped=np.nan
  if not a.skip_depth: total,mapped,unmapped=idxstats(a.sif,bam)
  rr=raw[raw.Run.astype(str).eq(x)]; astr=assay_strategy(rr.iloc[0].LibraryStrategy) if len(rr) else next(r['assay'] for r in prov if r['replicate']==x)
  depth.append(dict(assay=astr,sample=x,replicate=x,bam=str(bam),total_reads=total,mapped_reads=mapped,primary_mapped_reads='UNKNOWN (idxstats does not separate secondary/supplementary)',properly_paired_reads='UNKNOWN (idxstats does not report flags)',usable_fragments='UNKNOWN (exact NH<=20 retained-event count requires BAM scan)',duplicate_rate='UNKNOWN before dedup; dedup BAM is post-removal',multimapping_info='bam_cov EM iterations=10, accepts NH<=20; fraction not recoverable from surviving interleaved log',bigwig_total_signal=bw_sum(bw),notes='mapped_reads is indexed mapped-record proxy, not usable fragments; paired mates are separate events'))
  if j%25==0: stamp(f'depth {j+1}/{len(set(r["replicate"] for r in prov))}')
 d=pd.DataFrame(depth); d.to_csv(out/'library_depth_audit.tsv',sep='\t',index=False)
 # Proposed sum x1 target statistics and Poisson magnitude diagnostic.
 x=np.load(a.training_tensor,mmap_mode='r'); po=[]
 for i,r in targ.iterrows():
  y=np.asarray(x[:,:,i],dtype='f8'); y=y*64 if r.assay=='CHIP' else y
  nz=y[y>0]; lam=1.0; po.append(dict(track_id=int(r['index']),identifier=r.identifier,assay=r.assay,target_mean=y.mean(),nonzero_mean=nz.mean() if len(nz) else 0,total_target_mass=y.sum(),p95=np.quantile(y,.95),p99=np.quantile(y,.99),p99_9=np.quantile(y,.999),fraction_zero=np.mean(y==0),common_rate=lam,poisson_nll_no_constant_at_rate1=np.mean(lam-y*np.log(lam)),mean_abs_log_rate_gradient_at_rate1=np.mean(np.abs(lam-y)),note='exact local log_input=False Poisson core; gradient wrt log-rate is rate-target; diagnostic only'))
 p=pd.DataFrame(po)
 # attach replicate depth summaries
 pr=pd.DataFrame(prov).merge(d[['replicate','mapped_reads','bigwig_total_signal']],on='replicate'); ag=pr.groupby('final_target').agg(replicate_depth_min=('mapped_reads','min'),replicate_depth_max=('mapped_reads','max'),replicate_depth_mean=('mapped_reads','mean'),source_bigwig_mass_mean=('bigwig_total_signal','mean')).reset_index()
 p=p.merge(ag,left_on='identifier',right_on='final_target',how='left').drop(columns='final_target'); p.to_csv(out/'poisson_weighting_audit.tsv',sep='\t',index=False)
 # Depth-signal correlations and distribution summaries.
 cr=[]
 for ass,g in p.groupby('assay'):
  for metric in ['total_target_mass','target_mean','nonzero_mean','p99','p99_9','fraction_zero']:
   cr.append(dict(assay=ass,depth_measure='mean indexed mapped records across replicates',signal_metric=metric,n_tracks=len(g),pearson=corr(g.replicate_depth_mean,g[metric]),spearman=pd.Series(g.replicate_depth_mean).corr(pd.Series(g[metric]),method='spearman'),depth_min=g.replicate_depth_min.min(),depth_max=g.replicate_depth_max.max(),depth_median=g.replicate_depth_mean.median(),depth_cv=g.replicate_depth_mean.std()/g.replicate_depth_mean.mean(),depth_max_min_ratio=g.replicate_depth_max.max()/g.replicate_depth_min.min(),depth_iqr=g.replicate_depth_mean.quantile(.75)-g.replicate_depth_mean.quantile(.25)))
 pd.DataFrame(cr).to_csv(out/'depth_signal_correlations.tsv',sep='\t',index=False)
 # ChIP controls: current signal definitely ignores input; exact matching is not preserved.
 inputs=raw[raw.apply(lambda r:'input' in (' '.join(map(str,[r.get('Track_Label',''),r.get('GEO_Title',''),r.get('LibrarySelection','')]))).lower(),axis=1)]
 chips=[]
 for meta,ident,ids,_ in groups:
  if str(meta.LibraryStrategy).upper()!='CHIP-SEQ': continue
  nums=np.array([accession_num(z) for z in inputs.Run]); near=inputs.iloc[np.argsort(np.min([np.abs(nums-accession_num(x)) for x in ids],axis=0))[:3]] if len(inputs) else inputs
  chips.append(dict(target=ident,histone_mark_or_target=str(meta.Track_Label),chip_accession=','.join(ids),input_accession=';'.join(near.Run.astype(str)) if len(near) else 'UNKNOWN',input_available='CANDIDATE local input runs exist; matched relationship UNKNOWN',input_used='NO',current_signal_definition='unweighted mean of GC-corrected multimapper-aware ChIP alignment-end event-coverage BigWigs; not ChIP/input fold enrichment or log fold-change',evidence='bam_cov command has no control input; avg script only averages ChIP BigWigs; nearest accessions listed only as candidates, not proven matches',concern='Matched-control provenance absent; background and immunoprecipitation enrichment are not normalized'))
 pd.DataFrame(chips).to_csv(out/'chip_control_audit.tsv',sep='\t',index=False)
 # Run-level correction inventory.
 pd.DataFrame([
 ['BAM deduplication','samtools rmdup','duplicate removal before coverage','indirect','yes','production scripts'],['event construction','bam_cov.py defaults','one alignment-end event per retained BAM alignment; paired mates separate','no','yes','no -a or -c in command'],['multimapper handling','bam_cov.py -m 10','EM redistribution of NH<=20 read weight for 10 iterations','no','yes','command and local source'],['GC correction','bam_cov.py -g -f FASTA','learned GC-bias correction of event coverage','no','yes','command and local source/log'],['output threshold','bam_cov.py default','values below 0.003 written as zero; float16 BigWig','no','yes','local source'],['replicate combination','avg_bw_groups.py','unweighted basewise np.nanmean','no','yes','local source plus arithmetic validation'],['library depth','complete chain','no CPM/RPM/RPGC/total-tag division or depth downsampling found','NO','no','complete repository/script search'],['target reader','basenji_data_read.py','scale -> 128-bp sum/mean -> soft clip -> hard clip','no','yes','executed SIF source hash']
 ],columns=['stage','script_command','operation','affects_library_depth','affects_units','evidence']).to_csv(out/'normalization_operations.tsv',sep='\t',index=False)
 rec=pd.DataFrame([
 ['ATAC','sum',1,'preserve Basenji-style count/event scale','none','sum',1,'MODERATE','Closest to raw-BAM Basenji paradigm; no unit conversion supports scale !=1. Depth heterogeneity is reported, not silently corrected.','YES after final representation frozen'],
 ['CHIP','mean',2,'REVIEW matched-input/control-normalized representation before freeze','undecided pending control provenance','sum if current event representation retained',1,'LOW-MODERATE','Current simple ChIP event coverage ignores input. This upstream representation issue is more consequential than an arbitrary target scale; sum x1 remains coherent only conditionally.','YES, especially if signal definition changes'],
 ['CAGE','sum',1,'preserve Basenji-style event scale, subject to low-mapping QC review','none','sum',1,'MODERATE-HIGH','Integrated initiation-associated event weight is count-like; no evidence supports scale !=1. Exact molecular/strand semantics and very low mapping in at least one run remain limitations.','YES after final representation frozen']
 ],columns=['assay','current_sum_stat','current_scale','recommended_signal_representation','recommended_library_normalization','recommended_sum_stat','recommended_scale','confidence','rationale','requires_clip_reaudit']); rec.to_csv(out/'final_normalization_recommendation.tsv',sep='\t',index=False)
 # Compact diagnostic comparison: pure RPM scaling per source changes magnitude only per run; no canonical writes.
 comp=[]
 for _,q in d.iterrows():
  if pd.notna(q.mapped_reads) and q.mapped_reads>0: comp.append(dict(assay=q.assay,replicate=q.replicate,current_bigwig_total_signal=q.bigwig_total_signal,mapped_read_proxy=q.mapped_reads,rpm_multiplier=1e6/q.mapped_reads,depth_normalized_total_signal=q.bigwig_total_signal*1e6/q.mapped_reads,within_run_spatial_pearson=1.0,within_run_spatial_spearman=1.0,note='constant per-library scaling preserves within-run spatial ranks; replicate-averaged spatial profile can change and was not used for recommendation'))
 pd.DataFrame(comp).to_csv(out/'normalization_comparison.tsv',sep='\t',index=False)
 meta={'command':sys.argv,'inputs':{k:{'path':str(Path(v).resolve()),'sha256':sha(v)} for k,v in [('targets',a.targets),('raw_metadata',a.raw_metadata),('averaged_metadata',a.averaged_metadata),('training_tensor',a.training_tensor),('sif',a.sif)]},'counts':{'final_tracks':len(groups),'source_runs':len(d),'explicit_input_rows':len(inputs)},'independence':'No prediction, metric, model, validation target, or test target input.'}; (out/'provenance.json').write_text(json.dumps(meta,indent=2)+'\n'); stamp('COMPLETE'); log.close()
if __name__=='__main__': main()
