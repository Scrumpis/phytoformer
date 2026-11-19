#!/usr/bin/env python3
"""Explicit train/select/evaluate stages. No stage implicitly trains or selects another."""
import argparse
import importlib.metadata
import json
import os
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

from control import (ROOT, REPO, DATA, BASE, PYTHON, COMPARATOR, choose_candidate,
                     require, sha, verify_data, verify_sources, write_json)


def configuration(candidate):
    return json.loads((ROOT/'configs'/f'candidate_{candidate}.json').read_text())


def run_dir(candidate):
    return ROOT/'runs'/configuration(candidate)['run_name']


def training_command(candidate):
    c = configuration(candidate)
    out = run_dir(candidate)
    cmd = [PYTHON,'-u',str(ROOT/'trainer.py'),'--run-dir',str(out),
           '--initialization',c['initialization'],'--learning-rate',str(c['learning_rate']),
           '--base_model',str(BASE),'--train_glob',str(DATA/'tfrecords/train-*.tfr'),
           '--valid_glob',str(DATA/'tfrecords/valid-*.tfr'),'--save_path',str(out/'best_model.pth')]
    for arg,key in [('num_tracks','tracks'),('seed','seed'),('batch_size','batch_size'),
                    ('accum_steps','accum_steps'),('epochs','max_epochs'),('patience','patience'),
                    ('min_delta','min_delta'),('warmup_steps','warmup_steps'),('jitter_bp','jitter_bp')]:
        cmd += ['--'+arg,str(c[key])]
    return cmd


def git(*args):
    return subprocess.check_output(['git','-C',str(REPO),*args],text=True)


