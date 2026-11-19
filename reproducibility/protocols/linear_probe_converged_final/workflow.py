#!/usr/bin/env python3
"""Shared-cache final 21-probe workflow for the frozen 120k protocol."""

import argparse, csv, glob, hashlib, json, math, os, random, shutil, subprocess, time
from pathlib import Path
import numpy as np

REPO=Path(__file__).resolve().parents[3]
DATA=Path('/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap')
STUDY=Path('/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/linear_probe_optimization_study/tair10_targets_8_rep1/seed42')
OUTPUT_DEFAULT=Path('/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/linear_probe_converged_final')
BASE=Path('/mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/affe5713ae9017460706a44108289b13c5fee16c')
DATASET_ID='dataset_403c3e65774b1253'; SEED=42; LR=1e-3; MAX_STEPS=120000
VAL_INTERVAL=500; RESUME_INTERVAL=5000; BATCH=2; WD=1e-4; CLIP=1.0
SUBSETS=[f'tair10_targets_{n}_rep{r}' for n in (1,2,4,8,16,32,64) for r in (1,2,3)]
SATURATION_SHA='e3301cc663250c6d75c234e30d87ce5c74732cf3853207153bef13337fb8e128'; STUDY_CACHE_MANIFEST_SHA='ca5ae5baaca949dcb5ab07375391c69a5e647dc908c359168a640ff47d400e60'
BASE_SHA='99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c'

def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(8<<20),b''): h.update(b)
 return h.hexdigest()
def canonical_hash(value):
 return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def fsync_file_and_replace(temporary,destination):
 with Path(temporary).open('rb') as f: os.fsync(f.fileno())
 os.replace(temporary,destination)
 try:
  descriptor=os.open(str(Path(destination).parent),os.O_RDONLY); os.fsync(descriptor); os.close(descriptor)
 except OSError: pass
