#!/usr/bin/env python3
"""Independent, fail-closed cross-figure provenance and numeric audit."""
from __future__ import annotations
import csv, hashlib, json, os, subprocess
from pathlib import Path
import h5py, numpy as np, pandas as pd, pyBigWig

REPO=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
ATH=Path('/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap')
ATH_MAN=REPO/'revalidation/preprocessing_ab_20260828/targets_sum_scale1_softclip_atac256_cage64_chip608.txt'
DS_MAN=REPO/'revalidation/subset_finetune_frozen_preprocessing/dataset_manifest.json'
F1=Path('/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260903_v2')
F1_OLD=Path('/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_canonical_final_20260826_v5')
ZERO=Path('/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_human_zero_shot_20260826')
F2=Path('/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure2_publication_20260831_chr4_restored_final_v3')
F2E=Path('/mnt/gs21/scratch/john7932/enformer/athaliana/finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100/test_evaluation_rc_tta.20260828T093011-0400')
ALY=Path('/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_target_preprocessing_20260831')
ALY_DS=ALY/'canonical_dataset'; ALY_OBS=ALY/'canonical_observed_bigwigs_exact_extremeclip'
F3=REPO/'revalidation/figure3_publication/canonical_figure3_sum1_softclip192_20260831'
F3E=Path('/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_canonical_targets_20260831/evaluation')
F3P=Path('/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_canonical_20260826/prediction_stage/predictions')

def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(16<<20),b''):h.update(b)
 return h.hexdigest()
def pearson(x,y):
 x=np.asarray(x,dtype=np.float64);y=np.asarray(y,dtype=np.float64)
 m=np.isfinite(x)&np.isfinite(y)
 if m.sum()<2: raise AssertionError('fewer than two finite pairs')
 x=x[m]-x[m].mean();y=y[m]-y[m].mean();d=np.sqrt(x@x*(y@y))
 if not np.isfinite(d) or d==0: raise AssertionError('zero/invalid variance')
 return float(x@y/d)
def softclip(x,t):
 x=np.asarray(x,dtype=np.float64).copy();m=x>t;x[m]=t-1+np.sqrt(x[m]-t+1);return x
