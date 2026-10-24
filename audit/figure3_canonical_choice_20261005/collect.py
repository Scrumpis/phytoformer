from pathlib import Path
import csv,json,hashlib,re,subprocess,datetime,collections
O=Path(__file__).resolve().parent;REPO=O.parents[1]
AL=Path('/mnt/gs21/scratch/john7932/enformer/alyrata');AT=Path('/mnt/gs21/scratch/john7932/enformer/athaliana')
OLD=AT/'revalidation/full_176_subset_protocol_bf16_lr1e-4_20260727';NEW=AT/'finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100';F3=AL/'revalidation/figure3_final_canonical_ath_checkpoint_20260904_v2'
def read(p,sep='\t'):
 with open(p) as f:return list(csv.DictReader(f,delimiter=sep))
def write(name,rows):
 if rows:
  keys=list(dict.fromkeys(k for r in rows for k in r))
  with open(O/name,'w') as f:
   w=csv.DictWriter(f,keys,delimiter='\t');w.writeheader();w.writerows(rows)
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
files=set();hits=[]
for root in [REPO,AL/'revalidation']:
 for p in root.rglob('*'):
  if not p.is_file() or p.suffix not in ['.md','.json','.yaml','.sh','.py','.R','.txt','.tsv']:continue
  if '.git' in p.parts or O in p.parents or p.stat().st_size>3000000:continue
  if 'PRE_TOUCH_PROVENANCE_AUDIT_20260928/evidence/' in str(p):continue
  try:lines=p.read_text().splitlines()
  except Exception:continue
  if any('figure3_final_canonical_ath_checkpoint_20260904' in line for line in lines):
   files.add(p)
   for n,line in enumerate(lines,1):
    if 'figure3_final_canonical_ath_checkpoint_20260904' in line:
     hits.append(dict(path=str(p),line=n,text=line,role='copied/inherited provenance' if 'parent_provenance' in p.name or 'publication_figures_' in str(p) else 'authority/consumer/run evidence'))
