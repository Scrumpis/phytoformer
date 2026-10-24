from pathlib import Path
import csv,json,hashlib,datetime,collections,struct
import numpy as np
import pyBigWig
OUT=Path(__file__).resolve().parent
REPO=OUT.parents[1]
AL=Path('/mnt/gs21/scratch/john7932/enformer/alyrata')
OLD=AL/'revalidation/figure3_canonical_targets_20260831'
NEW=AL/'revalidation/figure3_final_canonical_ath_checkpoint_20260904_v2'
HEAT=REPO/'publication_figures_20261005_fig3a_finishing_v15'
def read(p):
 with open(p) as f:return list(csv.DictReader(f,delimiter='\t'))
def write(name,rows):
 if not rows:return
 keys=list(dict.fromkeys(k for r in rows for k in r))
 with open(OUT/name,'w') as f:
  w=csv.DictWriter(f,keys,delimiter='\t');w.writeheader();w.writerows(rows)
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
files=set(); summaries=[]
# Inventory all candidate enrichment summaries and ranking matrices in the repository and accessible A. lyrata tree.
for root in [REPO,AL]:
 for p in root.rglob('*'):
  if not p.is_file() or OUT in p.parents:continue
  if (p.name.endswith('.summary.tsv') or p.name=='rankings.tsv' or p.name in ['fig3c_all_values.tsv','Fig3b_window_correlations.tsv','pairwise_metrics.csv']):
   files.add(p)
   if p.name.endswith('.summary.tsv'):
    try:
     for r in read(p):
      if 'fold_enrichment_over_random' in r:
       r={'source_file':str(p),**r};n=float(r['n_bins_total']);a=float(r['n_true_peak_bins']);b=float(r['n_predicted_peak_bins']);o=float(r['n_overlap_bins']);r['independent_fold_from_counts']=o*n/(a*b) if a*b else '';r['fold_reproduction_abs_error']=abs(float(r['fold_enrichment_over_random'])-float(r['independent_fold_from_counts'])) if a*b else '';summaries.append(r)
    except Exception as e: summaries.append({'source_file':str(p),'error':str(e)})
write('enrichment_candidates.tsv',summaries)
meta={int(r['index']):r for r in read(REPO/'preprocess/athaliana_tair10_targets.txt')}
heat={int(r['track_index']):r for r in read(HEAT/'rows.tsv')}
deltas=[];stats=[];comparisons={}
for idx,mark in [(1,'H3K4me3'),(0,'H3K27me3')]:
 op=OLD/"evaluation/per_target"/f"idx{idx}__{'SRR1162929_avg2' if idx else 'SRR1162931_avg2'}/rankings.tsv"
 npth=NEW/'evaluation_whole_genome/per_target'/op.parent.name/'rankings.tsv'
 a={int(r['pred_idx']):r for r in read(op)};b={int(r['pred_idx']):r for r in read(npth)}
 assert set(a)==set(b)==set(meta)==set(heat)==set(range(176))
 for i in a:
  assert a[i]['pred_identifier']==b[i]['pred_identifier']==heat[i]['track_ID']
  av=float(a[i]['pearson_raw']);bv=float(b[i]['pearson_raw']);hv=float(heat[i][mark+'_correlation'])
  deltas.append(dict(target=mark,index=i,identifier=a[i]['pred_identifier'],assay=a[i]['pred_description'].split(':')[1] if a[i]['pred_description'].startswith('CHIP:') else a[i]['pred_description'].split(':')[0],reference=av,current=bv,heatmap=hv,delta=bv-av,heatmap_current_delta=hv-bv))
 groups=collections.defaultdict(list)
 for r in deltas:
  if r['target']==mark:groups[r['assay']].append(r)
 for g,rr in groups.items():
  for version in ['reference','current']:
   v=np.array([r[version] for r in rr]);stats.append(dict(target=mark,assay=g,version=version,n=len(v),median=np.median(v),mean=np.mean(v),min=v.min(),max=v.max(),above_0_5=int((v>.5).sum())))
 v=np.array([float(a[i]['pearson_raw']) for i in range(176)]);w=np.array([float(b[i]['pearson_raw']) for i in range(176)]);h=np.array([float(heat[i][mark+'_correlation']) for i in range(176)])
 comparisons[mark]=dict(dimensions=[176],max_abs_difference=float(np.max(abs(v-w))),unequal=int((v!=w).sum()),bitwise_identical=v.tobytes()==w.tobytes(),heatmap_vs_new_max_abs_difference=float(np.max(abs(h-w))),heatmap_vs_new_bitwise_identical=h.tobytes()==w.tobytes(),reference_above_0_5=int((v>.5).sum()),current_above_0_5=int((w>.5).sum()),reference_scaffolds=sorted(set(r['targ_scaffolds'] for r in a.values())),reference_bins=sorted(set(r['targ_bins'] for r in a.values())),current_bins=sorted(set(r['targ_bins'] for r in b.values())))
 files.update([op,npth,HEAT/'rows.tsv',HEAT/'inputs'/f'{mark}_rankings.tsv'])