def atomic_json(p,x):
 q=Path(str(p)+f'.tmp.{os.getpid()}')
 with q.open('w') as f: f.write(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n'); f.flush(); os.fsync(f.fileno())
 fsync_file_and_replace(q,p)
def atomic_torch(p,x,torch):
 q=Path(str(p)+f'.tmp.{os.getpid()}'); torch.save(x,q); fsync_file_and_replace(q,p)
def write_tsv(p,rows):
 q=Path(str(p)+f'.tmp.{os.getpid()}')
 with q.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t',lineterminator='\n'); w.writeheader(); w.writerows(rows)
 fsync_file_and_replace(q,p)
def verify_sha_manifest(root,p):
 for line in Path(p).read_text().splitlines():
  digest,relative=line.split('  ',1); q=Path(root)/relative
  if not q.is_file() or sha(q)!=digest: raise ValueError(f'hash-manifest mismatch: {q}')
def read_targets(p):
 with Path(p).open(newline='') as f: return list(csv.DictReader(f,delimiter='\t'))
def subset_info(name):
 p=REPO/'reproducibility/protocols/subset_finetune_frozen_preprocessing/subsets'/f'{name}.txt'; rows=read_targets(p)
 parent=read_targets(DATA/'targets.txt'); by={r['identifier']:i for i,r in enumerate(parent)}
 idx=[by[r['identifier']] for r in rows]; assays=[r['description'].split(':',1)[0].upper() for r in rows]
 expected=int(name.split('_')[2]); assert len(idx)==2*expected and assays.count('ATAC')==expected and assays.count('CHIP')==expected
 return p,rows,idx,assays
def protocol_contract():
 return {'record_type':'frozen_global_linear_probe_protocol','dataset_id':DATASET_ID,'seed':SEED,'learning_rate':LR,'maximum_steps':MAX_STEPS,'validation_interval':VAL_INTERVAL,'resume_interval':RESUME_INTERVAL,'architecture':'Linear(3072,T)+Softplus','optimizer':'AdamW','weight_decay':WD,'batch_size':BATCH,'gradient_accumulation':1,'gradient_clip_norm':CLIP,'precision':'FP32','scheduler':None,'loss':'PoissonNLL(log_input=False,full=True,eps=1e-8,mean)','training_reverse_complement':True,'reverse_complement_target_bin_reversal':True,'shuffle':'seeded bounded buffer 128','selection':'minimum finite validation Poisson NLL','saturation_decision_sha256':SATURATION_SHA,'base_revision':'affe5713ae9017460706a44108289b13c5fee16c','base_weights_sha256':BASE_SHA,'source_feature_cache_manifest_sha256':STUDY_CACHE_MANIFEST_SHA,'workflow_sha256':sha(Path(__file__)),'wrapper_sha256':sha(Path(__file__).with_name('run_final_grid.sh')),'test_policy':'not used until protocol frozen and all heads validation-selected'}
def scientific_contract():
 value=protocol_contract().copy(); value.pop('workflow_sha256'); value.pop('wrapper_sha256'); return value
def validate_root_contract(root):
 existing=json.loads((root/'protocol_contract.json').read_text())
 observed={k:v for k,v in existing.items() if k not in ('workflow_sha256','wrapper_sha256')}
 if observed!=scientific_contract(): raise ValueError('existing root scientific protocol mismatch')
def load_study():
 import importlib.util
 p=REPO/'reproducibility/protocols/linear_probe_optimization_study/study.py'; s=importlib.util.spec_from_file_location('study',p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def preflight(args):
 import torch
 if args.output.resolve()!=OUTPUT_DEFAULT: raise ValueError('unexpected final output root')
 if os.environ.get('CUBLAS_WORKSPACE_CONFIG')!=':4096:8': raise ValueError('CUBLAS_WORKSPACE_CONFIG=:4096:8 required before Python')
 dm=json.loads((REPO/'reproducibility/protocols/subset_finetune_frozen_preprocessing/dataset_manifest.json').read_text()); assert dm['dataset_id']==DATASET_ID
 sat=STUDY/'validation_pearson_saturation_120k'; assert sha(sat/'SHA256SUMS')==SATURATION_SHA
 verify_sha_manifest(sat,sat/'SHA256SUMS')
 decision=json.loads((sat/'decision.json').read_text()); assert decision['practical_pearson_saturation'] and not decision['formal_nll_convergence'] and not decision['test_used']
 cm=STUDY/'feature_cache/cache_manifest.json'; assert sha(cm)==STUDY_CACHE_MANIFEST_SHA
 cache=json.loads(cm.read_text()); assert cache['contract']['dataset_id']==DATASET_ID and cache['contract']['test_split_policy'].startswith('not resolved')
 for item in cache['files']:
  if sha(STUDY/'feature_cache'/item['name'])!=item['sha256']: raise ValueError('source feature cache hash mismatch')
 assert sha(BASE/'pytorch_model.bin')==BASE_SHA
 for name in SUBSETS: subset_info(name)
 if args.output.resolve() in (STUDY.resolve(), Path('/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/subset_frozen_preprocessing_linear_probes')): raise ValueError('unsafe output overlap')
 if args.output.exists():
  cp=args.output/'protocol_contract.json'
  if not cp.is_file(): raise FileExistsError('existing final root lacks frozen protocol contract')
  validate_root_contract(args.output)
  cache_state,cache_reason=shared_cache_status(args.output/'shared_cache')
  print('SHARED CACHE STATE',cache_state,cache_reason)
  for name in SUBSETS:
   tracks=len(subset_info(name)[2]); state=classify_run(args.output/'runs'/name/'seed42',name,tracks,torch)
   print('TRAIN STATE',name,state['category'],state['reason'],f"step={state.get('step','')}".rstrip('='))
 print('PREFLIGHT PASS: protocol frozen by validation only; 21 subsets; archived outputs protected')
 return cache
def configure(torch):
 torch.manual_seed(SEED); np.random.seed(SEED); random.seed(SEED); torch.cuda.manual_seed_all(SEED)
 torch.backends.cuda.matmul.allow_tf32=True; torch.backends.cudnn.allow_tf32=True; torch.backends.cudnn.deterministic=True; torch.backends.cudnn.benchmark=False; torch.use_deterministic_algorithms(True)
def shared_cache_status(out):
 manifest=out/'manifest.json'
 if not out.exists(): return 'ABSENT','shared-cache directory absent'
 if not manifest.is_file(): return 'UNSAFE','shared-cache manifest absent'
 try:
  value=json.loads(manifest.read_text())
  if value.get('dataset_id')!=DATASET_ID or value.get('source_manifest_sha256')!=STUDY_CACHE_MANIFEST_SHA: return 'UNSAFE','shared-cache provenance mismatch'
  for item in value.get('files',[]):
   if not (out/item['name']).is_file() or sha(out/item['name'])!=item['sha256']: return 'UNSAFE',f"shared-cache file mismatch: {item.get('name')}"
  return 'COMPLETE','manifest and file hashes verified'
 except Exception as error: return 'UNSAFE',f'invalid shared-cache manifest: {error}'
def quarantine_path(source,destination,reason):
 destination.parent.mkdir(parents=True,exist_ok=True); os.replace(source,destination); atomic_json(destination/'quarantine_reason.json',{'source_path':str(source),'destination_path':str(destination),'reason':reason,'time_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())}); print('QUARANTINED',destination,flush=True)
def generate_cache(args,study_cache):
 import torch
 from torch import nn
 from torch.amp import autocast
 from enformer_pytorch import from_pretrained
 from enformer_pytorch.finetune import HeadAdapterWrapper
 out=args.output/'shared_cache'; manifest=out/'manifest.json'
 status,reason=shared_cache_status(out)
 if status=='COMPLETE': print('SHARED CACHE VERIFIED/SKIPPED'); return json.loads(manifest.read_text())
 if status=='UNSAFE':
  destination=args.output/'failed_attempts/shared_cache'/f'incomplete_{time.strftime("%Y%m%dT%H%M%SZ",time.gmtime())}_{os.getpid()}'; quarantine_path(out,destination,reason); print('SHARED CACHE RESTARTED',flush=True)
 out.mkdir(parents=True); configure(torch); study=load_study()
 parent=list(range(176)); files=[]; ranges={}
 specs=[('train',sorted(Path(x) for x in glob.glob(str(DATA/'tfrecords/train-*.tfr'))),473),('valid',sorted(Path(x) for x in glob.glob(str(DATA/'tfrecords/valid-*.tfr'))),46)]
 for split,paths,count in specs:
  arr=np.lib.format.open_memmap(out/f'{split}_targets.npy.tmp',mode='w+',dtype=np.float32,shape=(count,896,176)); cursor=0; active=None; start=0; rr=[]
  for shard,_seq,target in study.decode_records(paths,parent):
   arr[cursor]=target
   if active is None: active,start=shard,cursor
   elif shard!=active: rr.append([active,start,cursor]); active,start=shard,cursor
   cursor+=1
  if active is not None: rr.append([active,start,cursor])
  assert cursor==count; arr.flush(); del arr; os.replace(out/f'{split}_targets.npy.tmp',out/f'{split}_targets.npy'); ranges[split]=rr
 # Scientific alignment gate: the representative channels equal the immutable study targets bit-for-bit.
 rep=json.loads((STUDY/'feature_cache/cache_manifest.json').read_text())['contract']['parent_indices_zero_based']
 for split in ('train','valid'):
  full=np.load(out/f'{split}_targets.npy',mmap_mode='r'); old=np.load(STUDY/'feature_cache'/f'{split}_targets.npy',mmap_mode='r'); assert np.array_equal(full[:,:,rep],old)
 if not torch.cuda.is_available(): raise RuntimeError('CUDA required for one-time test feature cache')
 model=HeadAdapterWrapper(enformer=from_pretrained(str(BASE),local_files_only=True),num_tracks=176,post_transformer_embed=False,output_activation=nn.Softplus()).cuda().eval()
 captured=[]
 def hook(_m,inputs): captured.append(inputs[0].detach().float().cpu())
 handle=model.to_tracks[0].register_forward_pre_hook(hook)
 test_paths=sorted(Path(x) for x in glob.glob(str(DATA/'tfrecords/test-*.tfr'))); assert len(test_paths)==1
 f=np.lib.format.open_memmap(out/'test_forward.npy.tmp',mode='w+',dtype=np.float32,shape=(46,896,3072)); r=np.lib.format.open_memmap(out/'test_reverse_complement.npy.tmp',mode='w+',dtype=np.float32,shape=(46,896,3072)); y=np.lib.format.open_memmap(out/'test_targets.npy.tmp',mode='w+',dtype=np.float32,shape=(46,896,176)); cursor=0; batch=[]
 with torch.inference_mode(), autocast('cuda',dtype=torch.bfloat16):
  for rec in study.decode_records(test_paths,parent):
   batch.append(rec)
   if len(batch)==BATCH:
    seq=torch.stack([x[1] for x in batch]).cuda(); captured.clear(); model(seq); ff=captured.pop().numpy(); captured.clear(); model(study.reverse_complement(seq)); rr=captured.pop().numpy(); n=len(batch); f[cursor:cursor+n]=ff; r[cursor:cursor+n]=rr; y[cursor:cursor+n]=np.stack([x[2] for x in batch]); cursor+=n; batch=[]
 assert cursor==46; handle.remove()
 for name,a in [('test_forward.npy',f),('test_reverse_complement.npy',r),('test_targets.npy',y)]: a.flush(); del a; os.replace(out/(name+'.tmp'),out/name)
 for name in ('train_targets.npy','valid_targets.npy','test_forward.npy','test_reverse_complement.npy','test_targets.npy'): files.append({'name':name,'sha256':sha(out/name)})
 m={'record_type':'shared_frozen_feature_and_full_target_cache','dataset_id':DATASET_ID,'source_train_valid_feature_cache':str(STUDY/'feature_cache'),'source_manifest_sha256':STUDY_CACHE_MANIFEST_SHA,'test_feature_extraction':'canonical pre-linear tensor under CUDA BF16 autocast; stored losslessly as float32 values','test_examples':46,'test_used_after_protocol_frozen':True,'shard_ranges':ranges,'files':files}; atomic_json(manifest,m); print('SHARED CACHE COMPLETE'); return m
def validation(head,x,y,idx,torch):
 import torch.nn.functional as F
 total=0.; count=0; head.eval()
 with torch.inference_mode():
  for s in range(0,len(x),BATCH):
   xx=torch.from_numpy(np.array(x[s:s+BATCH],copy=True)).cuda(); yy=torch.from_numpy(np.array(y[s:s+BATCH,:,idx],copy=True)).cuda(); loss=F.poisson_nll_loss(head(xx),yy,log_input=False,full=True,eps=1e-8,reduction='none'); total+=loss.double().sum().item(); count+=loss.numel()
 return total/count
def clone_state_dict(state):
 return {key:value.detach().cpu().clone() for key,value in state.items()}
def capture_rng(torch,augmentation):
 return {'python':random.getstate(),'numpy':np.random.get_state(),'torch_cpu':torch.get_rng_state(),'torch_cuda':torch.cuda.get_rng_state_all(),'augmentation':augmentation.get_state()}
def restore_rng(torch,augmentation,state):
 random.setstate(state['python']); np.random.set_state(state['numpy']); torch.set_rng_state(state['torch_cpu']); torch.cuda.set_rng_state_all(state['torch_cuda']); augmentation.set_state(state['augmentation'])
def completion_status(run,name,tracks):
 done=run/'training_completion.json'
 if not done.exists(): return False,'completion manifest absent'
 try:
  record=json.loads(done.read_text()); required={'subset':name,'dataset_id':DATASET_ID,'tracks':tracks,'lr':LR,'maximum_steps':MAX_STEPS,'test_used':False}
  if any(record.get(k)!=v for k,v in required.items()): return False,'completion scientific fields mismatch'
  best=run/'best_head.pt'; trajectory=run/'validation_trajectory.tsv'
  if not best.is_file() or not trajectory.is_file(): return False,'completion files missing'
  if sha(best)!=record.get('best_head_sha256'): return False,'completed best-head hash mismatch'
  with trajectory.open(newline='') as f: rows=list(csv.DictReader(f,delimiter='\t'))
  expected=list(range(0,MAX_STEPS+1,VAL_INTERVAL)); steps=[int(x['optimizer_step']) for x in rows]
  if steps!=expected: return False,'completed validation trajectory is incomplete'
  values=[float(x['validation_poisson_nll']) for x in rows]
  if not all(math.isfinite(x) for x in values): return False,'completed validation trajectory is nonfinite'
  position=min(range(len(values)),key=values.__getitem__)
  if expected[position]!=record.get('best_step') or not math.isclose(values[position],record.get('best_validation_nll'),rel_tol=0,abs_tol=1e-12): return False,'completed validation selection mismatch'
  if 'files' in record:
   for item in record['files']:
    if sha(run/item['name'])!=item['sha256']: return False,'completed file-manifest mismatch'
  return True,'strict completion manifest and hashes verified'
 except Exception as error: return False,f'invalid completion manifest: {error}'
def validate_resume_state(state,path,name,tracks):
 required={'step','head','optimizer','epoch','cursor','ema','best','best_step','trace'}
 if not required.issubset(state): raise ValueError(f'{path.name}: missing resume fields')
 step=int(state['step'])
 if step!=int(path.stem.rsplit('_',1)[1]) or step%RESUME_INTERVAL or not 0<step<=MAX_STEPS: raise ValueError(f'{path.name}: step identity mismatch')
 if not math.isfinite(float(state['best'])) or not 0<=int(state['best_step'])<=step: raise ValueError(f'{path.name}: invalid best metric/step')
 if not isinstance(state['optimizer'],dict) or 'state' not in state['optimizer'] or 'param_groups' not in state['optimizer']: raise ValueError(f'{path.name}: optimizer state missing')
 groups=state['optimizer']['param_groups']
 if len(groups)!=1 or groups[0].get('lr')!=LR or groups[0].get('weight_decay')!=WD: raise ValueError(f'{path.name}: optimizer settings mismatch')
 if not state['trace'] or int(state['trace'][-1]['optimizer_step'])!=step: raise ValueError(f'{path.name}: trajectory does not end at resume step')
 if state.get('schema')==2:
  if state.get('subset')!=name or state.get('tracks')!=tracks or state.get('scientific_contract_sha256')!=canonical_hash(scientific_contract()): raise ValueError(f'{path.name}: resume provenance mismatch')
  if 'best_head_state' not in state or 'rng' not in state: raise ValueError(f'{path.name}: self-contained recovery fields missing')
 return step
def load_resume_candidate(run,name,tracks,torch):
 diagnostics=[]; external=run/'best_head.pt'; external_sha=sha(external) if external.is_file() else None
 for path in sorted(run.glob('resume_step_*.pt'),reverse=True):
  try:
   state=torch.load(path,map_location='cpu',weights_only=False); validate_resume_state(state,path,name,tracks)
   if state.get('schema')==2:
    sidecar=path.with_suffix('.json')
    if not sidecar.is_file(): raise ValueError(f'{path.name}: committed sidecar absent')
    metadata=json.loads(sidecar.read_text())
    if metadata.get('checkpoint_sha256')!=sha(path) or metadata.get('step')!=state['step'] or metadata.get('scientific_contract_sha256')!=state['scientific_contract_sha256']: raise ValueError(f'{path.name}: sidecar/hash mismatch')
    state['_best_head_state']=state['best_head_state']; state['_recovery']='self-contained v2 resume'; return state,diagnostics
   # Legacy recovery: external best matches, or current head is itself the best.
   if external_sha and external_sha==state.get('best_sha'):
    state['_best_head_state']=torch.load(external,map_location='cpu',weights_only=True); state['_recovery']='legacy resume with matching external best head'; return state,diagnostics
   if int(state['best_step'])==int(state['step']):
    state['_best_head_state']=clone_state_dict(state['head']); state['_recovery']='legacy resume whose current head is the validation best'; return state,diagnostics
   diagnostics.append(f'{path.name}: legacy best head unavailable (stored {state.get("best_sha")}, external {external_sha})')
  except Exception as error: diagnostics.append(f'{path.name}: {error}')
 return None,diagnostics
def classify_run(run,name,tracks,torch):
 if not run.exists(): return {'category':'ABSENT','reason':'run directory absent'}
 complete,reason=completion_status(run,name,tracks)
 if complete: return {'category':'COMPLETE','reason':reason}
 state,diagnostics=load_resume_candidate(run,name,tracks,torch)
 if state is not None: return {'category':'RESUMABLE','reason':state['_recovery'],'step':int(state['step']),'state':state,'diagnostics':diagnostics}
 return {'category':'UNSAFE','reason':reason,'diagnostics':diagnostics}
def quarantine_run(args,run,name,reason):
 destination=args.output/'failed_attempts'/name/(f'seed42.incomplete_{time.strftime("%Y%m%dT%H%M%SZ",time.gmtime())}_{os.getpid()}')
 quarantine_path(run,destination,reason); return destination
def preserve_uncommitted_best(run,expected_sha=None):
 source=run/'best_head.pt'
 if not source.is_file(): return None
 digest=sha(source); destination=run/'recovery_provenance'/f'uncommitted_best_head_{digest}.pt'
 if expected_sha is not None and digest==expected_sha: return None
 if not destination.exists():
  destination.parent.mkdir(parents=True,exist_ok=True); temporary=Path(str(destination)+f'.tmp.{os.getpid()}'); shutil.copyfile(source,temporary); fsync_file_and_replace(temporary,destination); atomic_json(destination.with_suffix('.json'),{'record_type':'preserved_uncommitted_external_best_head','source_path':str(source),'sha256':digest,'reason':'external mutable best_head differed from selected self-contained/legacy resume state; preserved before deterministic replay'})
 print('PRESERVED UNCOMMITTED BEST',destination,flush=True); return destination
def save_resume(run,step,head,opt,augmentation,epoch,cursor,ema,best,best_step,best_state,trace,name,tracks,torch):
 path=run/f'resume_step_{step:06d}.pt'; state={'schema':2,'record_type':'self_contained_linear_probe_resume','subset':name,'tracks':tracks,'scientific_contract_sha256':canonical_hash(scientific_contract()),'step':step,'head':clone_state_dict(head.state_dict()),'optimizer':opt.state_dict(),'rng':capture_rng(torch,augmentation),'epoch':epoch,'cursor':cursor,'ema':ema,'best':best,'best_step':best_step,'best_head_sha256':sha(run/'best_head.pt'),'best_head_state':clone_state_dict(best_state),'trace':trace}
 atomic_torch(path,state,torch); atomic_json(path.with_suffix('.json'),{'schema':2,'record_type':'committed_linear_probe_resume','subset':name,'step':step,'checkpoint':path.name,'checkpoint_sha256':sha(path),'scientific_contract_sha256':state['scientific_contract_sha256'],'best_validation_nll':best,'best_step':best_step})
def train_one(args,name,study_cache):
 import torch
 from torch import nn
 import torch.nn.functional as F
 p,rows_meta,idx,assays=subset_info(name); run=args.output/'runs'/name/'seed42'; done=run/'training_completion.json'; k=len(idx)
 classification=classify_run(run,name,k,torch)
 if classification['category']=='COMPLETE': print('TRAIN VERIFIED/SKIPPED',name); return
 if classification['category']=='UNSAFE':
  print('TRAIN PARTIAL/UNSAFE',name,classification['reason'],*classification.get('diagnostics',[]),sep=' | ',flush=True); quarantine_run(args,run,name,classification['reason']+'; '+'; '.join(classification.get('diagnostics',[]))); classification={'category':'ABSENT','reason':'unsafe attempt quarantined'}; print('TRAIN RESTARTED',name,flush=True)
 run.mkdir(parents=True,exist_ok=True); configure(torch); t=3072; head=nn.Sequential(nn.Linear(t,k),nn.Softplus()).cuda().float(); opt=torch.optim.AdamW(head.parameters(),lr=LR,weight_decay=WD); aug=torch.Generator().manual_seed(SEED)
 xf=np.load(STUDY/'feature_cache/train_forward.npy',mmap_mode='r'); xr=np.load(STUDY/'feature_cache/train_reverse_complement.npy',mmap_mode='r'); yf=np.load(args.output/'shared_cache/train_targets.npy',mmap_mode='r'); vf=np.load(STUDY/'feature_cache/valid_forward.npy',mmap_mode='r'); vy=np.load(args.output/'shared_cache/valid_targets.npy',mmap_mode='r'); ranges=study_cache['shard_ranges']['train']; study=load_study()
 if classification['category']=='RESUMABLE':
  for diagnostic in classification.get('diagnostics',[]): print('TRAIN RESUME CANDIDATE REJECTED',name,diagnostic,flush=True)
  st=classification['state']; head.load_state_dict(st['head']); opt.load_state_dict(st['optimizer']); epoch,cursor,start=st['epoch'],st['cursor'],st['step']; best,best_step,trace,ema=st['best'],st['best_step'],st['trace'],st['ema']; best_state=clone_state_dict(st['_best_head_state'])
  if st.get('schema')==2: restore_rng(torch,aug,st['rng'])
  else: aug.set_state(st['augmentation'])
  preserve_uncommitted_best(run,st.get('best_head_sha256') or st.get('best_sha')); atomic_torch(run/'best_head.pt',best_state,torch); print('TRAIN RESUME',name,f'step={start}',classification['reason'],flush=True)
 else:
  epoch=cursor=start=0; best=validation(head,vf,vy,idx,torch); best_step=0; trace=[{'optimizer_step':0,'validation_poisson_nll':best,'train_loss_ema':''}]; best_state=clone_state_dict(head.state_dict()); atomic_torch(run/'best_head.pt',best_state,torch); ema=None; print('TRAIN FRESH',name,flush=True)
 begun=time.monotonic()
 for step in range(start+1,MAX_STEPS+1):
  order=study.shuffled_epoch_indices(ranges,epoch,SEED)
  if cursor>=len(order): epoch+=1; cursor=0; order=study.shuffled_epoch_indices(ranges,epoch,SEED)
  bi=order[cursor:cursor+BATCH]; cursor+=len(bi); mask=torch.rand(len(bi),generator=aug)<.5; a=torch.from_numpy(np.array(xf[bi],copy=True)).cuda(); b=torch.from_numpy(np.array(xr[bi],copy=True)).cuda(); yy=torch.from_numpy(np.array(yf[bi][:,:,idx],copy=True)).cuda(); m=mask.cuda(); xx=torch.where(m[:,None,None],b,a); yy=torch.where(m[:,None,None],yy.flip(1),yy); opt.zero_grad(set_to_none=True); loss=F.poisson_nll_loss(head(xx),yy,log_input=False,full=True,eps=1e-8,reduction='mean');
  if not torch.isfinite(loss): raise FloatingPointError(name)
  loss.backward(); torch.nn.utils.clip_grad_norm_(head.parameters(),CLIP,error_if_nonfinite=True); opt.step(); lv=float(loss.detach()); ema=lv if ema is None else .98*ema+.02*lv
  if step%VAL_INTERVAL==0:
   v=validation(head,vf,vy,idx,torch)
   if not math.isfinite(v): raise FloatingPointError(f'nonfinite validation loss: {name} step {step}')
   if v<best: best,best_step=v,step; best_state=clone_state_dict(head.state_dict()); atomic_torch(run/'best_head.pt',best_state,torch)
   trace.append({'optimizer_step':step,'validation_poisson_nll':v,'train_loss_ema':ema}); print(name,step,v,best,flush=True)
  if step%RESUME_INTERVAL==0:
   save_resume(run,step,head,opt,aug,epoch,cursor,ema,best,best_step,best_state,trace,name,k,torch)
 trajectory=run/'validation_trajectory.tsv'; write_tsv(trajectory,trace); record={'schema':2,'record_type':'completed_converged_linear_probe_training','subset':name,'dataset_id':DATASET_ID,'tracks':k,'lr':LR,'maximum_steps':MAX_STEPS,'best_validation_nll':best,'best_step':best_step,'best_head_sha256':sha(run/'best_head.pt'),'scientific_contract_sha256':canonical_hash(scientific_contract()),'wall_seconds':time.monotonic()-begun,'test_used':False}; record['files']=[{'name':'best_head.pt','sha256':record['best_head_sha256']},{'name':'validation_trajectory.tsv','sha256':sha(trajectory)}]; atomic_json(done,record); print('TRAIN COMPLETE',name,flush=True)
def correlations(pred,y):
 from scipy.stats import pearsonr,spearmanr
 p=pred.reshape(-1,pred.shape[-1]); t=y.reshape(-1,y.shape[-1]); return np.array([pearsonr(p[:,i],t[:,i]).statistic for i in range(p.shape[1])]),np.array([spearmanr(p[:,i],t[:,i]).statistic for i in range(p.shape[1])])
def evaluation_status(out):
 completion=out/'completion.json'
 if not out.exists(): return 'ABSENT','evaluation directory absent'
 if not completion.is_file(): return 'UNSAFE','evaluation completion manifest absent'
 try:
  value=json.loads(completion.read_text())
  for name,key in (('summary.json','summary_sha256'),('per_track_metrics.tsv','per_track_sha256')):
   if not (out/name).is_file() or sha(out/name)!=value.get(key): return 'UNSAFE',f'evaluation hash mismatch: {name}'
  return 'COMPLETE','evaluation completion and hashes verified'
 except Exception as error: return 'UNSAFE',f'invalid evaluation completion: {error}'
def evaluate_one(args,name):
 import torch
 from torch import nn
 from torch.amp import autocast
 p,meta,idx,assays=subset_info(name); run=args.output/'runs'/name/'seed42'; out=run/'evaluation'; status,reason=evaluation_status(out)
 if status=='COMPLETE': print('EVAL VERIFIED/SKIPPED',name); return
 if status=='UNSAFE': quarantine_path(out,run/'failed_evaluations'/f'incomplete_{time.strftime("%Y%m%dT%H%M%SZ",time.gmtime())}_{os.getpid()}',reason); print('EVAL RESTARTED',name,flush=True)
 out.mkdir(); configure(torch); head=nn.Sequential(nn.Linear(3072,len(idx)),nn.Softplus()).cuda(); head.load_state_dict(torch.load(run/'best_head.pt',map_location='cpu',weights_only=True),strict=True); head.eval(); f=np.load(args.output/'shared_cache/test_forward.npy',mmap_mode='r'); r=np.load(args.output/'shared_cache/test_reverse_complement.npy',mmap_mode='r'); full=np.load(args.output/'shared_cache/test_targets.npy',mmap_mode='r'); preds=[]
 with torch.inference_mode(),autocast('cuda',dtype=torch.bfloat16):
  for s in range(0,46,BATCH):
   a=torch.from_numpy(np.array(f[s:s+BATCH],copy=True)).cuda(); b=torch.from_numpy(np.array(r[s:s+BATCH],copy=True)).cuda(); preds.append(((head(a)+head(b).flip(1))/2).float().cpu().numpy())
 pred=np.concatenate(preds); y=np.array(full[:,:,idx],copy=True); pr,sr=correlations(pred,y); rows=[]
 for i,m in enumerate(meta): rows.append({'track_index':i,'identifier':m['identifier'],'assay':assays[i],'pearson_r':pr[i],'spearman_rho':sr[i]})
 poisson_sum=0.; poisson_count=0
 for s in range(0,46,BATCH):
  element=torch.nn.functional.poisson_nll_loss(torch.from_numpy(pred[s:s+BATCH]).cuda(),torch.from_numpy(y[s:s+BATCH]).cuda(),log_input=False,full=True,eps=1e-8,reduction='none'); poisson_sum+=element.double().sum().item(); poisson_count+=element.numel()
 nll=poisson_sum/poisson_count; groups={}
 for assay in ('ATAC','CHIP'):
  mask=np.array([x==assay for x in assays]); groups[assay]={'tracks':int(mask.sum()),'median_pearson':float(np.median(pr[mask])),'mean_pearson':float(np.mean(pr[mask]))}
 write_tsv(out/'per_track_metrics.tsv',rows); summary={'subset':name,'tracks':len(idx),'test_examples':46,'rc_tta':True,'evaluation_autocast':'bfloat16','metric_precision':'float32','mean_poisson_nll_full':nll,'median_pearson':float(np.median(pr)),'mean_pearson':float(np.mean(pr)),'median_spearman':float(np.median(sr)),'mean_spearman':float(np.mean(sr)),'assay_groups':groups,'test_used_only_after_protocol_frozen':True}; atomic_json(out/'summary.json',summary); atomic_json(out/'completion.json',{'summary_sha256':sha(out/'summary.json'),'per_track_sha256':sha(out/'per_track_metrics.tsv')})
def aggregate(args):
 if (args.output/'completion.json').exists():
  existing=json.loads((args.output/'completion.json').read_text()); curve=args.output/'linear_probe_curve.tsv'
  if existing.get('dataset_id')!=DATASET_ID or not curve.is_file() or sha(curve)!=existing.get('curve_sha256'): raise ValueError('completed final grid failed strict verification; refusing overwrite')
  print('FINAL GRID VERIFIED/SKIPPED'); return
 rows=[]
 for n in (1,2,4,8,16,32,64):
  vals=[]
  for r in (1,2,3):
   name=f'tair10_targets_{n}_rep{r}'; v=json.loads((args.output/'runs'/name/'seed42/evaluation/summary.json').read_text())['median_pearson']; vals.append(v)
  rows.append({'total_tracks':2*n,'rep1_median_pearson':vals[0],'rep2_median_pearson':vals[1],'rep3_median_pearson':vals[2],'replicate_mean':float(np.mean(vals)),'standard_error':float(np.std(vals,ddof=1)/np.sqrt(3))})
 write_tsv(args.output/'linear_probe_curve.tsv',rows); atomic_json(args.output/'completion.json',{'dataset_id':DATASET_ID,'global_protocol':{'lr':LR,'maximum_steps':MAX_STEPS,'validation_interval':VAL_INTERVAL,'selection':'minimum finite validation Poisson NLL','precision':'FP32','optimizer':'AdamW','weight_decay':WD,'batch_size':BATCH,'gradient_clip':CLIP,'shuffle':'deterministic bounded buffer 128','training_rc':True},'runs':21,'test_policy':'evaluated once only after validation selection under frozen global protocol','curve_sha256':sha(args.output/'linear_probe_curve.tsv')})
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('action',choices=('preflight','run')); ap.add_argument('--output',type=Path,default=OUTPUT_DEFAULT); a=ap.parse_args(); cache=preflight(a)
 if a.action=='preflight': return
 a.output.mkdir(exist_ok=True); atomic_json(a.output/'protocol_contract.json',protocol_contract()) if not (a.output/'protocol_contract.json').exists() else None
 if not (a.output/'provenance.json').exists(): atomic_json(a.output/'provenance.json',{'git_commit':subprocess.check_output(['git','-C',str(REPO),'rev-parse','HEAD'],text=True).strip(),'git_branch':subprocess.check_output(['git','-C',str(REPO),'branch','--show-current'],text=True).strip(),'workflow_sha256':sha(Path(__file__)),'wrapper_sha256':sha(Path(__file__).with_name('run_final_grid.sh')),'singularity_image':os.environ.get('PHYTOFORMER_SIF',''),'executed_command':os.environ.get('PHYTOFORMER_EXECUTED_COMMAND',''),'start_time_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())})
 recovery={'record_type':'linear_probe_grid_recovery_workflow','scientific_contract_sha256':canonical_hash(scientific_contract()),'workflow_sha256':sha(Path(__file__)),'wrapper_sha256':sha(Path(__file__).with_name('run_final_grid.sh')),'resume_schema':2,'periodic_steps':RESUME_INTERVAL}
 recovery_path=a.output/'recovery_workflow_contract.json'
 if recovery_path.exists() and json.loads(recovery_path.read_text())!=recovery: raise ValueError('existing recovery-workflow contract mismatch')
 if not recovery_path.exists(): atomic_json(recovery_path,recovery)
 generate_cache(a,cache)
 for name in SUBSETS: train_one(a,name,cache)
 for name in SUBSETS: evaluate_one(a,name)
 aggregate(a)
if __name__=='__main__': main()
