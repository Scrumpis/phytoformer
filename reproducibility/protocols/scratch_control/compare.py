"""Post-selection tables only; no model construction and no optimization."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
import torch

from control import COMPARATOR, DATA, require, sha, verify_sources, write_json


def per_track_nll(pred, target):
    """Canonical FP32 full Poisson element loss; FP64 sum, same 2-example batching."""
    require(pred.shape == target.shape and pred.ndim == 3,'Prediction/target shape mismatch')
    require(pred.dtype == target.dtype == np.float32,'Canonical FP32 arrays required')
    require(np.isfinite(pred).all() and np.isfinite(target).all() and
            (pred>=0).all() and (target>=0).all(),'Invalid rate/target values')
    total=np.zeros(pred.shape[-1],dtype=np.float64)
    for i in range(0,len(pred),2):
        loss=torch.nn.functional.poisson_nll_loss(torch.from_numpy(pred[i:i+2]),
            torch.from_numpy(target[i:i+2]),log_input=False,full=True,eps=1e-8,reduction='none')
        total+=loss.double().sum((0,1)).numpy()
    return total/(pred.shape[0]*pred.shape[1])


def summarize(rows):
    result=dict(tracks=len(rows))
    for key in ['scratch_pearson','finetuned_pearson','delta_r','scratch_spearman',
                'finetuned_spearman','delta_rho','scratch_poisson_nll','finetuned_poisson_nll','delta_nll']:
        values=np.array([r[key] for r in rows]);finite=values[np.isfinite(values)]
        result[key]=dict(mean=float(finite.mean()) if len(finite) else None,
                        median=float(np.median(finite)) if len(finite) else None,
                        defined=int(len(finite)),undefined=int(len(values)-len(finite)))
    delta=np.array([r['delta_r'] for r in rows])
    result['finetuned_better_equal_worse']=dict(better=int((delta>0).sum()),equal=int((delta==0).sum()),
        worse=int((delta<0).sum()),undefined=int((~np.isfinite(delta)).sum()))
    return result


def compare(scratch, output):
    verify_sources()
    require(not output.exists(),'Refusing existing comparison output')
    fixed=Path(COMPARATOR['evaluation'])
    prov=json.loads((scratch/'provenance.json').read_text())
    require(prov['final_exit_status']==0,'Scratch evaluation incomplete')
    require(prov['numerical_precision']['evaluation_autocast_dtype']=='bfloat16' and
            prov['evaluation']['rc_tta'],'Scratch evaluation protocol mismatch')
    fixed_prov=json.loads((fixed/'provenance.json').read_text())
    for key in ['statistics','sequences_bed','targets']:
        require(prov['dataset'][key]['sha256']==fixed_prov['dataset'][key]['sha256'],f'{key} mismatch')
    require(prov['dataset']['test_files']==fixed_prov['dataset']['test_files'],'Test shards differ')
    require(sha(fixed/'predictions_and_targets.npz')==
        '780e1fcb721326908a79723fb46a1fcfdc08e87119a13b730f2740f8489bfa50','Comparator prediction hash mismatch')
    a=np.load(scratch/'predictions_and_targets.npz');b=np.load(fixed/'predictions_and_targets.npz')
    require(a['predictions'].shape==b['predictions'].shape==(46,896,176),'Expected 46x896x176')
    require(np.array_equal(a['targets'],b['targets']),'Observed targets differ')
    an=per_track_nll(a['predictions'],a['targets']);bn=per_track_nll(b['predictions'],b['targets'])
    for root,nll in [(scratch,an),(fixed,bn)]:
        recorded=json.loads((root/'summary.json').read_text())['mean_poisson_nll_full']
        require(abs(nll.mean()-recorded)<1e-6,'Independent per-track NLL does not match aggregate')
    def table(root):return list(csv.DictReader((root/'per_track_metrics.tsv').open(),delimiter='\t'))
    at,bt=table(scratch),table(fixed)
    metadata=list(csv.DictReader((DATA/'targets.txt').open(),delimiter='\t'))
    require(len(at)==len(bt)==len(metadata)==176,'176 metric rows required')
    result=[]
    for i,(x,y,m) in enumerate(zip(at,bt,metadata)):
        require(x['identifier']==y['identifier']==m['identifier'] and
                int(x['index'])==int(y['index'])==int(m['index'])==i,'Track alignment mismatch')
        result.append(dict(index=i,identifier=m['identifier'],description=m['description'],
            assay=m['description'].split(':')[0].upper(),
            scratch_pearson=float(x['pearson_r']),finetuned_pearson=float(y['pearson_r']),
            delta_r=float(y['pearson_r'])-float(x['pearson_r']),scratch_spearman=float(x['spearman_rho']),
            finetuned_spearman=float(y['spearman_rho']),delta_rho=float(y['spearman_rho'])-float(x['spearman_rho']),
            scratch_poisson_nll=float(an[i]),finetuned_poisson_nll=float(bn[i]),delta_nll=float(bn[i]-an[i])))
    output.mkdir()
    with (output/'paired_176_tracks.tsv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(result[0]),delimiter='\t');w.writeheader();w.writerows(result)
    summary={'overall':summarize(result),**{k:summarize([r for r in result if r['assay']==k]) for k in ['ATAC','CHIP','CAGE']}}
    write_json(output/'summary.json',summary)
    with (output/'assay_summary.tsv').open('w') as f:
        w=csv.writer(f,delimiter='\t');w.writerow(['group','metric','mean','median','defined','undefined'])
        for group,s in summary.items():
            for k,v in s.items():
                if isinstance(v,dict) and 'mean' in v:w.writerow([group,k,v['mean'],v['median'],v['defined'],v['undefined']])
    write_json(output/'provenance.json',dict(scratch=str(scratch),comparator=COMPARATOR,
        scratch_archive_sha256=sha(scratch/'predictions_and_targets.npz'),
        comparator_archive_sha256=sha(fixed/'predictions_and_targets.npz'),
        source_sha256=sha(__file__),delta_convention='fine-tuned minus scratch; positive r/rho favors pretraining; negative NLL favors pretraining',
        training_seed_comparison='one pretrained seed42 versus one selected scratch seed42; no across-seed tests'))
    (output/'SHA256SUMS').write_text(''.join(f'{sha(p)}  {p.name}\n' for p in sorted(output.iterdir()) if p.is_file()))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--scratch',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);args=p.parse_args();compare(args.scratch,args.output)
