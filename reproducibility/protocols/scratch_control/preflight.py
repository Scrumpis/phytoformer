#!/usr/bin/env python3
"""CPU construction/identity preflight. No optimizer, forward pass, training or evaluation."""
import ast
import gc
import json
import os
from pathlib import Path
from unittest.mock import patch

os.environ['CUDA_VISIBLE_DEVICES']=''
os.environ['HF_HUB_OFFLINE']='1'
os.environ['TRANSFORMERS_OFFLINE']='1'

from control import (ROOT, BASE, COMPARATOR, construct_base, initialization_proof,
                     prohibit_learned_loads, require, seed_all, sha, verify_data,
                     verify_sources, write_json)


def main():
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'preflight_results')
    args=parser.parse_args()
    import torch
    verify_sources()
    output=args.output
    require(not output.exists(),'Refusing existing preflight evidence')
    output.mkdir()
    data=verify_data();write_json(output/'dataset_verification.json',data)
    require(sha(COMPARATOR['checkpoint'])==COMPARATOR['checkpoint_sha256'],'Comparator checkpoint identity')
    state=torch.load(COMPARATOR['checkpoint'],map_location='cpu',weights_only=True,mmap=True)
    shapes={k:tuple(v.shape) for k,v in state.items()};del state
    proofs=[]
    torch.set_num_threads(2)
    def forbidden(*args,**kwargs):raise AssertionError('Preflight attempted training or test evaluation')
    # This preflight never imports trainer/evaluator. Also trap accidental optimizer steps.
    with patch.object(torch.optim.Adam,'step',forbidden),patch.object(torch.optim.SGD,'step',forbidden):
        for seed in (42,42,43):
            seed_all(seed)
            with prohibit_learned_loads():
                from enformer_pytorch import Enformer
                from enformer_pytorch.finetune import HeadAdapterWrapper
                model=HeadAdapterWrapper(enformer=construct_base('random',str(BASE)),num_tracks=176,
                                          post_transformer_embed=False,output_activation=torch.nn.Softplus())
                require({k:tuple(v.shape) for k,v in model.state_dict().items()}==shapes,
                        'Architecture keys/shapes differ from canonical checkpoint')
                bn=[m for m in model.modules() if isinstance(m,torch.nn.BatchNorm1d)]
                require(bool(bn),'Expected BatchNorm modules')
                require(all(torch.all(m.running_mean==0) and torch.all(m.running_var==1) and
                            m.num_batches_tracked==0 for m in bn),'Fresh BatchNorm buffers')
                checks=0
                for attempt in [lambda:Enformer.from_pretrained(str(BASE)),
                                lambda:torch.load(BASE/'pytorch_model.bin'),
                                lambda:model.load_state_dict({}),
                                lambda:open(BASE/'pytorch_model.bin','rb')]:
                    try:attempt()
                    except RuntimeError as exc:
                        require('forbids' in str(exc),'Unexpected guard failure');checks+=1
                    else:raise AssertionError('Learned-load guard did not block access')
                proof=initialization_proof(model,'random',seed)
                proof.update(architecture_keys_shapes_match=True,fresh_batchnorm_buffers=True,
                             blocked_learned_load_attempts=checks)
                proofs.append(proof)
                print(f'CPU model seed {seed}: {proof["initial_model_state_sha256"]}',flush=True)
                del model
            gc.collect()
    require(proofs[0]['initial_model_state_sha256']==proofs[1]['initial_model_state_sha256'],'Seed42 nondeterminism')
    require(proofs[0]['initial_model_state_sha256']!=proofs[2]['initial_model_state_sha256'],'Seed did not alter state')
    for p in ROOT.glob('*.py'):ast.parse(p.read_text())
    import launch
    for candidate in ('A','B'):
        cmd=launch.training_command(candidate)
        require(not any('test-' in arg or 'evaluate' in arg for arg in cmd),'Training command includes evaluation')
    report=dict(status='PASS',proofs=proofs,seed42_reproducible=True,changed_seed_changes_hash=True,
        dataset_identity_pass=True,canonical_manifest_hash_pass=True,split_counts_pass=True,
        no_training_or_evaluation_triggered=True,optimizer_steps=0,forward_passes=0,
        checkpoints_written=0,comparator_checkpoint_sha256=COMPARATOR['checkpoint_sha256'],
        gpu_validation='not run; requires user allocation',constructor_device='cpu',
        source_lock_sha256=sha(ROOT/'source_lock.json'))
    write_json(output/'results.json',report)
    print('PASS: CPU initialization, learned-load guards, reproducibility, architecture, data and stage isolation')


if __name__=='__main__':main()
