"""Read-only audit of frozen Figure 2 inputs; writes only new audit evidence."""
import csv, json, hashlib, statistics, math
from pathlib import Path
import numpy as np
from tfrecord.reader import tfrecord_loader
R=Path(__file__).resolve().parents[2]; O=Path(__file__).parent
C=json.loads((R/'revalidation/figure2_publication/CANONICAL_NATURE_PLANTS_FIG2.json').read_text())
F=Path(C['canonical_output_root']); E=Path(C['full_model']['evaluation']); D=Path(C['dataset_root'])
def rows(p):
 with Path(p).open() as f:return list(csv.DictReader(f,delimiter='\t'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(8<<20),b''):h.update(b)
 return h.hexdigest()
def write(name,obj):
 with (O/name).open('x') as f:json.dump(obj,f,indent=2)
def table(name,data):
 with (O/name).open('x',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]),delimiter='\t');w.writeheader();w.writerows(data)
def stats(x):return dict(n=len(x),mean=float(np.mean(x)),median=float(np.median(x)),min=float(min(x)),max=float(max(x)),sha256_float64_little_endian=hashlib.sha256(np.asarray(x,dtype='<f8').tobytes()).hexdigest())
a=rows(F/'source_data/fig2a_per_track_metrics.tsv');b=rows(E/'per_track_metrics.tsv')
x=np.array([float(t['pearson_r']) for t in a]);y=np.array([float(t['pearson_r']) for t in b])
assert len(a)==176 and np.isfinite(x).all() and [t['identifier'] for t in a]==[t['identifier'] for t in b]
A=dict(plotted=stats(x),canonical=stats(y),identical=bool(np.array_equal(x,y)),max_absolute_difference=float(np.max(abs(x-y))),differing_tracks=int(np.count_nonzero(x!=y)),files_byte_identical=(F/'source_data/fig2a_per_track_metrics.tsv').read_bytes()==(E/'per_track_metrics.tsv').read_bytes(),table_sha256=sha(E/'per_track_metrics.tsv'))
table('panel_a_176_row_comparison.tsv',[dict(index=t['index'],identifier=t['identifier'],plotted_pearson=x[i],canonical_pearson=y[i],difference=x[i]-y[i]) for i,t in enumerate(a)])
write('panel_a.json',A);print('PANEL A',json.dumps(A),flush=True)
assert A['identical'], 'STOP: panel A is not canonical'
# Recheck the frozen manifest's actual input files, including checkpoint.
m=json.loads((F/'figure2_source_manifest.json').read_text());checks=[]
for p,h in m['inputs'].items():
 actual=sha(p);assert actual==h,p;checks.append(dict(path=p,sha256=actual))
write('input_hashes.json',checks);print('Manifest input hashes PASS',len(checks),flush=True)
# Decode actual canonical and historical records without invoking model code.
def record(p):
 for i,t in enumerate(tfrecord_loader(str(p),None,{'sequence':'byte','target':'byte'},compression_type='gzip')):
  if i==5:return t
 raise AssertionError('record missing')