def train(candidate):
    verify_sources()
    require(not run_dir(candidate).exists(),'Refusing existing run directory')
    # No model imports, CUDA execution, or optimizer construction before identity checks.
    data = verify_data()
    out = run_dir(candidate)
    out.mkdir(parents=True,exist_ok=False)
    c=configuration(candidate)
    write_json(out/'config.json',c)
    write_json(out/'dataset_verification.json',data)
    cmd=training_command(candidate)
    (out/'command.txt').write_text(shlex.join(cmd)+'\n')
    (out/'launcher_command.txt').write_text(shlex.join([sys.executable,*sys.argv])+'\n')
    (out/'git_commit.txt').write_text(git('rev-parse','HEAD'))
    (out/'git_status.txt').write_text(git('status','--short'))
    (out/'git_worktree.patch').write_text(git('diff','HEAD','--binary'))
    image=os.environ.get('APPTAINER_CONTAINER') or os.environ.get('SINGULARITY_CONTAINER')
    write_json(out/'environment.json',dict(python=sys.version,executable=sys.executable,
        container_image=image,container_image_sha256=sha(image) if image else None,
        packages={d.metadata['Name']:d.version for d in importlib.metadata.distributions()},
        cuda_visible_devices=os.environ.get('CUDA_VISIBLE_DEVICES'),slurm_job_id=os.environ.get('SLURM_JOB_ID'),
        inherited_environment={k:os.environ.get(k) for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','PYTHONHASHSEED']}))
    snapshot=out/'source_snapshot';snapshot.mkdir()
    for p in ROOT.glob('*.py'):
        shutil.copy2(p,snapshot/p.name)
    for name in ['source_lock.json','dataset_manifest.json','environment_lock.json']:
        shutil.copy2(ROOT/name,snapshot/name)
    shutil.copy2(DATA/'targets.txt',out/'targets.txt')
    shutil.copy2(DATA/'sequences.bed',out/'sequences.bed')
    write_json(out/'final_status.json',dict(status='running',candidate=candidate))
    env={**os.environ,'HF_HUB_OFFLINE':'1','TRANSFORMERS_OFFLINE':'1','PYTHONHASHSEED':'42'}
    start=time.time()
    print(f'Training {candidate}; log: {out / "training.log"}',flush=True)
    try:
        with (out/'training.log').open('x') as log:
            result=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,env=env,check=False)
        require(result.returncode == 0,f'Trainer failed with exit {result.returncode}; inspect training.log')
        require(json.loads((out/'final_status.json').read_text())['status']=='complete','Missing terminal training status')
        status=json.loads((out/'final_status.json').read_text())
        status['launcher_wall_clock_seconds']=time.time()-start
        write_json(out/'final_status.json',status)
    except BaseException as exc:
        write_json(out/'final_status.json',dict(status='failed',candidate=candidate,error=str(exc),
            wall_clock_seconds=time.time()-start,log=str(out/'training.log'),
            precision_fallback=False,prior_epoch_resume_state=str(out/'last_resume_state.pt')))
        raise
    finally:
        (out/'SHA256SUMS').write_text(''.join(f'{sha(p)}  {p.relative_to(out)}\n'
            for p in sorted(out.rglob('*')) if p.is_file() and p.name!='SHA256SUMS'))


def eligible_records():
    records=[]; proofs=[]
    for candidate in ('A','B'):
        out=run_dir(candidate)
        require(json.loads((out/'config.json').read_text()) == configuration(candidate),'Candidate config drift')
        status=json.loads((out/'final_status.json').read_text())
        require(status['status']=='complete','Both candidates must complete successfully before selection')
        require(status['reason'] in ('early_stopping','maximum_epochs'),'Unrecognized stopping reason')
        proof=json.loads((out/'initialization_proof.json').read_text())
        require(proof['initialization']=='random' and not proof['learned_pretrained_state_dict_loaded'], 'Initialization lineage mismatch')
        proofs.append(proof['initial_model_state_sha256'])
        history=json.loads((out/'validation_history.json').read_text())
        require(all(r['validation_batches']==23 for r in history),'Incomplete validation')
        matches=[r for r in history if r['epoch']==status['best_epoch']]
        require(len(matches)==1 and matches[0]['checkpoint_saved'] and
                matches[0]['validation_full_poisson_nll']==status['best_validation_nll'], 'Selected validation history mismatch')
        require(sha(out/'best_model.pth')==status['checkpoint_sha256'],'Candidate checkpoint changed')
        require(json.loads((out/'dataset_verification.json').read_text())['hashes']==
                json.loads((ROOT/'dataset_manifest.json').read_text())['files'],'Candidate dataset mismatch')
        records.append(dict(candidate=candidate,best_validation_nll=status['best_validation_nll'],
                            best_epoch=status['best_epoch'],checkpoint=str(out/'best_model.pth'),
                            checkpoint_sha256=status['checkpoint_sha256'],status_sha256=sha(out/'final_status.json'),
                            stopping_reason=status['reason'],budget_ceiling_reached=status['reason']=='maximum_epochs'))
    require(proofs[0]==proofs[1],'A and B did not start from identical state')
    return records


def selection_record():
    records=eligible_records()
    return dict(rule='lowest finite canonical-best-checkpoint validation full Poisson NLL; exact tie chooses A (2e-4)',
                candidates=records,selected=choose_candidate(records),test_used=False,
                dataset_id='dataset_403c3e65774b1253',comparison='pretrained seed42 versus scratch seed42')


def select():
    verify_sources()
    require(not (ROOT/'selection.json').exists(),'Refusing existing selection.json')
    write_json(ROOT/'selection.json',selection_record())
    print((ROOT/'selection.json').read_text())


def evaluation_command(record):
    s=record['selected']
    return [PYTHON,'-u',str(ROOT/'canonical_evaluator.py'),
            '--checkpoint',s['checkpoint'],'--checkpoint-sha256',s['checkpoint_sha256'],
            '--base-model-dir',str(BASE),'--base-model-sha256',
            '99b09d602e195d89c7d4debe144bb2f43907ba0d74006e97098e99d9171c439c',
            '--test-glob',str(DATA/'tfrecords/test-*.tfr'),'--statistics',str(DATA/'statistics.json'),
            '--sequences-bed',str(DATA/'sequences.bed'),'--targets',str(DATA/'targets.txt'),
            '--model-type','finetuned','--outdir',str(ROOT/'evaluation_selected'),
            '--repo-root',str(REPO),'--batch-size','2','--seed','42','--rc-tta',
            '--training-amp-mode','fp16','--model-selection-statement',
            f'Scratch random seed42 candidate {s["candidate"]}; selected between two LRs using validation only; '
            'canonical min_delta checkpoint rule; test excluded from all selection.']


def evaluate(selection):
    verify_sources();verify_data()
    record=json.loads(selection.read_text())
    require(record==selection_record(),'Selection or candidate artifacts changed')
    require(sha(COMPARATOR['checkpoint'])==COMPARATOR['checkpoint_sha256'],'Fixed comparator checkpoint changed')
    require(not (ROOT/'evaluation_selected').exists() and not (ROOT/'evaluation_selected.log').exists(),
            'Refusing existing evaluation output')
    cmd=evaluation_command(record)
    (ROOT/'evaluation_command.txt').write_text(shlex.join(cmd)+'\n')
    with (ROOT/'evaluation_selected.log').open('x') as log:
        subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,check=True,
            env={**os.environ,'HF_HUB_OFFLINE':'1','TRANSFORMERS_OFFLINE':'1'})
    subprocess.run([PYTHON,str(ROOT/'compare.py'),'--scratch',str(ROOT/'evaluation_selected'),
                    '--output',str(ROOT/'comparison_selected')],check=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='stage',required=True)
    t=sub.add_parser('train');t.add_argument('--candidate',choices=['A','B'],required=True)
    sub.add_parser('select')
    e=sub.add_parser('evaluate');e.add_argument('--selection',type=Path,required=True)
    args=p.parse_args()
    if args.stage=='train':train(args.candidate)
    elif args.stage=='select':select()
    else:evaluate(args.selection)


if __name__=='__main__':main()
