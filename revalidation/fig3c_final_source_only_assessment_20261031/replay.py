#!/usr/bin/env python3
"""Replay the complete primary comparison from small package-local cached inputs."""
import argparse
import csv
import gzip
import json
from pathlib import Path

import assess as e


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--source',type=Path,default=e.PKG/'run')
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    src=args.source.resolve();out=args.out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    with gzip.open(src/'prediction_bins.tsv.gz','rt') as f:
        bins=[e.c.SignalBin(r['chrom'],int(r['start']),int(r['end']),float(r['score']),r['window'])
              for r in csv.DictReader(f,delimiter='\t')]
    policy=json.loads((e.PKG/'POLICY.json').read_text())
    frozen=json.loads((src/'candidates_frozen_before_reference.json').read_text())
    assert e.sha(e.PKG/'POLICY.json')==frozen['policy_sha256']
    calls={}
    for tail in policy['budgets']:
        tag=f'q{round(tail*100):02d}'
        calls[tag]=e.asintervals(e.c.call_percentile(bins,tail))
        assert e.c.percentile_cutoff(bins,tail)==next(r['cutoff'] for r in frozen['thresholds'] if r['budget']==tag)
    masks=e.a.bed(src/'beds/evaluation_mask.bed')
    ref=e.a.bed(src/'beds/reference_cores.bed')
    tss={}
    for v in e.a.bed(src/'beds/complete_gene_TSS.bed'):
        tss.setdefault(v.ch,[]).append(v.s)
    tss={k:sorted(set(v)) for k,v in tss.items()}
    rows=[]
    fixed=e.promoter(tss,masks,500)
    rows+=e.evaluate(fixed,ref,masks,dict(method='promoter_fixed_500bp_radius',budget='fixed',radius_bp=500))[0]
    for tag,frozen_calls in calls.items():
        model=e.intersect(frozen_calls,masks)
        promoter,radius=e.match_budget(tss,masks,e.bp(model))
        random,_=e.rotate(model,masks,20261031)
        for name,pred,rad in [('phytoformer_ch11',model,''),('promoter_coverage_matched',promoter,radius),('circular_shift_seed20261031',random,'')]:
            rows+=e.evaluate(pred,ref,masks,dict(method=name,budget=tag,radius_bp=rad))[0]
            expected=e.a.bed(src/f'beds/{name}_{tag}.bed')
            assert [(v.ch,v.s,v.e) for v in pred]==[(v.ch,v.s,v.e) for v in expected]
    e.table(out/'RESULTS.tsv',rows)
    assert (out/'RESULTS.tsv').read_bytes()==(src/'RESULTS.tsv').read_bytes()
    e.dump(out/'REPLAY_VERIFICATION.json',dict(status='PASS',metric_rows=len(rows),prediction_bins=len(bins),
           results_byte_identical=True,inputs='Package-local cache, masks, TSSs and reference cores only'))
    print(f'PASS: {len(rows)} metric rows byte-identical from package-local inputs')


if __name__=='__main__':
    main()