def write_tsv(p,rows,fields=None):
 fields=fields or list(rows[0]);
 with open(p,'w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
def bed_rows(p):
 return [(a,int(b),int(c),d) for a,b,c,d,*_ in (x.rstrip().split('\t') for x in open(p))]
def output_state():
 paths=[F1/x for x in ('Fig1.svg','Fig1.pdf','Fig1.png')]+[F2/x for x in ('Fig2.svg','Fig2.pdf','Fig2.png')]+[F3/x for x in ('Fig3.svg','Fig3.pdf','Fig3.png')]
 return [{'path':str(p),'realpath':str(p.resolve()),'size':p.stat().st_size,'mtime_ns':p.stat().st_mtime_ns,'sha256':sha(p)} for p in paths]
def dense_bins(path):
 bw=pyBigWig.open(str(path)); out=[]
 for chrom,length in bw.chroms().items():
  n=(length+127)//128;a=np.zeros(n,np.float64)
  for s,e,v in bw.intervals(chrom) or []:
   if s%128==0 and e==min(s+128,length): a[s//128]=v
   else:
    b0=s//128;b1=(e-1)//128
    for b in range(b0,b1+1):
     bs=b*128;be=min(bs+128,length);a[b]+=v*(min(e,be)-max(s,bs))/(be-bs)
  out.append(a)
 bw.close();return np.concatenate(out)
def window25(path,chrom,start,end):
 # Independently reproduce the plotted R/GRanges convention: coordinates are
 # one-based inclusive and seq(start,end,25) includes a final one-base bin.
 bw=pyBigWig.open(str(path));out=[]
 for s1 in range(start,end+1,25):
  e1=min(s1+24,end);v=bw.stats(chrom,s1-1,e1,type='mean',exact=True)[0]
  out.append(0 if v is None or not np.isfinite(v) else v)
 bw.close();return np.asarray(out,dtype=np.float64)

def main():
 OUT.mkdir(parents=True,exist_ok=True)
 commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO,text=True).strip()
 branch=subprocess.check_output(['git','branch','--show-current'],cwd=REPO,text=True).strip()
 status=subprocess.check_output(['git','status','--porcelain=v1'],cwd=REPO,text=True)
 (OUT/'FREEZE.json').write_text(json.dumps({'commit':commit,'branch':branch,'cwd':str(REPO),'outputs':output_state()},indent=2)+'\n')
 (OUT/'GIT_STATUS.txt').write_text(status)

 ds=json.load(open(DS_MAN)); assert ds['dataset_id']=='dataset_403c3e65774b1253'
 expected={'ATAC':256,'CAGE':64,'CHIP':608}; athm=pd.read_csv(ATH/'targets.txt',sep='\t'); srcm=pd.read_csv(ATH_MAN,sep='\t')
 assert sha(ATH/'targets.txt')==sha(ATH_MAN)==ds['files']['targets.txt']=='90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d'
 assert athm.equals(srcm) and athm['index'].tolist()==list(range(176)) and athm.identifier.is_unique
 for _,r in athm.iterrows():
  assay=r.description.split(':',1)[0].upper();assert r.sum_stat=='sum' and r.scale==1 and r.clip_soft==expected[assay]
 id_hash=hashlib.sha256('\n'.join(athm.identifier).encode()).hexdigest()

 with np.load(F2E/'predictions_and_targets.npz') as z: ft=np.array(z['predictions']); current=np.array(z['targets'])
 pred=np.load(ZERO/'human_test_predictions.float32.npy',mmap_mode='r'); old=np.load(ZERO/'plant_test_targets.float32.npy',mmap_mode='r')
 f1mat=np.load(F1/'source_data/fig1_pearson_matrix.npy')
 assert current.shape==old.shape==(46,896,176) and pred.shape==(46,896,5313)
 f1sel=pd.read_csv(F1/'source_data/fig1d_selection.tsv',sep='\t');f1track=pd.read_csv(F1/'source_data/fig1d_track_values.tsv',sep='\t')
 rows=[]
 for _,s in f1sel.iterrows():
  q=f1track[f1track.example_order.eq(s.example_order)];x=q[q.signal_type.eq('zero_shot')].score;y=q[q.signal_type.eq('observed')].score;r=pearson(x,y)
  assert len(x)==len(y)==196 and s.region_end-s.region_start==25000 and abs(r-s.display_pearson)<1e-12
  rows.append(dict(figure='1',panel='d',species='A. thaliana',assay=s.plant_description.split(':')[0],target_id=s.plant_identifier,observed_source_path=str(F2E/'predictions_and_targets.npz')+'::targets',prediction_source_path=str(ZERO/'human_test_predictions.float32.npy')+f'::channel_{s.human_pred_index}',preprocessing_source=str(ATH_MAN),manifest=str(ATH/'targets.txt'),manifest_sha256=sha(ATH/'targets.txt'),sum_statistic='sum',scale=1,clipping_threshold=int(athm.iloc[int(s.plant_target_index)].clip_soft),genomic_region=f'{s.chromosome}:{s.region_start}-{s.region_end}',correlation_method='Pearson over 196 displayed 128-bp values; finite pairs; zeros retained',recomputed_correlation=r,stored_displayed_correlation=s.display_pearson,status='PASS'))
 for ti in (21,1,18,24,142):
  hi=int(np.argmax(f1mat[:,ti]));r=pearson(pred[:,:,:,] .reshape(-1,5313)[:,hi],current.reshape(-1,176)[:,ti]);assert abs(r-f1mat[hi,ti])<2e-12
  rows.append(dict(figure='1',panel='a-c',species='A. thaliana',assay=athm.iloc[ti].description.split(':')[0],target_id=athm.iloc[ti].identifier,observed_source_path=str(F2E/'predictions_and_targets.npz')+'::targets',prediction_source_path=str(ZERO/'human_test_predictions.float32.npy')+f'::channel_{hi}',preprocessing_source=str(ATH_MAN),manifest=str(ATH/'targets.txt'),manifest_sha256=sha(ATH/'targets.txt'),sum_statistic='sum',scale=1,clipping_threshold=int(athm.iloc[ti].clip_soft),genomic_region='46 held-out windows; 41,216 bins',correlation_method='pooled Pearson; finite pairs; zeros retained',recomputed_correlation=r,stored_displayed_correlation=f1mat[hi,ti],status='PASS'))

 f2metrics=pd.read_csv(F2/'source_data/fig2a_per_track_metrics.tsv',sep='\t').sort_values('index')
 for ti in (21,1,18,142):
  r=pearson(ft[:,:,ti].ravel(),current[:,:,ti].ravel());stored=float(f2metrics[f2metrics['index'].eq(ti)].pearson_r.iloc[0]);assert abs(r-stored)<2e-6
  rows.append(dict(figure='2',panel='a',species='A. thaliana',assay=athm.iloc[ti].description.split(':')[0],target_id=athm.iloc[ti].identifier,observed_source_path=str(F2E/'predictions_and_targets.npz')+'::targets',prediction_source_path=str(F2E/'predictions_and_targets.npz')+'::predictions',preprocessing_source=str(ATH_MAN),manifest=str(ATH/'targets.txt'),manifest_sha256=sha(ATH/'targets.txt'),sum_statistic='sum',scale=1,clipping_threshold=int(athm.iloc[ti].clip_soft),genomic_region='46 held-out windows; 41,216 bins',correlation_method='pooled Pearson; finite pairs; zeros retained',recomputed_correlation=r,stored_displayed_correlation=stored,status='PASS'))
 f2c=pd.read_csv(F2/'source_data/fig2c_track_values.tsv',sep='\t'); f2corr=pd.read_csv(F2/'fig2c_displayed_region_correlations.tsv',sep='\t')
 q=f2c[(f2c.assay.eq('ATAC'))];truth=q[q.signal_type.eq('truth')].sort_values('start').score
 for sig in ('zero_shot','prediction'):
  x=q[q.signal_type.eq(sig)].sort_values('start').score;r=pearson(x,truth);trace={'zero_shot':'Zero-shot','prediction':'Fine-tuned'}[sig];stored=float(f2corr[(f2corr.assay.eq('ATAC'))&(f2corr.trace.eq(trace))].pearson_r.iloc[0]);assert abs(r-stored)<1e-12
  rows.append(dict(figure='2',panel='c',species='A. thaliana',assay='ATAC',target_id=q.plant_identifier.dropna().iloc[0] if 'plant_identifier' in q else 'SRR12362023_avg4',observed_source_path=str(F2/'source_data/fig2c_track_values.tsv'),prediction_source_path=str(F2/'source_data/fig2c_track_values.tsv')+f'::{sig}',preprocessing_source=str(ATH_MAN),manifest=str(ATH/'targets.txt'),manifest_sha256=sha(ATH/'targets.txt'),sum_statistic='sum',scale=1,clipping_threshold=256,genomic_region='Chr4:14310000-14325000',correlation_method='Pearson over 119 displayed values; finite pairs; zeros retained',recomputed_correlation=r,stored_displayed_correlation=stored,status='PASS'))

 # Direct A. thaliana source -> HDF5 -> Fig1/Fig2 observed checks.
 beds=bed_rows(ATH/'sequences.bed');test=[x for x in beds if x[3]=='test']; global_test_offset=sum(x[3] in ('train','valid') for x in beds)
 spot=[]
 extreme_spot=[]
 for ti in (21,1,18,24,142):
  r=athm.iloc[ti];chrom,start,end,_=test[5]
  bw=pyBigWig.open(r.file);base=bw.values(chrom,start,end,numpy=True).astype(np.float16);bw.close();assert not np.isnan(base).any()
  pooled=base.reshape(896,128).sum(axis=1,dtype=np.float32);trans=softclip(pooled,float(r.clip_soft))
  with h5py.File(ATH/f'seqs_cov/{ti}.h5') as h: h5=np.array(h['targets']); ceiling=float(h5.max());hrow=h5[global_test_offset+5]
  rebuilt=np.minimum(trans,ceiling).astype(np.float16);assert np.array_equal(rebuilt,hrow)
  arr=current[5,:,ti]; assert np.array_equal(hrow,arr.astype(np.float16))
  spot.append({'target_index':ti,'identifier':r.identifier,'assay':r.description.split(':')[0],'region':f'{chrom}:{start}-{end}','bins':896,'below_threshold_bins':int((pooled<=r.clip_soft).sum()),'above_threshold_bins':int((pooled>r.clip_soft).sum()),'max_abs_rebuilt_vs_h5':float(np.max(np.abs(rebuilt.astype(np.float32)-hrow.astype(np.float32)))),'max_abs_h5_vs_fig1_fig2_archive':float(np.max(np.abs(hrow.astype(np.float32)-arr.astype(np.float32)))),'bit_identical_rebuilt_h5':bool(np.array_equal(rebuilt,hrow)),'bit_identical_h5_archive_float16':bool(np.array_equal(hrow,arr.astype(np.float16)))})
  wi,bi=np.unravel_index(np.argmax(h5),h5.shape);chrom2,start2,end2,_=beds[wi]
  bw=pyBigWig.open(r.file);base2=bw.values(chrom2,start2,end2,numpy=True).astype(np.float16);bw.close();assert not np.isnan(base2).any();pool2=base2.reshape(896,128).sum(axis=1,dtype=np.float32);trans2=softclip(pool2,float(r.clip_soft));rebuilt2=np.minimum(trans2,ceiling).astype(np.float16);assert np.array_equal(rebuilt2,h5[wi])
  extreme_spot.append({'target_index':ti,'identifier':r.identifier,'assay':r.description.split(':')[0],'region':f'{chrom2}:{start2}-{end2}','maximum_bin_index':int(bi),'raw_pooled_sum':float(pool2[bi]),'clip_threshold':float(r.clip_soft),'expected_softclipped_value':float(trans2[bi]),'stored_float16_value':float(h5[wi,bi]),'above_threshold':bool(pool2[bi]>r.clip_soft),'bit_identical_complete_window':bool(np.array_equal(rebuilt2,h5[wi]))})

 # Figure 3 manifest and independent whole-genome/browser correlations.
 alym=pd.read_csv(ALY_DS/'targets.txt',sep='\t');assert alym['index'].tolist()==[0,1] and all(alym.sum_stat.eq('sum')) and all(alym.scale.eq(1)) and all(alym.clip_soft.eq(192))
 obsman=pd.read_csv(ALY_OBS/'canonical_observed_targets.tsv',sep='\t');assert obsman.identifier.tolist()==alym.identifier.tolist()
 f3pairs=pd.read_csv(F3E/'pairwise_metrics.csv'); f3b=pd.read_csv(F3/'Fig3b_window_correlations.tsv',sep='\t')
 for assay in ('ATAC','CAGE','CHIP'):
  hit=f3pairs[(f3pairs.pred_dtype.eq(assay))&(f3pairs.targ_idx.eq(1))].iloc[0]
  x=dense_bins(Path(hit.pred_path));y=dense_bins(Path(hit.targ_path));assert len(x)==len(y);r=pearson(x,y);assert abs(r-hit.pearson_raw)<2e-10
  rows.append(dict(figure='3',panel='a',species='A. lyrata',assay=assay,target_id=hit.targ_identifier,observed_source_path=hit.targ_path,prediction_source_path=hit.pred_path,preprocessing_source=str(REPO/'revalidation/figure3_target_preprocessing/derive_alyrata_softclip.py'),manifest=str(ALY_DS/'targets.txt'),manifest_sha256=sha(ALY_DS/'targets.txt'),sum_statistic='sum',scale=1,clipping_threshold=192,genomic_region='14 scaffolds; 1,546,078 bins',correlation_method='whole-genome pooled Pearson; finite pairs; zeros retained',recomputed_correlation=r,stored_displayed_correlation=hit.pearson_raw,status='PASS'))
 hit=f3b.iloc[0];x=window25(Path(hit.prediction_path),'scaffold_4',21900000,21950000);y=window25(Path(hit.observed_path),'scaffold_4',21900000,21950000);r=pearson(x,y);assert len(x)==len(y)==2001 and abs(r-hit.window_r)<2e-12
 rows.append(dict(figure='3',panel='b',species='A. lyrata',assay=hit.assay,target_id='SRR1162929_avg2',observed_source_path=hit.observed_path,prediction_source_path=hit.prediction_path,preprocessing_source=str(REPO/'revalidation/figure3_target_preprocessing/build_canonical_observed_bigwigs.py'),manifest=str(ALY_DS/'targets.txt'),manifest_sha256=sha(ALY_DS/'targets.txt'),sum_statistic='sum',scale=1,clipping_threshold=192,genomic_region='scaffold_4:21900000-21950000 (one-based inclusive)',correlation_method='Pearson over 2,001 independent 25-bp bins, including final 1-bp bin; finite pairs; zeros retained',recomputed_correlation=r,stored_displayed_correlation=hit.window_r,status='PASS'))

 # A. lyrata direct source reconstruction, including below/above-threshold bins.
 alyspot=[];alybeds=bed_rows(ALY_DS/'sequences.bed');alytest=[x for x in alybeds if x[3]=='test'];alyoffset=sum(x[3] in ('train','valid') for x in alybeds)
 for _,r in alym.iterrows():
  chrom,start,end,_=alytest[0];bw=pyBigWig.open(r.file);base=bw.values(chrom,start,end,numpy=True).astype(np.float16);bw.close();assert not np.isnan(base).any();pooled=base.reshape(896,128).sum(axis=1,dtype=np.float32);trans=softclip(pooled,192)
  with h5py.File(ALY_DS/f'seqs_cov/{int(r["index"])}.h5') as h:h5=np.array(h['targets']);ceiling=float(h5.max());hrow=h5[alyoffset]
  rebuilt=np.minimum(trans,ceiling).astype(np.float16);assert np.array_equal(rebuilt,hrow)
  dbw=pyBigWig.open(str(ALY_OBS/f'{r.identifier}.sum1.softclip192.bin128.bw'));derived=np.array([dbw.stats(chrom,s,s+128,type='mean',exact=True)[0] for s in range(start,end,128)]);dbw.close();assert np.array_equal(derived.astype(np.float16),hrow)
  alyspot.append({'identifier':r.identifier,'assay':'CHIP','region':f'{chrom}:{start}-{end}','bins':896,'below_threshold_bins':int((pooled<=192).sum()),'above_threshold_bins':int((pooled>192).sum()),'max_abs_rebuilt_vs_h5':float(np.max(np.abs(rebuilt.astype(np.float32)-hrow.astype(np.float32)))),'max_abs_derived_vs_h5':float(np.max(np.abs(derived.astype(np.float32)-hrow.astype(np.float32))))})

 write_tsv(OUT/'FIGURE_PANEL_PROVENANCE.tsv',rows)
 write_tsv(OUT/'ATHALIANA_NUMERIC_SPOT_CHECKS.tsv',spot)
 write_tsv(OUT/'ATHALIANA_EXTREME_PREPROCESSING_CHECKS.tsv',extreme_spot)
 write_tsv(OUT/'ALYRATA_NUMERIC_SPOT_CHECKS.tsv',alyspot)
 changes=[]
 for assay,idx in [('ATAC',21),('active_ChIP',1),('repressive_ChIP',18),('H2AZ',24),('CAGE',142)]:
  a=old[:,:,idx].astype(np.float64);b=current[:,:,idx].astype(np.float64)
  changes.append({'assay':assay,'target_index':idx,'identifier':athm.iloc[idx].identifier,'bins':a.size,'bit_identical':bool(np.array_equal(a,b)),'max_abs_difference':float(np.max(np.abs(a-b))),'mean_abs_difference':float(np.mean(np.abs(a-b))),'old_clip':float(pd.read_csv('/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_no_overlap/targets.txt',sep='\t').iloc[idx].get('clip_soft',np.nan)),'current_clip':float(athm.iloc[idx].clip_soft)})
 write_tsv(OUT/'FIG1_OLD_VS_CURRENT_TARGETS.tsv',changes)

 important=[ATH/'targets.txt',ATH/'statistics.json',ATH/'sequences.bed',ATH/'tfrecords/test-0.tfr',ATH_MAN,DS_MAN,ZERO/'human_test_predictions.float32.npy',ZERO/'plant_test_targets.float32.npy',F1/'source_data/fig1_pearson_matrix.npy',F1/'source_data/fig1d_selection.tsv',F2E/'predictions_and_targets.npz',F2/'source_data/fig2a_per_track_metrics.tsv',F2/'source_data/fig2c_track_values.tsv',ALY_DS/'targets.txt',ALY_DS/'statistics.json',ALY_DS/'sequences.bed',ALY_DS/'tfrecords/test-0.tfr',ALY_OBS/'canonical_observed_targets.tsv',F3E/'pairwise_metrics.csv',F3/'Fig3b_window_correlations.tsv',REPO/'revalidation/preprocessing_ab_20260828/run_basenji_data.sbatch',REPO/'revalidation/figure3_target_preprocessing/derive_alyrata_softclip.py',REPO/'revalidation/figure3_target_preprocessing/build_canonical_observed_bigwigs.py']
 files=[{'path':str(p),'realpath':str(p.resolve()),'file_size':p.stat().st_size,'sha256':sha(p)} for p in important]
 write_tsv(OUT/'IMPORTANT_INPUT_SHA256.tsv',files);manifest_hash=sha(OUT/'IMPORTANT_INPUT_SHA256.tsv')
 threshold_prov=json.loads((ALY/'threshold_selection/threshold_selection_provenance.json').read_text())
 target_validation=json.loads((ALY/'TARGET_VALIDATION.json').read_text())
 assert threshold_prov['primary_method']=='track_first_positive_log1p_q3_plus_3iqr_then_assay_median'
 assert threshold_prov['parameters']=={'outer_fence_k':3.0,'rounding_multiple':32}
 assert threshold_prov['independence']=='No model prediction, metric, validation-target, or test-target input is read.'
 assert target_validation['target_semantics']=={'aggregation':'sum','scale':1,'clip_soft':192}
 assert target_validation['derived_bigwigs_equal_tfr_coverage_float16'] is True
 summary={'status':'PASS','git_commit':commit,'athaliana_dataset_id':ds['dataset_id'],'athaliana_manifest_sha256':sha(ATH/'targets.txt'),'athaliana_ordered_identifier_sha256':id_hash,'fig1_fig2_same_observed_archive':True,'fig1_old_current_targets_identical':all(x['bit_identical'] for x in changes),'figure3_internal_numeric_reproduction':'PASS','figure3_actual_clip':192,'figure3_threshold_data_derived':True,'cross_species_contract':'sum; scale=1; dataset/species/assay-specific programmatic soft clipping','cross_figure_methodological_consistency':True,'important_input_manifest_sha256':manifest_hash,'correlation_assertions':len(rows)}
 (OUT/'AUDIT_SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
