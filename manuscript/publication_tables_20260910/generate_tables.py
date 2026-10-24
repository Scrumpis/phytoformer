#!/usr/bin/env python3
"""Read-only canonical inputs -> new, unnumbered manuscript tables. Stdlib only."""
import csv, hashlib, html, json, math, statistics, subprocess, sys
from collections import Counter
from pathlib import Path

OUT=Path(__file__).resolve().parent; REPO=OUT.parent
CONTROL=REPO/'publication_controls/canonical_scratch_20260909'
FIG2=REPO/'revalidation/figure2_publication/CANONICAL_NATURE_PLANTS_FIG2.json'
FIG3=Path('/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_final_canonical_ath_checkpoint_20260904_v2')
ALY=Path('/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_target_preprocessing_20260831')
AT=Path('/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap')
NAMED=REPO/'revalidation/preprocessing_ab_20260828/targets_sum_scale1_softclip_atac256_cage64_chip608.txt'
SOURCES={};CHECKS={}

def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for block in iter(lambda:f.read(8<<20),b''):h.update(block)
 return h.hexdigest()
def source(p,expected=None):
 p=Path(p).absolute();h=sha(p)
 if expected is not None:assert h==expected,f'hash mismatch: {p}'
 SOURCES[str(p)]={'sha256':h,'bytes':p.stat().st_size,'expected_sha256':expected}
 return p
def js(p):return json.loads(source(p).read_text())
def rows(p,sep='\t'):
 with source(p).open(newline='') as f:return list(csv.DictReader(f,delimiter=sep))
def check(k,condition):
 assert condition,k;CHECKS[k]='PASS'
def close(x,y):return math.isclose(float(x),float(y),rel_tol=0,abs_tol=1e-12)
def file(name,text):
 with (OUT/name).open('x',encoding='utf-8',newline='') as f:f.write(text)
def table(stem,data):
 for ext,sep in [('tsv','\t'),('csv',',')]:
  with (OUT/f'{stem}.{ext}').open('x',encoding='utf-8',newline='') as f:
   w=csv.DictWriter(f,fieldnames=list(data[0]),delimiter=sep,lineterminator='\n');w.writeheader();w.writerows(data)
def md_table(data,keys=None):
 keys=keys or list(data[0]);esc=lambda v:str(v).replace('|','\\|').replace('\n',' ')
 return '\n'.join(['| '+' | '.join(keys)+' |','| '+' | '.join(['---']*len(keys))+' |']+['| '+' | '.join(esc(r.get(k,'')) for k in keys)+' |' for r in data])
def preview(stem,title,data,notes,keys=None,limit=10):
 file(stem+'.md',f'# {title}\n\n{notes}\n\n'+md_table(data[:limit],keys)+f'\n\nRows: {len(data)}. Complete, unrounded data are in the adjacent TSV and CSV.\n')
def verify_sha_manifest(root):
 for line in source(root/'SHA256SUMS').read_text().splitlines():
  h,name=line.split(None,1);source(root/name.lstrip('* '),h)

