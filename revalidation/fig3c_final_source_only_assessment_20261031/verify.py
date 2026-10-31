#!/usr/bin/env python3
"""Independently audit saved outputs, reference construction and publication seals."""
import argparse
import csv
import gzip
import json
import sys
from collections import defaultdict
from pathlib import Path

import assess as e
from lib import replicate_consensus as rc


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--run', type=Path, default=e.PKG/'run')
    args = p.parse_args()
    run = args.run.resolve()
    assert e.sha(e.PKG/'POLICY.json') == (e.PKG/'POLICY.sha256').read_text().split()[0]
    for record in json.loads((run/'inputs.json').read_text()):
        assert e.sha(record['path']) == record['sha256'], record['path']
    assert (e.PKG/'lib/caller.py').read_text() == ''.join((e.ROOT/'annotation/chromatin_caller.py').read_text().splitlines(True)[:96])
    assert (e.PKG/'lib/intervals.py').read_text() == ''.join((e.ROOT/'revalidation/fig3c_promoter_distal_audit_20261028/scripts/audit.py').read_text().splitlines(True)[:85])
    assert e.sha(e.PKG/'lib/replicate_consensus.py') == e.sha(e.ROOT/'revalidation/phytoformer_cre_model_20261027/scripts/make_replicate_consensus.py')
    frozen = json.loads((run/'candidates_frozen_before_reference.json').read_text())
    assert frozen['experimental_outcomes_accessed'] is False
    for name, digest in frozen['beds'].items():
        assert e.sha(run/'beds'/name) == digest

    sys.path.insert(0, str(e.ROOT))
    from annotation.chromatin_caller import maximum_matching, Interval
    masks = e.a.bed(run/'beds/evaluation_mask.bed')
    ref = e.a.bed(run/'beds/reference_cores.bed')
    rows = list(csv.DictReader((run/'RESULTS.tsv').open(), delimiter='\t'))
    windows = e.a.bed(run/'beds/test_windows.bed')
    windowrows, verified = [], 0
    for row in rows:
        method, tag = row['method'], row['budget']
        file = run/'beds'/('promoter_fixed500.bed' if tag=='fixed' else f'{method}_{tag}.bed')
        pred = e.a.bed(file)
        assert e.bp(pred) == sum(v.width for v in pred)
        assert sum(v.width for v in pred) == int(row['pred_bp'])
        assert len(pred) == int(row['n_pred']) and len(ref) == int(row['n_ref'])
        assert all(sum(x.width for x in e.intersect([v], masks))==v.width for v in pred+ref)
        asprod = lambda xs: [Interval(v.ch,v.s,v.e,(v.s+v.e)//2,0) for v in xs]
        rule = 'gap' if row['criterion']=='any_positive_overlap' else 'reciprocal'
        pairs = maximum_matching(asprod(pred), asprod(ref), rule=rule)
        assert len(pairs)==int(row['TP'])
        assert int(row['FP'])==len(pred)-len(pairs) and int(row['FN'])==len(ref)-len(pairs)
        assert abs(float(row['precision'])-len(pairs)/len(pred))<1e-14
        assert abs(float(row['recall'])-len(pairs)/len(ref))<1e-14
        # Independent two-pointer base overlap; no graph/matching implementation reused.
        i=j=overlap=0
        pp=e.a.union(pred); rr=e.a.union(ref)
        while i<len(pp) and j<len(rr):
            x,y=pp[i],rr[j]
            if x.ch<y.ch or (x.ch==y.ch and x.e<=y.s): i+=1; continue
            if y.ch<x.ch or y.e<=x.s: j+=1; continue
            overlap+=min(x.e,y.e)-max(x.s,y.s)
            if x.e<=y.e:i+=1
            else:j+=1
        assert overlap==int(row['intersection_bp'])
        verified+=1
        if row['criterion']=='any_positive_overlap':
            for w in windows:
                sub=e.intersect(pred,[w]);truth=e.intersect(ref,[w])
                windowrows.append(dict(method=method,budget=tag,chrom=w.ch,start=w.s,end=w.e,
                                       selected_bp=e.bp(sub),n_pred=len(sub),n_ref=len(truth),
                                       intersection_bp=e.a.bp(sub,truth)['intersection_bp']))
    e.table(run/'window_summary.tsv',windowrows)

    # Rebuild the inherited reference definition, without recalling peaks or changing pairing.
    # The readiness manifest binds the symmetric-MAPQ30 outputs; verified_inputs
    # in the older package instead names the pre-MAPQ30 historical inputs.
    oldhashes={(e.ROOT/line.rstrip().split('  ',1)[1]).resolve():line.split()[0]
               for line in (e.READY/'provenance/reused_inputs.sha256').read_text().splitlines()}
    paths=[e.ROOT/f'revalidation/matched_assay_20261028/symmetric_mapq30/controlled/H3K4me3.{runid}_peaks.narrowPeak'
           for runid in ['SRR1162929','SRR1162930']]
    extra=[]
    for path in paths:
        assert e.sha(path)==oldhashes[path.resolve()]
        extra.append(dict(path=str(path),sha256=e.sha(path),role='original fixed replicate peaks'))
    peaks=[rc.read_peaks(path) for path in paths]
    pairs=rc.reciprocal_pairs(*peaks)
    cores=[e.a.I(x[0],s,t) for x,y,s,t,_ in pairs]
    fullmask=e.a.bed(e.READY/'results/H3K4me3.common_mask.bed')
    inherited=[v for v in cores if any(v.ch==m.ch and m.s<=v.s<v.e<=m.e for m in fullmask)]
    key=lambda xs:sorted((v.ch,v.s,v.e) for v in xs)
    assert key(inherited)==key(e.a.bed(e.READY/'results/H3K4me3.controlled.consensus.bed'))
    assert key(e.intersect(inherited,masks))==key(ref)

    # Check checkpoint, assembly and observed mask source identities without loading weights/BAMs.
    expected={Path(line.rstrip().split('  ',1)[1]):line.split()[0] for line in
              (e.ROOT/'manuscript/figure3_candidate_v23_boundary_corrected_20261025/provenance/inputs.sha256').read_text().splitlines()}
    for path, digest in expected.items():
        if path.name in ['model.pth','Alyrata_384_v1_scaffolds1_15.fa','SRR1162929_avg2.sum1.softclip192.bin128.bw']:
            assert e.sha(path)==digest
            extra.append(dict(path=str(path),sha256=digest,role='checkpoint/assembly/observed coverage source'))
    observed_path=next(Path(v['path']) for v in extra if Path(v['path']).name=='SRR1162929_avg2.sum1.softclip192.bin128.bw')
    with e.pyBigWig.open(str(observed_path)) as bw:
        assert bw.chroms()==dict((f[0],int(f[1])) for f in (line.split() for line in (e.PRE/'Alyrata_384_v1_scaffolds1_15.fa.fai').read_text().splitlines()))
        for m in fullmask:
            records=bw.intervals(m.ch,m.s,m.e)
            assert all(e.np.isfinite(score) for s,t,score in records)
            covered=e.a.union([e.a.I(m.ch,max(s,m.s),min(t,m.e)) for s,t,score in records])
            assert e.bp(covered)==m.width
    seal=json.loads((e.ROOT/'manuscript/figure3_candidate_v22/FREEZE.json').read_text())
    for record in seal['figure_artifacts']:
        assert e.sha(e.ROOT/record['path'])==record['sha256']

    # Small portable source cache permits full numerical replay without HPC inputs.
    cache=run/'prediction_bins.tsv.gz'
    if not cache.exists():
        with e.pyBigWig.open(str(e.PRED)) as bw, gzip.open(cache,'wt') as f:
            f.write('chrom\tstart\tend\tscore\twindow\n')
            for w in windows:
                for s,t,score in bw.intervals(w.ch,w.s,w.e) or []:
                    for start in range(s,t,128):
                        end=min(start+128,t)
                        if w.s<=start and end<=w.e and end-start==128 and e.np.isfinite(score):
                            f.write(f'{w.ch}\t{start}\t{end}\t{score!r}\t{w.ch}:{w.s}-{w.e}\n')
    e.dump(run/'additional_input_checks.json',extra)
    e.dump(run/'verification.json',dict(status='PASS',independent_metric_rows=verified,
           original_reference_replicate_counts=list(map(len,peaks)),original_reciprocal_pairs=len(pairs),
           inherited_core_count=len(inherited),heldout_core_count=len(ref),
           frozen_figure_artifacts_checked=len(seal['figure_artifacts']),
           source_cache_sha256=e.sha(cache),note='No BAM reprocessing, model inference, training or new peak calls'))
    print(f'PASS: {verified} metric rows independently matched; reference cores reconstructed; inputs, checkpoint and frozen artwork verified')


if __name__=='__main__':
    main()