c=json.loads((R/'revalidation/figure2_publication/canonical_fig2c_20260831/fig2c_data_contract.json').read_text())
rec=record(D/'tfrecords/test-0.tfr');old=record(c['sequence_equivalence']['legacy_tfrecord_path'])
assert rec['sequence']==old['sequence'];assert hashlib.sha256(rec['sequence']).hexdigest()==c['test_example']['sequence_sha256']
truth=np.frombuffer(rec['target'],dtype=np.float16).astype(np.float32).reshape(896,176)
z=np.load(c['zero_shot']['prediction_tensor'],mmap_mode='r')
with np.load(E/'predictions_and_targets.npz') as f: pred=f['predictions'];targets=f['targets']
assert np.array_equal(truth,targets[5]);assert pred.shape==targets.shape==(46,896,176)
ct=rows(F/'source_data/fig2c_track_values.tsv');out=[]
for assay,t in c['selected_tracks'].items():
 arrays={}
 for signal,raw in [('truth',truth[:,t['plant_index']]),('prediction',pred[5,:,t['plant_index']]),('zero_shot',z[5,:,t['human_index']])]:
  rr=sorted([r for r in ct if r['assay']==assay and r['signal_type']==signal],key=lambda r:int(r['start']))
  ix=np.array([(int(r['start'])-14210432)//128 for r in rr]);v=np.array([float(r['score']) for r in rr]);assert len(v)==119
  assert all(int(r['end'])==int(r['start'])+127 for r in rr)
  assert np.array_equal(v,raw[ix]),(assay,signal,np.max(abs(v-raw[ix])))
  arrays[signal]=v
 for signal in ['zero_shot','prediction']:
  u=arrays[signal]-arrays[signal].mean();v=arrays['truth']-arrays['truth'].mean();r=float(np.dot(u,v)/np.sqrt(np.dot(u,u)*np.dot(v,v)))
  expected=C['panel_c']['tracks'][assay]['local_zero_shot_pearson_r' if signal=='zero_shot' else 'local_fine_tuned_pearson_r'];assert abs(r-expected)<1e-14
  out.append(dict(assay=assay,signal=signal,bins=119,pearson_r=r,display=f'{r:.2f}',source_values_exact=True))
table('panel_c_recomputed.tsv',out);print('PANEL C',json.dumps(out),flush=True)
# Every subset cell back to its own evaluator and exact selected manifest.
cell=rows(F/'source_data/fig2b_subset_cell_metrics.tsv');agg=rows(F/'source_data/fig2b_subset_aggregate_metrics.tsv');details=[]
for r in cell:
 ep=Path(r['evaluation_provenance']);s=json.loads((ep.parent/'summary.json').read_text());tr=rows(ep.parent/'per_track_metrics.tsv');sub=R/'revalidation/subset_finetune_frozen_preprocessing/subsets'/f"{r['subset']}.txt";sr=rows(sub)
 assert [t['identifier'] for t in tr]==[t['identifier'] for t in sr]
 assert len(tr)==int(r['subset_size']);assert abs(statistics.median(float(t['pearson_r']) for t in tr)-float(r['median_pearson']))<5e-8
 assert s['median_pearson']==float(r['median_pearson']) and s['test_examples']==46 and s['rc_tta']
 for t in sr:
  parent=next(q for q in a if q['identifier']==t['identifier'])
  for key in ['clip_soft','scale','sum_stat','description']:assert t[key]==parent[key]
 if r['model_type']=='finetuned':
  prov=json.loads(ep.read_text());assert prov['checkpoint_sha256']==r['checkpoint_sha256']
  assert prov['dataset']['test_files'][0]['sha256']==c['canonical_files']['tfrecords/test-0.tfr']['sha256']
  assert prov['dataset']['selected_targets']['sha256']==sha(sub)
  assert prov['numerical_precision']['evaluation_autocast_dtype']=='bfloat16'
  checkpoint=prov['checkpoint']
 else:
  training=json.loads((ep.parent.parent/'training_completion.json').read_text());assert training['dataset_id']==C['dataset_id']
  assert training['best_head_sha256']==r['checkpoint_sha256'] and training['test_used']==False
  checkpoint=str(ep.parent.parent/'best_head.pt');assert sha(checkpoint)==r['checkpoint_sha256']
  assert s['evaluation_autocast']=='bfloat16'
 details.append(dict(**r,subset_manifest=str(sub),subset_manifest_sha256=sha(sub),identifiers=','.join(t['identifier'] for t in sr),parent_indices=','.join(next(q['index'] for q in a if q['identifier']==t['identifier']) for t in sr),checkpoint=checkpoint,seed=42,matched_canonical_preprocessing=True))
for r in agg:
 v=[float(t['median_pearson']) for t in cell if t['model_type']==r['model_type'] and t['subset_size']==r['subset_size']];assert len(v)==3
 assert abs(statistics.mean(v)-float(r['mean_of_replicate_median_pearson']))<1e-15
 assert abs(statistics.stdev(v)/math.sqrt(3)-float(r['se_of_replicate_median_pearson']))<1e-15
cache=Path('/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/linear_probe_converged_final/shared_cache')
assert np.array_equal(np.load(cache/'test_targets.npy',mmap_mode='r'),targets)
table('panel_b_42_cell_trace.tsv',details);write('checks.json',dict(panel_a='PASS',panel_b_cells=42,panel_b_aggregates=14,panel_c='PASS',probe_test_targets_exactly_canonical=True,canonical_record_targets_exact=True,zero_shot_sequence_exact=True,no_model_inference=True))
print('PANEL B: 42 cells, 14 aggregates, canonical target cache PASS',flush=True)
