"""Read-only artifact audit; writes only to this new audit directory. No model construction."""
import csv
import hashlib
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

OUT = Path(__file__).resolve().parent
REPO = OUT.parents[1]
CTRL = REPO / 'publication_controls_20260727'
PRE = Path('/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess')
OLD = PRE / 'tair10_targets_no_overlap'
NEW = PRE / 'tair10_targets_sum_scale1_softclip_atac256_cage64_chip608_no_overlap'
CAN = json.loads((REPO/'revalidation/full_176_protocol_comparison/canonical_fp16_lr2e-4.json').read_text())
RUN = Path(CAN['artifacts']['checkpoint']).parents[1]
EVAL = RUN/'test_evaluation_rc_tta.20260828T093011-0400'

def sha(p):
    h = hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda: f.read(8*1024*1024), b''):
            h.update(b)
    return h.hexdigest()

def rows(p):
    return list(csv.DictReader(Path(p).open(), delimiter='\t'))

def write(name, value):
    with (OUT/name).open('x') as f:
        json.dump(value, f, indent=2)
        f.write('\n')

hashes = []
manifest = json.loads((REPO/'revalidation/subset_finetune_frozen_preprocessing/dataset_manifest.json').read_text())
for root in (OLD, NEW):
    for rel, expected in manifest['files'].items():
        p = root/rel
        actual = sha(p)
        if root == NEW:
            assert actual == expected, str(p)
        hashes.append(dict(path=str(p), sha256=actual, canonical_match=actual==expected))
for key in ('checkpoint','training_log'):
    p = CAN['artifacts'][key]
    actual = sha(p)
    assert actual == CAN['artifacts'][key+'_sha256']
    hashes.append(dict(path=p, sha256=actual))

old, new = rows(OLD/'targets.txt'), rows(NEW/'targets.txt')
assert len(old)==len(new)==176
assert all(a['index']==b['index'] and a['identifier']==b['identifier'] and a['file']==b['file'] for a,b in zip(old,new))
write('target_contract.json', {
    'old':str(OLD), 'canonical':str(NEW), 'dataset_id':manifest['dataset_id'],
    'shared_column_difference_counts':{k:sum(a[k]!=b[k] for a,b in zip(old,new)) for k in old[0].keys() & new[0].keys()},
    'old_transforms':dict(Counter(str((r['description'].split(':')[0],r['sum_stat'],r['scale'],r.get('clip'),r.get('clip_soft'))) for r in old)),
    'canonical_transforms':dict(Counter(str((r['description'].split(':')[0],r['sum_stat'],r['scale'],r.get('clip'),r.get('clip_soft'))) for r in new)),
    'tracks':[{'index':r['index'],'identifier':r['identifier'],'old_description':a['description'],'canonical_description':r['description'],'file':r['file']} for a,r in zip(old,new)]})

windows = [line.split() for line in (NEW/'sequences.bed').read_text().splitlines()]
overlaps=[]
for i,a in enumerate(windows):
    for b in windows[i+1:]:
        if a[0]==b[0] and max(int(a[1])-40960,int(b[1])-40960)<min(int(a[2])+40960,int(b[2])+40960):
            overlaps.append([a,b])
assert not overlaps
write('split_check.json',dict(counts=dict(Counter(w[3] for w in windows)),chromosomes=sorted(set(w[0] for w in windows)),target_widths=sorted(set(int(w[2])-int(w[1]) for w in windows)),input_expansion_each_side=40960,overlap_count=len(overlaps)))

summaries=[]
commands=[]
curves=[]
for d in sorted((CTRL/'runs').glob('*all_176*')):
    log=d/'train/stdout_stderr.log'
    if not log.exists():
        continue
    text=log.read_text(errors='replace')
    commands.extend([f'# {log}', *[l for l in text.splitlines() if l.startswith(('command=','git_commit=','start_utc=','completion_utc='))]])
    vals=[(int(e),float(v)) for e,v in re.findall(r'\[Valid\] Epoch (\d+) - Avg Loss: ([\d.e+-]+)',text)]
    metrics=[]; steps=[]; bad=[]
    for line in text.splitlines():
        if not line.startswith('[DIAGNOSTIC] '):
            continue
        x=json.loads(line[13:])
        if x.get('event')=='epoch_training_metrics':
            metrics.append(x)
        if x.get('optimizer_update_performed') is True:
            steps.append(x)
        if x.get('amp_overflow') or x.get('gradient_report',{}).get('affected_parameter_count',0):
            bad.append(x.get('event'))
    item=dict(run=str(d),first_validation=vals[:2],last_validations=vals[-9:],first_train=metrics[:1],last_train=metrics[-1:],early_stop='Early stopping triggered' in text,recorded_successful_updates=len(steps),bad_gradient_or_overflow_events=Counter(bad),initialization_proof=[json.loads(x) for x in re.findall(r'\[RANDOM_INIT_PROOF\] (.*)',text)])
    for epoch,val in vals:
        m=next((x for x in metrics if x['epoch_one_based']==epoch),{})
        curves.append(dict(run=d.name,epoch=epoch,validation_poisson_nll_rounded=val,training_poisson_nll=m.get('mean_poisson_nll'),optimizer_steps=m.get('global_optimizer_step'),learning_rates=m.get('learning_rates')))
    p=d/'evaluation/provenance.json'
    if p.exists():
        prov=json.loads(p.read_text()); ck=Path(prov['checkpoint']); actual=sha(ck)
        assert actual==prov['checkpoint_sha256']
        hashes.append(dict(path=str(ck),sha256=actual))
        item['evaluation']=prov['evaluation']; item['precision']=prov['numerical_precision']
        item['training_summary']=json.loads((d/'train/training_summary.json').read_text())
    summaries.append(item)
write('historical_runs.json',summaries)
write('learning_curves.json',curves)
(OUT/'historical_commands.txt').write_text('\n'.join(commands)+'\n')

# Independent centered-dot-product Pearson, using existing arrays only.
import numpy as np
metric_checks=[]
for d in [Path(x['run'])/'evaluation' for x in summaries if 'evaluation' in x]+[EVAL]:
    archive=d/'predictions_and_targets.npz'
    a=np.load(archive)
    x=a['predictions']; y=a['targets']
    assert x.shape==y.shape==(46,896,176)
    assert np.isfinite(x).all() and np.isfinite(y).all()
    x=x.reshape(-1,176).astype('float64');y=y.reshape(-1,176).astype('float64')
    x-=x.mean(0);y-=y.mean(0)
    r=(x*y).sum(0)/np.sqrt((x*x).sum(0)*(y*y).sum(0))
    table=rows(d/'per_track_metrics.tsv')
    delta=float(np.max(np.abs(r-np.array([float(t['pearson_r']) for t in table]))))
    assert delta<1e-6
    metric_checks.append(dict(archive=str(archive),shape=[46,896,176],max_pearson_error=delta,mean_pearson=float(r.mean()),median_pearson=float(np.median(r))))
    hashes.append(dict(path=str(archive),sha256=sha(archive)))
write('independent_metric_checks.json',metric_checks)
write('hashes.json',hashes)

inventory=[]
for root in [CTRL,OLD,NEW,RUN]:
    inventory.extend(str(p) for p in root.rglob('*') if p.is_file() and '.uuid' not in p.name)
(OUT/'artifact_inventory.txt').write_text('\n'.join(sorted(inventory))+'\n')
print(json.dumps({'canonical_hashes':'PASS','track_order':'PASS','split_overlap':'PASS','checkpoint_hashes':'PASS','pearson_recomputation':metric_checks},indent=2))