write('matrix_entry_comparison.tsv',deltas);write('matrix_group_statistics.tsv',stats)
(OUT/'matrix_comparison.json').write_text(json.dumps(comparisons,indent=2))
# Independently reproduce R's 1-based inclusive, overlap-weighted 25-bp display bins.
def display(p):
 bw=pyBigWig.open(str(p)); intervals=bw.intervals('scaffold_4',21899999,21950000) or [];bw.close();vals=[]
 for start in range(21900000,21950001,25):
  end=min(start+24,21950000);num=den=0.
  for s,e,v in intervals:
   overlap=min(e,end)-max(s+1,start)+1
   if overlap>0 and np.isfinite(v):num+=overlap*v;den+=overlap
  vals.append(num/den if den else 0.)
 return np.array(vals)
bref=read(REPO/'revalidation/figure3_publication/canonical_figure3_sum1_softclip192_20260831/Fig3b_window_correlations.tsv');bnew=read(NEW/'figure/Fig3b_window_correlations.tsv');br=[];arrays=[]
for a,b in zip(bref,bnew):
 assert (a['assay'],a['prediction_identifier'],a['interval'])==(b['assay'],b['prediction_identifier'],b['interval'])
 ps=[Path(a['prediction_path']),Path(b['prediction_path']),Path(a['observed_path']),Path(b['observed_path'])];files.update(ps)
 p,q,t,u=[display(x) for x in ps];r=np.corrcoef(p,t)[0,1];s=np.corrcoef(q,u)[0,1]
 br.append(dict(assay=a['assay'],identifier=a['prediction_identifier'],reference_prediction=str(ps[0]),current_prediction=str(ps[1]),reference_observed=str(ps[2]),current_observed=str(ps[3]),bins=len(p),reference_r=r,current_r=s,reference_saved_r=a['window_r'],current_saved_r=b['window_r'],reference_r_error=abs(r-float(a['window_r'])),current_r_error=abs(s-float(b['window_r'])),prediction_max_abs_difference=float(max(abs(p-q))),prediction_unequal=int((p!=q).sum()),observed_max_abs_difference=float(max(abs(t-u))),observed_unequal=int((t!=u).sum())))
 for i in range(len(p)):arrays.append(dict(assay=a['assay'],bin_start_1based=21900000+25*i,reference_prediction=p[i],current_prediction=q[i],reference_observed=t[i],current_observed=u[i]))
write('browser_comparison.tsv',br);write('browser_display_arrays.tsv',arrays)
for root in [OLD,NEW,AL/'revalidation/figure3_canonical_20260826']:
 for sub in ['provenance','partitions']:
  if (root/sub).exists():files.update(p for p in (root/sub).iterdir() if p.is_file() and p.stat().st_size<3000000)
for p in [REPO/'plots/assemble_fig3_vector.R',REPO/'plots/fig3a_alyrata_transfer_violin.R',REPO/'plots/fig3b_genomic_tracks.R',REPO/'plots/fig3c_threshold_recovery.R',REPO/'annotation/regulatory_retrieval_metrics.py',REPO/'revalidation/run_retrieval_threshold_grid.py',REPO/'revalidation/run_fig3_final_canonical_checkpoint.sh',REPO/'revalidation/figure3_target_preprocessing/run_corrected_figure3.sh',REPO/'publication_figures_20261004_fig3a_metadata_heatmap_v1/code/build.py',HEAT/'code/build.py',HEAT/'inputs/current_Fig3.svg',REPO/'preprocess/athaliana_tair10_targets.txt']:files.add(p)
inv=[]
for p in sorted(files):
 if p.exists():
  st=p.stat();inv.append(dict(path=str(p),bytes=st.st_size,mtime_utc=datetime.datetime.fromtimestamp(st.st_mtime,datetime.timezone.utc).isoformat(),sha256=sha(p)))
write('file_inventory.tsv',inv)
print(json.dumps(comparisons,indent=2));print('Inventory files',len(inv),'enrichment rows',len(summaries));print(json.dumps(br,indent=2))
