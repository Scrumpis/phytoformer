"""Native-container evidence only: no candidate trainer/evaluator imports or launch.
Checks the old pinned package bytes, full random states, and extracted canonical
optimizer callsites. This script does not bypass or approve the launch gate.
"""
import ast, gc, importlib.metadata as md, json, sys, tempfile, types
from pathlib import Path
import numpy as np
import torch
from control import ROOT, BASE, COMPARATOR, package_file, sha, seed_all, construct_base, prohibit_learned_loads, initialization_proof, verify_data
from diagnostics import Recorder
from training_utils import AccumulationState, rescale_gradients
E=ROOT/'standalone_sif_evidence'

def equal(a,b):
    if torch.is_tensor(a): assert torch.equal(a,b)
    elif isinstance(a,dict):
        assert a.keys()==b.keys()
        for k in a:equal(a[k],b[k])
    elif isinstance(a,(list,tuple)):
        assert len(a)==len(b)
        for x,y in zip(a,b):equal(x,y)
    else:assert a==b,(a,b)

def semantics(device,partial):
    results=[]
    for source in ['baseline/finetune_enformer.py','trainer.py']:
        tree=ast.parse((ROOT/source).read_text())
        fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='perform_optimizer_update')
        loop=next(n for n in tree.body if isinstance(n,ast.For) and isinstance(n.target,ast.Name) and n.target.id=='epoch')
        condition='accumulation.has_gradients' if partial else 'accumulation.add(seq.shape[0])'
        branch=next(n for n in ast.walk(loop) if isinstance(n,ast.If) and ast.unparse(n.test)==condition)
        torch.manual_seed(42)
        model=torch.nn.Sequential(torch.nn.Linear(4,8),torch.nn.Softplus(),torch.nn.Linear(8,3),torch.nn.Softplus()).to(device)
        optimizer=torch.optim.Adam(model.parameters(),lr=2e-4)
        scaler=torch.amp.GradScaler(device)
        warmup=torch.optim.lr_scheduler.LambdaLR(optimizer,lambda s:min(1,s/625))
        plateau=torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer,mode='min',factor=.5,patience=2)
        with tempfile.TemporaryDirectory() as tmp:
            recorder=Recorder(Path(tmp),optimizer)
            ns=dict(torch=torch,model=model,optimizer=optimizer,scaler=scaler,recorder=recorder,global_step=0,warmup=warmup,args=types.SimpleNamespace(warmup_steps=625),epoch=0,rescale_gradients=rescale_gradients,seq=torch.zeros(1))
            exec(compile(ast.Module(body=[fn],type_ignores=[]),'extracted_update','exec'),ns)
            code=compile(ast.Module(body=[branch],type_ignores=[]),'extracted_boundary','exec')
            rates=[];steps=6 if device=='cuda' else 627
            for step in range(steps):
                with torch.autocast(device, dtype=torch.float16,enabled=device=='cuda'):
                    prediction=model(torch.ones(2,4,device=device))
                    loss=torch.nn.functional.poisson_nll_loss(prediction,torch.ones_like(prediction),log_input=False,full=True)/8
                scaler.scale(loss).backward()
                if step in ([1] if device=='cuda' else [0,623,624,626]):
                    next(model.parameters()).grad.fill_(float('inf'))
                accumulation=AccumulationState(8)
                for _ in range(5 if partial else 7):accumulation.add(1)
                ns['accumulation']=accumulation;exec(code,ns)
                assert ns['global_step']==step+1
                assert warmup.last_epoch==min(step+1,625)
                rates.append(optimizer.param_groups[0]['lr'])
            for val in [2.,3.,3.,3.]:plateau.step(val)
            state=dict(model=model.state_dict(),optimizer=optimizer.state_dict(),scaler=scaler.state_dict(),warmup=warmup.state_dict(),plateau=plateau.state_dict())
            file=Path(tmp)/'synthetic_resume.pt';torch.save(state,file);equal(state,torch.load(file,weights_only=True))
            if device=='cuda':
                # Softplus is promoted to FP32 by CUDA autocast; verify the
                # linear operation uses BF16, not the final rate's dtype.
                with torch.no_grad(),torch.autocast('cuda',dtype=torch.bfloat16):
                    linear=model[0](torch.ones(2,4,device=device))
                    v=model(torch.ones(2,4,device=device))
                assert linear.dtype==torch.bfloat16 and torch.isfinite(v).all()
                assert v.float().cpu().numpy().dtype==np.float32
            results.append((rates,state))
            if source=='trainer.py':counts=recorder.counts.copy()
    equal(results[0],results[1]);assert counts['attempted']==steps
    assert counts['suppressed']==(1 if device=='cuda' else 4)
    return dict(device=device,partial=partial,exact_parameters_adam_scaler_lr_resume=True,counts=counts,bf16_forward_float32_storage=device=='cuda')

def main():
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--phase',choices=['construction','semantics'],required=True);args=ap.parse_args()
    torch.set_num_threads(2)
    if args.phase=='construction':
        old=json.loads((E/'source_lock_before.json').read_text());hashes={}
        for name,h in old.items():
            if '/site-packages/' in name:
                rel=name.split('/site-packages/',1)[1];p=package_file(rel);assert sha(p)==h,rel;hashes[str(p)]=h
        lock=json.loads((E/'environment_lock_before.json').read_text())
        for name,v in lock['packages'].items():assert md.version(name)==v
        data=verify_data();(E/'native_dataset.json').write_text(json.dumps(data,indent=2))
        assert sha(COMPARATOR['checkpoint'])==COMPARATOR['checkpoint_sha256']
        checkpoint=torch.load(COMPARATOR['checkpoint'],map_location='cpu',weights_only=True,mmap=True)
        shapes={k:tuple(v.shape) for k,v in checkpoint.items()};del checkpoint
        proofs=[]
        for seed in [42,42,43]:
            seed_all(seed)
            with prohibit_learned_loads():
                from enformer_pytorch.finetune import HeadAdapterWrapper
                model=HeadAdapterWrapper(enformer=construct_base('random',str(BASE)),num_tracks=176,post_transformer_embed=False,output_activation=torch.nn.Softplus())
                assert {k:tuple(v.shape) for k,v in model.state_dict().items()}==shapes
                proof=initialization_proof(model,'random',seed);proofs.append(proof)
                print(seed,proof['initial_model_state_sha256'],flush=True);del model
            gc.collect()
        oldproof=json.loads((ROOT/'preflight_attempted_boundary/results.json').read_text())['proofs']
        for p,q in zip(proofs,oldproof):assert p['initial_model_state_sha256']==q['initial_model_state_sha256']
        result=dict(status='PASS',python=sys.version,executable=sys.executable,packages={d.metadata['Name']:d.version for d in md.distributions()},torch_runtime=torch.__version__,cuda=torch.version.cuda,cudnn=torch.backends.cudnn.version(),package_hashes=hashes,proofs=proofs,exact_prior_host_state_hashes=True)
    else:
        result=dict(status='PASS',tests=[semantics('cpu',p) for p in [False,True]],gpu=[])
        if torch.cuda.is_available():
            result['gpu']=[semantics('cuda',False)];result['gpu_name']=torch.cuda.get_device_name(0)
        else:result['gpu_skipped']='No visible GPU'
    (E/(args.phase+'.json')).write_text(json.dumps(result,indent=2));print('PASS',args.phase,flush=True)
if __name__=='__main__':main()