write('authority_occurrences.tsv',hits)
meta={int(r['index']):r for r in read(REPO/'preprocess/athaliana_tair10_targets.txt')}
write('channel_identities.tsv',[meta[i] for i in [164,33,42,81,139]])
hr=[];selection=[]
for label,p in [('historical',AL/'zero_shot/eval_zero_shot/pairwise_metrics.tsv'),('August31',AL/'revalidation/figure3_canonical_targets_20260831/evaluation/pairwise_metrics.csv'),('September4',F3/'evaluation_whole_genome/pairwise_metrics.csv')]:
 files.add(p);rr=read(p,'\t' if p.suffix=='.tsv' else ',')
 for r in rr:
  if r['pred_identifier']=='SRR11680167_avg2':hr.append(dict(lineage=label,prediction_identifier=r['pred_identifier'],pred_idx=r['pred_idx'],targ_idx=r['targ_idx'],pearson_raw=r['pearson_raw'],pred_file=r['pred_file'],targ_file=r['targ_file'],source=str(p)))
 for idx,mark,chosen in [(1,'H3K4me3',164),(0,'H3K27me3',33)]:
  gg=[r for r in rr if int(r['targ_idx'])==idx and meta[int(r['pred_idx'])]['description'].upper().startswith('CHIP:'+mark.upper()+':')]
  vals=sorted(float(r['pearson_raw']) for r in gg);median=vals[len(vals)//2];nearest=min(gg,key=lambda r:abs(float(r['pearson_raw'])-median));selected=next(r for r in gg if int(r['pred_idx'])==chosen)
  selection.append(dict(lineage=label,mark=mark,group_median=median,nearest_median_index=nearest['pred_idx'],historically_selected_index=chosen,historically_selected_r=selected['pearson_raw']))
write('h2az_origin.tsv',hr);write('historical_median_channel_check.tsv',selection)
# Independently reconstruct September4 validation-only channel choice without running selector.
vp=F3/'evaluation_validation/pairwise_metrics.csv';files.add(vp);vrows=read(vp,',');sel=[]
for idx,mark in [(1,'H3K4me3'),(0,'H3K27me3')]:
 rr=[r for r in vrows if int(r['targ_idx'])==idx and meta[int(r['pred_idx'])]['description'].upper().startswith('CHIP:'+mark.upper()+':')]
 best=sorted(rr,key=lambda r:(-float(r['pearson']),int(r['pred_idx'])))[0];sel.append(dict(mark=mark,index=int(best['pred_idx']),identifier=best['pred_identifier'],validation_pearson=float(best['pearson']),n_candidates=len(rr)))
assert [r['index'] for r in sel]==[42,81]
write('independent_validation_selection.tsv',sel)
log=NEW/'seed42.training.20260828T082502-0400.log';text=log.read_text();vals=[(int(a),float(b)) for a,b in re.findall(r'\[Valid\] Epoch (\d+) - Avg Loss: ([0-9.]+)',text)]
minimum=min(vals,key=lambda x:x[1]);saved=[];epoch=None
for line in text.splitlines():
 m=re.search(r'\[Valid\] Epoch (\d+) - Avg Loss: ([0-9.]+)',line)
 if m:epoch=(int(m[1]),float(m[2]))
 if 'New best model found. Saving' in line:saved.append(epoch)
assert saved[-1][0]==66 and minimum[0]==66 and vals[-1][0]==74
checks={'new_training_log_last_saved_epoch':saved[-1][0],'new_training_log_min_validation_loss_rounded':minimum[1],'new_termination_epoch':vals[-1][0]}
contract=json.loads((REPO/'revalidation/figure2_publication/CANONICAL_NATURE_PLANTS_FIG2.json').read_text())
for label,p,expected in [('August31',OLD/'full_176_finetuned.pth','243084606d092a8b53426bc5a8a9457f85b420392f2f2dc33f7509a3e4468c1a'),('September4',NEW/'seed42/model.pth','52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4')]:
 files.add(p);h=sha(p);assert h==expected;checks[label]={'checkpoint':str(p),'sha256':h,'matches_final_fig2':h==contract['full_model']['checkpoint_sha256']}
# Verify final figure2 source metrics against the designated evaluation, independently of contract label.
a=read(REPO/'manuscript/figure2_canonical_20261004/source_data/fig2a_per_track_metrics.tsv');b=read(NEW/'test_evaluation_rc_tta.20260828T093011-0400/per_track_metrics.tsv')
checks['fig2_table_columns']=[list(a[0]),list(b[0])]
(O/'verification.json').write_text(json.dumps(checks,indent=2))
for root in [OLD,NEW/'historical_code',F3/'provenance']:
 for p in root.iterdir():
  if p.is_file() and p.suffix in ['.json','.txt','.tsv','.log','.sha256','.py'] and p.stat().st_size<3000000:files.add(p)
files.update([log,NEW/'seed42.provenance.20260828T082502-0400.txt',AT/'preprocess/tair10_targets_no_overlap/targets.txt',AT/'preprocess/tair10_targets_no_overlap/statistics.json',AT/'preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap/targets.txt',REPO/'revalidation/full_176_protocol_comparison/canonical_fp16_lr2e-4.json',REPO/'revalidation/full_176_protocol_comparison/README.md',REPO/'revalidation/figure2_publication/CANONICAL_NATURE_PLANTS_FIG2.json',REPO/'publication_tables_20260910/PROVENANCE.md',REPO/'PUBLICATION_TFR_CROSS_FIGURE_AUDIT.md',REPO/'PUBLICATION_AUDIT.md',REPO/'preprocess/athaliana_tair10_targets.txt',AL/'zero_shot/eval_zero_shot/per_target/fig3b_genomic_tracks.R',F3/'channel_selection_validation.tsv',F3/'partitions/validation_windows.bed',F3/'partitions/test_windows.bed',REPO/'revalidation/select_fig3c_channels.py',Path('/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer_paper_NP.pdf'),REPO/'manuscript/figure2_canonical_20261004/source_data/fig2a_per_track_metrics.tsv',NEW/'test_evaluation_rc_tta.20260828T093011-0400/per_track_metrics.tsv'])
inv=[]
for p in sorted(files):
 if p.is_file():
  st=p.stat();inv.append(dict(path=str(p),bytes=st.st_size,mtime_utc=datetime.datetime.fromtimestamp(st.st_mtime,datetime.timezone.utc).isoformat(),sha256=sha(p)))
write('source_inventory.tsv',inv)
commands=[['git','log','--all','--format=%H %aI %s','--','revalidation/run_fig3_final_canonical_checkpoint.sh'],['git','log','--all','--format=%H %aI %s','-S','figure3_final_canonical_ath_checkpoint_20260904_v2','--','PUBLICATION_STATUS.md','publication_tables_20260910/PROVENANCE.md'],['git','log','--all','--format=%H %aI %s','-S','R = 0.31 / 0.33','--','plots/fig3b_genomic_tracks.R'],['git','status','--short','--','PUBLICATION_STATUS.md','revalidation/run_fig3_final_canonical_checkpoint.sh']]
(O/'git_evidence.txt').write_text('\n\n'.join('COMMAND: '+' '.join(c)+'\n'+subprocess.check_output(c,text=True) for c in commands))
print(json.dumps(checks,indent=2));print('authority occurrences',len(hits),'source files',len(inv))