def main():
 check('output_collision_absent',not list(OUT.glob('*.tsv')))
 canonical=js(FIG2);fixed=Path(canonical['full_model']['evaluation']);comparison=CONTROL/'comparison_selected';evaluation=CONTROL/'evaluation_selected'
 selection=js(CONTROL/'selection.json');selected=selection['selected'];run=Path(selected['checkpoint']).parent
 config=js(run/'config.json');status=js(run/'final_status.json');proof=js(run/'initialization_proof.json')
 check('scratch_candidate_B_seed42_lr1e4_random',(selected['candidate'],config['initialization'],config['seed'],config['learning_rate'])==('B','random',42,1e-4))
 check('validation_only_selection',selection['test_used'] is False and selected['best_validation_nll']==min(c['best_validation_nll'] for c in selection['candidates']))
 check('random_initialization_proof',proof['initialization']=='random' and proof['seed']==42 and proof['learned_pretrained_state_dict_loaded'] is False)
 check('scratch_complete',status['status']=='complete' and status['best_epoch']==selected['best_epoch'] and status['best_validation_nll']==selected['best_validation_nll'])
 source(run/'final_status.json',selected['status_sha256'])
 source(selected['checkpoint'],'5f2ec399a90b52acd8eb5d1e1f7145728a19cbe1d02111d306f20514d3a7ac5e')
 source(canonical['full_model']['checkpoint'],'52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4')
 verify_sha_manifest(comparison)
 summary=js(comparison/'summary.json');pair=rows(comparison/'paired_176_tracks.tsv');cp=js(comparison/'provenance.json')
 source(CONTROL/'compare.py',cp['source_sha256'])
 sp=js(evaluation/'provenance.json');fp=js(fixed/'provenance.json');ss=js(evaluation/'summary.json');fs=js(fixed/'summary.json')
 check('scratch_evaluator_checkpoint',sp['checkpoint']==selected['checkpoint'] and sp['checkpoint_sha256']==selected['checkpoint_sha256'])
 check('fixed_comparator_checkpoint',fp['checkpoint_sha256']==canonical['full_model']['checkpoint_sha256'])
 for name,p in [('scratch',sp),('pretrained',fp)]:
  check(name+'_evaluation_contract',p['final_exit_status']==0 and p['evaluation']['rc_tta'] and p['numerical_precision']['evaluation_autocast_dtype']=='bfloat16' and p['numerical_precision']['numpy_storage_dtype']=='float32' and p['evaluation']['test_examples']==46 and p['evaluation']['tracks']==176)
 for k in ['statistics','sequences_bed','targets']:
  check('matched_'+k,sp['dataset'][k]==fp['dataset'][k]);source(sp['dataset'][k]['path'],sp['dataset'][k]['sha256'])
 check('matched_test_shards',sp['dataset']['test_files']==fp['dataset']['test_files'])
 for q in sp['dataset']['test_files']:source(q['path'],q['sha256'])
 source(evaluation/'predictions_and_targets.npz',cp['scratch_archive_sha256']);source(fixed/'predictions_and_targets.npz',cp['comparator_archive_sha256'])
 am=rows(AT/'targets.txt');check('At_manifest_named_byte_identity',source(NAMED,'90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d').read_bytes()==(AT/'targets.txt').read_bytes())
 contract=js(CONTROL/'dataset_manifest.json');check('At_dataset_id',contract['dataset_id']=='dataset_403c3e65774b1253')
 for name,h in contract['files'].items():source(AT/name,h)
 check('At_counts_and_order',len(am)==176 and [int(r['index']) for r in am]==list(range(176)))
 check('At_identifier_uniqueness',len({r['identifier'] for r in am})==176)
 check('At_assay_counts',Counter(r['description'].split(':')[0] for r in am)=={'ATAC':64,'CHIP':109,'CAGE':3})
 for r in am:check('At_preprocessing_'+r['index'],r['sum_stat']=='sum' and float(r['scale'])==1 and float(r['clip_soft'])=={'ATAC':256,'CHIP':608,'CAGE':64}[r['description'].split(':')[0]])
 scratch=rows(evaluation/'per_track_metrics.tsv');fine=rows(fixed/'per_track_metrics.tsv')
 check('paired_row_count',len(pair)==len(scratch)==len(fine)==176)
 metrics=['scratch_pearson','finetuned_pearson','delta_r','scratch_spearman','finetuned_spearman','delta_rho','scratch_poisson_nll','finetuned_poisson_nll','delta_nll']
 for i,(r,a,b,m) in enumerate(zip(pair,scratch,fine,am)):
  check('track_order_'+str(i),int(r['index'])==int(a['index'])==int(b['index'])==int(m['index'])==i and r['identifier']==a['identifier']==b['identifier']==m['identifier'] and r['description']==m['description'])
  check('finite_metrics_'+str(i),all(math.isfinite(float(r[k])) for k in metrics))
  for metric,col in [('pearson','pearson_r'),('spearman','spearman_rho')]:
   check('source_'+metric+'_'+str(i),r['scratch_'+metric]==a[col] and r['finetuned_'+metric]==b[col])
  for s,f,d in [('scratch_pearson','finetuned_pearson','delta_r'),('scratch_spearman','finetuned_spearman','delta_rho'),('scratch_poisson_nll','finetuned_poisson_nll','delta_nll')]:check('delta_'+d+'_'+str(i),float(r[f])-float(r[s])==float(r[d]))
  check('pearson_pretraining_better_'+str(i),float(r['delta_r'])>0)
 for group,s in summary.items():
  rr=pair if group=='overall' else [r for r in pair if r['assay']==group]
  check(group+'_summary_n',len(rr)==s['tracks'])
  for key in metrics:
   v=[float(r[key]) for r in rr];check(group+'_'+key+'_summary',close(statistics.fmean(v),s[key]['mean']) and close(statistics.median(v),s[key]['median']))
  check(group+'_win_counts',s['finetuned_better_equal_worse']==dict(better=len(rr),equal=0,worse=0,undefined=0))
 for name,s in [('scratch',ss),('finetuned',fs)]:
  check(name+'_nll_reduction_agreement',abs(summary['overall'][name+'_poisson_nll']['mean']-s['mean_poisson_nll_full'])<1e-6)
 # Trace current Figure 3, not superseded artwork, back to the observed targets.
 identity={r['field']:r['value'] for r in rows(FIG3/'provenance/run_identity.tsv')}
 chain=rows(FIG3/'provenance/FINAL_CHAIN_AUDIT.tsv');check('Figure3_final_chain_passed',all(r['status']=='PASS' for r in chain))
 source(FIG3/'provenance/input_checksums.sha256');source(FIG3/'provenance/evaluation_commands.txt');source(FIG3/'provenance/figure_command.txt')
 ap=source(identity['alyrata_dataset_targets'],identity['alyrata_dataset_targets_expected_sha256']);op=source(identity['alyrata_observed_manifest'],identity['alyrata_observed_expected_sha256'])
 check('Figure3_uses_fixed_At_checkpoint',identity['checkpoint_expected_sha256']==canonical['full_model']['checkpoint_sha256'])
 aly=rows(ap);observed=rows(op);astats=js(ALY/'canonical_dataset/statistics.json');av=js(ALY/'TARGET_VALIDATION.json');threshold=rows(ALY/'threshold_selection/softclip_thresholds.tsv');tp=js(ALY/'threshold_selection/threshold_selection_provenance.json')
 source(ALY/'canonical_dataset/sequences.bed',av['hashes']['sequences_bed']);source(ap,av['hashes']['targets'])
 check('Alyrata_threshold_target_byte_identity',source(ALY/'threshold_selection/alyrata_targets_sum1_softclip.tsv').read_bytes()==ap.read_bytes())
 for inp in tp['inputs'].values():source(inp['path'],inp['sha256'])
 check('Alyrata_training_only_threshold',tp['split']['training_windows']==761 and tp['split']['validation_windows_excluded']==92 and tp['split']['test_windows_excluded']==95 and threshold[0]['rounded_threshold']=='192' and threshold[0]['number_of_tracks']=='2')
 check('Alyrata_validated',av['status']=='passed' and av['derived_bigwigs_equal_tfr_coverage_float16'] and astats==av['statistics'])
 check('Alyrata_count_order_unique',len(aly)==len(observed)==astats['num_targets']==2 and [int(r['index']) for r in aly]==[0,1] and len({r['identifier'] for r in aly})==2)
 choices=rows(FIG3/'channel_selection_validation.tsv');grid=rows(FIG3/'evaluation_whole_genome/pairwise_metrics.csv',',')
 check('Figure3_grid_observed_targets',len(grid)==352 and {r['targ_identifier'] for r in grid}=={r['identifier'] for r in aly})
 check('Figure3_selector_valid_only',all(r['selection_partition']=='valid' for r in choices) and {r['target_identifier'] for r in choices}=={r['identifier'] for r in aly})
 for a,o in zip(aly,observed):
  check('Alyrata_preprocess_'+a['index'],a['index']==o['index'] and a['identifier']==o['identifier'] and a['description']==o['description'] and a['file']==o['source_bigwig'] and a['sum_stat']==o['source_aggregation']=='sum' and a['scale']==o['source_scale']=='1' and a['clip_soft']==o['source_clip_soft']=='192')
  source(o['file'],o['derived_bigwig_sha256']);source(o['source_bigwig'],o['source_bigwig_sha256'])
  check('Alyrata_grid_manifest_'+a['index'],all(r['targ_file']==o['file'] and r['targ_source_clip_soft']=='192' for r in grid if r['targ_identifier']==a['identifier']))
  check('Alyrata_selector_manifest_'+a['index'],next(r['target_path'] for r in choices if r['target_identifier']==a['identifier'])==o['file'])
 # All source checking completes before manuscript files are written.
 from clarify_extended_data import build_rows, markdown, html_document
 ed=build_rows(summary)
 stem='Extended_Data_Table_scratch_vs_pretraining';table(stem,ed)
 legend="A. thaliana; 176 tracks, 46 held-out windows × 896 bins. One model per condition, each seed 42; tracks are descriptive summary units, not independent training or biological replicates. Random-initialization LR was selected using validation full Poisson NLL only. Both conditions use BF16 evaluation, forward/reverse-complement averaging and retained FP32 arrays. Difference = mammalian pretrained → fine-tuned minus random initialization, computed per track before aggregation. A median paired difference is NOT the difference between condition medians. Positive correlation differences and negative Poisson NLL differences favor pretraining. Poisson NLL includes the full term and is averaged over bins/windows per track, then summarized across tracks; its median is across tracks. No across-seed statistical test or error bar is reported."
 file(stem+'.md',markdown(ed))
 file(stem+'.html',html_document(ed))
 def catalog(m,species):
  return {'target_index':m['index'],'species':species,'identifier':m['identifier'],'assay':{'CHIP':'ChIP'}.get(m['description'].split(':')[0],m['description'].split(':')[0]),'description':m['description'],'source_genome_index':m['genome'],'source_bigwig':m['file'],'sum_stat':m['sum_stat'],'scale':m['scale'],'soft_clip':m['clip_soft']}
 ac=[catalog(m,'A. thaliana') for m in am];stem='Supplementary_Table_At_targets_176';table(stem,ac)
 meta_note='Canonical target order and all eight original manifest fields retained (index→target_index, genome→source_genome_index, file→source_bigwig, clip_soft→soft_clip). Assay is derived only from the description prefix, with ChIP capitalization normalized. Descriptions are otherwise verbatim. source_genome_index is a pipeline field, not a genome-assembly or chromosome identifier. Separate tissue, strand, experiment-accession and replicate-accession fields are not supplied by this manifest and have not been invented.'
 preview(stem,'Canonical A. thaliana regulatory target catalog',ac,meta_note+' Dataset dataset_403c3e65774b1253; TAIR10. ATAC=64, ChIP=109, CAGE=3; sum, scale1, soft clips256/608/64 respectively.',keys=['target_index','identifier','assay','description','sum_stat','scale','soft_clip'])
 paired=[]
 rename={'scratch_pearson':'random_initialization_pearson_r','finetuned_pearson':'mammalian_pretrained_fine_tuned_pearson_r','delta_r':'delta_pearson_r','scratch_spearman':'random_initialization_spearman_rho','finetuned_spearman':'mammalian_pretrained_fine_tuned_spearman_rho','delta_rho':'delta_spearman_rho','scratch_poisson_nll':'random_initialization_poisson_nll','finetuned_poisson_nll':'mammalian_pretrained_fine_tuned_poisson_nll','delta_nll':'delta_poisson_nll'}
 for r,m in zip(pair,ac):
  paired.append({**{k:m[k] for k in ['target_index','assay','description','identifier']},**{rename[k]:r[k] for k in metrics},**{k:m[k] for k in ['species','source_genome_index','source_bigwig','sum_stat','scale','soft_clip']}})
 stem='Supplementary_Table_At176_scratch_vs_pretrained';table(stem,paired)
 pp=[{k:(f'{float(v):.6f}' if k in rename.values() else v) for k,v in r.items()} for r in paired]
 preview(stem,'Paired regulatory prediction performance for all A. thaliana targets',pp,legend+' All 176 Pearson differences are positive. Original metric strings are preserved without rounding in TSV/CSV.',keys=['target_index','identifier','assay','random_initialization_pearson_r','mammalian_pretrained_fine_tuned_pearson_r','delta_pearson_r'])
 alycat=[]
 for m,o in zip(aly,observed):
  mark=next(r['mark'] for r in choices if r['target_identifier']==m['identifier']);assert mark in m['description']
  extra={('observed_reader_sum_stat' if k=='sum_stat' else 'observed_'+k):v for k,v in o.items() if k not in ['index','genome','identifier','description','source_bigwig']}
  alycat.append({**catalog(m,'A. lyrata'),'histone_mark':mark,'experimentally_observed_in_figure3':'yes',**extra})
 stem='Supplementary_Table_Alyrata_targets';table(stem,alycat)
 preview(stem,'Canonical A. lyrata experimentally observed target catalog',alycat,meta_note+' Exactly two observed ChIP tracks (H3K27me3, H3K4me3), both used by final Figure 3. There are no additional observed tracks in this canonical dataset. Its 176 prediction channels are A. thaliana model outputs, not 176 A. lyrata experimental targets. Target preprocessing is sum/scale1/softclip192. observed_reader_sum_stat=mean reads pretransformed 128-bp BigWig bins without summing them a second time; it does not redefine target aggregation. The observed manifest also records pre-pooling FP16 quantization, FP32 pooling and post-softclip extreme-quantile capping; these fields are retained explicitly.',keys=['target_index','identifier','assay','histone_mark','description','sum_stat','scale','soft_clip','observed_reader_sum_stat'])
 for stem,n in [('Extended_Data_Table_scratch_vs_pretraining',33),('Supplementary_Table_At176_scratch_vs_pretrained',176),('Supplementary_Table_At_targets_176',176),('Supplementary_Table_Alyrata_targets',2)]:
  with (OUT/(stem+'.tsv')).open() as f:rr=list(csv.DictReader(f,delimiter='\t'))
  with (OUT/(stem+'.csv')).open() as f:cc=list(csv.DictReader(f))
  check(stem+'_round_trip',len(rr)==n and rr==cc)
 file('validation.json',json.dumps({'status':'PASS','checks':CHECKS,'row_counts':{'extended_summary':33,'paired_At':176,'At_catalog':176,'Alyrata_catalog':2},'scratch_selection':selected,'no_training_or_inference':True},indent=2)+'\n')
 file('source_files.json',json.dumps(SOURCES,indent=2)+'\n')
 file('PROVENANCE.md','# Canonical manuscript-table provenance\n\nGenerated by `generate_tables.py` using Python '+sys.version.split()[0]+' (standard library only).\n\nRepository branch: '+subprocess.check_output(['git','branch','--show-current'],text=True).strip()+'; commit: '+subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()+'. Existing working-tree changes were preserved. No original source file was changed.\n\n## Scientific definitions\n\n'+legend+'\n\n'+meta_note+'\n\n## Canonical identities\n\nSelected scratch: candidate B, random initialization, seed42, LR1e-4, best epoch '+str(status['best_epoch'])+', stopped epoch '+str(status['stopping_epoch'])+'. Validation full Poisson NLL '+str(status['best_validation_nll'])+'. The generic evaluator model_type=finetuned is an implementation label and is not used as the scratch condition name.\n\nA. lyrata provenance follows final Figure 3 root `'+str(FIG3)+'`, its sealed chain, run identity, observed manifest and validation-only channel selector. The earlier figure3_canonical_targets_20260831 artwork is not the manuscript comparator used here. Both observed targets originate from the validated canonical_dataset with sum/scale1/clip192, and both occur in the 176×2 evaluation grid. The threshold was selected using 761 training windows only; validation/test counts are92/95.\n\nNLL source of truth is comparison_selected/summary.json and paired_176_tracks.tsv. Their per-track FP32 element loss/FP64 accumulation yields an overall mean differing by <1e-6 from the evaluator’s scalar batch-reduction NLL. This expected reduction-order difference is retained, not silently replaced. No NLL values were recomputed from inference.\n\n## Sources and hashes\n\nEvery input used by the generator is listed below and in source_files.json. A supplied expected hash was checked before generation; other files were fingerprinted for traceability. Prediction archives and both named checkpoints were rehashed. Historical source BigWigs for A. thaliana are recorded as metadata paths, not opened or used to regenerate signals.\n\n'+md_table([{'Source':p,'SHA-256':v['sha256'],'Compared with expected hash':'yes' if v['expected_sha256'] else 'fingerprinted'} for p,v in SOURCES.items()])+'\n\nAll checks are in validation.json; SHA256SUMS covers generated files. Reproduction: `python3 generate_tables.py` in a new copy of this directory containing the generator and clarify_extended_data.py; paths refer to the immutable source locations. The generator refuses existing TSV outputs.\n')
 file('README.md',"""# Phytoformer canonical manuscript tables

Descriptive titles and filenames are intentionally unnumbered. Final citation numbering is deferred until manuscript order is settled; no manuscript text was edited.

- **Extended_Data_Table_scratch_vs_pretraining**: compact descriptive comparison supporting the pretraining-control Results/Extended Data; 33 rows, separating condition summaries, per-track delta summaries and differences between condition medians. Markdown and printable HTML include title and statistical legend.
- **Supplementary_Table_At176_scratch_vs_pretrained**: 176 paired target rows supporting detailed reproducibility of the pretraining comparison.
- **Supplementary_Table_At_targets_176**: all canonical A. thaliana target metadata and preprocessing fields.
- **Supplementary_Table_Alyrata_targets**: the two experimentally observed canonical A. lyrata ChIP targets used by final Figure 3, with observed-signal representation metadata.

Each has a full-precision TSV and identical-value CSV; Markdown files provide inspection previews (the compact comparison and two-track catalog are complete). CSV companions are supplied for journal-compatible data upload, without reliance on spreadsheet number rounding. The Extended Data HTML is an editable/printable review layout, not a replacement for final journal typesetting.

## Journal presentation

Guidance checked 2026-09-10: [Nature Plants AIP and formatting](https://www.nature.com/nplants/submission-guidelines/aip-and-formatting) and [Nature Genetics AIP and formatting](https://www.nature.com/ng/submission-guidelines/aip-and-formatting). Both request clear titles/captions and explanatory statistical legends, and accept CSV/Excel for complex supplementary tables. Accordingly, files include descriptive titles, explicit sample units, metric/difference definitions and full numerical source data. No unsupported P values, seed-based inference, colours or significance symbols were added. Final submission numbering/citations and document placement remain editorial assembly steps, intentionally not assigned here.

Source metadata are preserved, including verbatim descriptions; assay display labels use ATAC, ChIP and CAGE. A manifest identifier ending in _avg2/_avg3/_avg4 is retained as supplied and is not expanded into an invented replicate-accession list. Internal source_genome_index is not interpreted as an assembly identifier. Undefined separate metadata fields are omitted, not guessed.

**Difference convention:** mammalian pretrained → fine-tuned minus random initialization for all metrics. Positive Pearson/Spearman differences favor pretraining; negative NLL differences favor pretraining. A median paired difference is not the difference of the two medians.

See PROVENANCE.md, source_files.json, validation.json and SHA256SUMS. No retraining, inference, Candidate A test evaluation, canonical artifact modification or figure regeneration was performed.
""")
 files=sorted(p for p in OUT.iterdir() if p.is_file() and p.name!='SHA256SUMS')
 file('SHA256SUMS',''.join(f'{sha(p)}  {p.name}\n' for p in files))
 print(json.dumps({'status':'PASS','checks':len(CHECKS),'source_files':len(SOURCES),'output':str(OUT),'row_counts':[33,176,176,2]},indent=2))

if __name__=='__main__':main()
