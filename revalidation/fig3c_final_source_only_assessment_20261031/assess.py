#!/usr/bin/env python3
"""Bounded channel-11 assessment. No fitting, inference, or outcome-driven choices."""
import argparse
import bisect
import csv
import hashlib
import json
import platform
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import pyBigWig

from lib import caller as c
from lib import intervals as a

PKG = Path(__file__).resolve().parent
ROOT = PKG.parents[1]
PRE = Path('/mnt/gs21/scratch/john7932/enformer/alyrata/preprocess')
CAN = Path('/mnt/gs21/scratch/john7932/enformer/alyrata/revalidation/figure3_final_canonical_ath_checkpoint_20260904_v2')
OLD = ROOT / 'revalidation/target_independent_h3k4me3_20261029'
READY = ROOT / 'revalidation/fig3c_readiness_20261028'
PRED = Path('/mnt/gs21/scratch/john7932/phytoformer_fig3_boundary_corrected_20261025/corrected_full/predictions/SRR19784279_avg5.pred.bin128.bw')


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda: f.read(1048576), b''):
            h.update(block)
    return h.hexdigest()


def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False) + '\n')


def table(path, rows):
    if not rows:
        path.write_text('')
        return
    keys = list(dict.fromkeys(k for row in rows for k in row))
    with path.open('w') as f:
        w = csv.DictWriter(f, keys, delimiter='\t')
        w.writeheader()
        w.writerows(rows)


def bedwrite(path, intervals):
    with path.open('w') as f:
        for i, v in enumerate(intervals):
            f.write(f'{v.ch}\t{v.s}\t{v.e}\tregion_{i+1}\n')


def bp(intervals):
    return sum(v.width for v in a.union(intervals))


def intersect(intervals, masks):
    """Clip without dropping boundary crossers. Preserve distinct source intervals."""
    out = []
    by = defaultdict(list)
    for m in masks:
        by[m.ch].append(m)
    for v in intervals:
        for m in by[v.ch]:
            s, e = max(v.s, m.s), min(v.e, m.e)
            if s < e:
                out.append(a.I(v.ch, s, e, v.name))
    return sorted(out, key=lambda v: (v.ch, v.s, v.e))


def asintervals(calls):
    return [a.I(v.chrom, v.start, v.end) for v in calls]


def promoter(tss, masks, radius):
    intervals = [a.I(ch, p-radius, p+radius+1)
                 for ch, positions in tss.items() for p in positions]
    return a.union(intersect(a.union(intervals), masks))


def match_budget(tss, masks, target):
    """Nearest integer radius; binary search sees annotation/coverage only."""
    lo, hi = 0, max(m.e for m in masks)
    while lo < hi:
        mid = (lo+hi)//2
        if bp(promoter(tss, masks, mid)) < target:
            lo = mid+1
        else:
            hi = mid
    options = sorted(set([max(0, lo-1), lo]))
    radius = min(options, key=lambda r: (abs(bp(promoter(tss, masks, r))-target), r))
    return promoter(tss, masks, radius), radius


def rotate(pred, masks, seed):
    rng = np.random.default_rng(seed)
    out, shifts = [], []
    for m in masks:
        shift = int(rng.integers(m.width))
        shifts.append(dict(chrom=m.ch, start=m.s, end=m.e, offset=shift))
        for v in intersect(pred, [m]):
            s = (v.s-m.s+shift) % m.width
            e = s+v.width
            out.append(a.I(m.ch, m.s+s, m.s+min(e, m.width)))
            if e > m.width:
                out.append(a.I(m.ch, m.s, m.s+e-m.width))
    out = a.union(out)
    assert bp(out) == bp(pred)
    return out, shifts


def width_stats(intervals):
    return dict(zip(['width_min', 'width_q25', 'width_median', 'width_q75', 'width_max'],
                    np.quantile([v.width for v in intervals], [0, .25, .5, .75, 1]).tolist())) if intervals else {}


def recovered(pred, ref):
    adj = a.graph(pred, ref)
    return {j for js in adj for j in js}, sum(bool(js) for js in adj)


def evaluate(pred, ref, masks, meta):
    rec, hitpred = recovered(pred, ref)
    base = a.bp(pred, ref)
    total = bp(masks)
    # Fixed per-component circular shifts have this exact expected base overlap.
    expected = sum(bp(intersect(pred, [m]))*bp(intersect(ref, [m]))/m.width for m in masks)
    rows, pairs = [], []
    for q in [0, .5]:
        metrics, matching = a.metrics(pred, ref, q)
        for i, j in matching.items():
            p, r = pred[i], ref[j]
            overlap = a.ov(p, r)
            assert overlap > 0 and overlap >= q*p.width and overlap >= q*r.width
            pairs.append(dict(**meta, criterion=q, pred_index=i, ref_index=j,
                              chrom=p.ch, pred_start=p.s, pred_end=p.e,
                              ref_start=r.s, ref_end=r.e, overlap_bp=overlap))
        rows.append(dict(**meta, criterion='any_positive_overlap' if q == 0 else 'reciprocal_50pct',
                         **metrics, **width_stats(pred), eligible_bp=total,
                         selected_pct=100*base['pred_bp']/total,
                         overlapping_predictions_any=hitpred, recovered_references_any=len(rec),
                         reference_recovery_any=len(rec)/len(ref) if ref else None,
                         uniform_bp_expected=base['pred_bp']*base['ref_bp']/total,
                         uniform_bp_enrichment=base['bp_precision']/(base['ref_bp']/total) if base['pred_bp'] and base['ref_bp'] else None,
                         within_component_bp_expected=expected,
                         within_component_bp_enrichment=base['intersection_bp']/expected if expected else None))
    return rows, pairs


def load_gff(path, sizes):
    tss = defaultdict(set)
    records = []
    for line in path.read_text().splitlines():
        if line.startswith('#'):
            continue
        f = line.rstrip().split('\t')
        if len(f) != 9 or f[2] != 'gene' or f[0] not in sizes:
            continue
        s, e = int(f[3])-1, int(f[4])
        assert 0 <= s < e <= sizes[f[0]] and f[6] in ['+', '-']
        p = s if f[6] == '+' else e-1
        name = next(v[3:] for v in f[8].split(';') if v.startswith('ID='))
        tss[f[0]].add(p)
        records.append((f[0], p, p+1, name, '0', f[6]))
    return {ch: sorted(v) for ch, v in tss.items()}, sorted(records)


def distance(v, tss):
    positions = tss.get(v.ch, [])
    if not positions:
        return float('inf')
    k = bisect.bisect_left(positions, v.s)
    return min((max(v.s-p, p-(v.e-1), 0) for p in positions[max(0, k-1):k+1]), default=float('inf'))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, default=PKG/'run')
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    (out/'beds').mkdir()
    provenance = []

    def record(path, role, expected=None):
        path = Path(path)
        digest = sha(path)
        if expected:
            assert digest == expected, (path, digest, expected)
        provenance.append(dict(path=str(path), role=role, sha256=digest, bytes=path.stat().st_size))
        return path

    policy = json.loads(record(PKG/'POLICY.json', 'pre-outcome fixed procedure').read_text())
    for path in [Path(__file__), PKG/'lib/caller.py', PKG/'lib/intervals.py']:
        record(path, 'executed analysis code')
    selection = json.loads(record(OLD/'provenance/channel_selection.json', 'source-only channel selection').read_text())
    record(selection['source'], 'executed training target order', selection['source_sha256'])
    chosen = selection['chosen']
    assert int(chosen['index']) == policy['primary_channel'] == 11
    assert chosen['identifier'] == policy['identifier']
    mergepath = ROOT/'manuscript/figure3_candidate_v23_boundary_corrected_20261025/provenance/merge_report.json'
    merge = json.loads(record(mergepath, 'corrected prediction binding').read_text())
    binding = next(v for v in merge['tracks'] if v['identifier'] == policy['identifier'])
    record(PRED, 'frozen channel11 corrected predictions', binding['merged_sha256'])
    fai = record(PRE/'Alyrata_384_v1_scaffolds1_15.fa.fai', 'assembly dictionary', '0cfb03958df62f6ad0285d0c74a6bb907702e79db034c036c1bfa4acd2ec3fed')
    sizes = {f[0]: int(f[1]) for f in (s.split() for s in fai.read_text().splitlines())}
    wp = record(CAN/'partitions/test_windows.bed', '95 held-out target windows', 'f77588626dab98ffa6df827f2e72b6b50ba35f1a712cc58cb87905fdb8e62bb1')
    windows = sorted(a.bed(wp), key=lambda v: (v.ch, v.s))
    assert len(windows) == 95 and all(v.width == 114688 for v in windows)
    assert bp(windows) == sum(v.width for v in windows)
    sequences = record(CAN.parent/'figure3_target_preprocessing_20260831/canonical_dataset/sequences.bed', 'canonical spatial splits', '0a1d413e55345fd52775574123cf9183d5f53253770696692af78c80af7b3154')
    splits = defaultdict(list)
    for line in sequences.read_text().splitlines():
        ch, s, e, split = line.split()[:4]
        splits[split].append(a.I(ch, int(s)-40960, int(e)+40960))
    expected_test = {(v.ch, v.s+40960, v.e-40960) for v in splits['test']}
    assert expected_test == {(v.ch, v.s, v.e) for v in windows}
    for x, y in [('train', 'valid'), ('train', 'test'), ('valid', 'test')]:
        # Canonical label is "valid"; explicitly assert below to detect naming drift.
        assert not any(a.graph(splits[x], splits[y]))
    assert sorted(map(len, splits.values())) == [92, 95, 761], {k: len(v) for k, v in splits.items()}

    allbins = []
    rejected_records = 0
    with pyBigWig.open(str(PRED)) as bw:
        assert bw.chroms() == sizes
        for ch in sorted(sizes):
            for start, end, score in bw.intervals(ch) or []:
                assert 0 <= start < end <= sizes[ch]
                if not np.isfinite(score):
                    rejected_records += 1
                    continue
                for s in range(start, end, 128):
                    e = min(s+128, end)
                    if e-s == 128:
                        allbins.append(c.SignalBin(ch, s, e, score))
                    else:
                        rejected_records += 1
    bins = []
    for w in windows:
        # Only full original bins; no phase reset or interpolation at a window edge.
        bins.extend(c.SignalBin(b.chrom, b.start, b.end, b.score, f'{w.ch}:{w.s}-{w.e}')
                    for b in allbins if b.chrom == w.ch and w.s <= b.start and b.end <= w.e)
    prediction_mask = a.union(asintervals([c.Interval(b.chrom, b.start, b.end, b.start, b.score) for b in bins]))
    bedwrite(out/'beds/prediction_mask.bed', prediction_mask)
    bedwrite(out/'beds/test_windows.bed', windows)
    scores = np.array([b.score for b in bins])
    calls, thresholds = {}, []
    for tail in policy['budgets']:
        tag = f'q{round(tail*100):02d}'
        calls[tag] = asintervals(c.call_percentile(bins, tail))
        cutoff = c.percentile_cutoff(bins, tail)
        bedwrite(out/f'beds/model_{tag}.prediction_only.bed', calls[tag])
        thresholds.append(dict(budget=tag, nominal_pct=100*tail, cutoff=cutoff, bins=len(bins),
                               tied_bins=int(sum(scores == cutoff)), above_bins=int(sum(scores > cutoff)),
                               selected_bins=int(sum(scores >= cutoff)),
                               selected_pct=100*sum(scores >= cutoff)/len(scores)))
    # GFF use is authorized for baseline construction; no experimental outcomes yet.
    gff = record(PRE/'Alyrata_384_v2.1.gene.gff3', 'complete gene annotation', 'dc7b530c2a3ea48c42a8e8618efb58c905d12b144f44f9344e533a56dd1b25b5')
    tss, records = load_gff(gff, sizes)
    cached = record(ROOT/'revalidation/fig3c_promoter_distal_audit_20261028/results/complete_gene_context/complete_gene_TSS.bed', 'independent cached TSS check', '171ce0f15e1c1d29cf6c42cc6e4a06885693e999ae4b042f12ff7710c6e53388')
    assert records == sorted(tuple(f[:1]+[int(f[1]), int(f[2])]+f[3:6]) for f in (l.split() for l in cached.read_text().splitlines()))
    bedwrite(out/'beds/complete_gene_TSS.bed', [a.I(ch, s, e, name) for ch, s, e, name, _, _ in records])
    dump(out/'candidates_frozen_before_reference.json', dict(policy_sha256=sha(PKG/'POLICY.json'),
         experimental_outcomes_accessed=False, thresholds=thresholds,
         beds={p.name: sha(p) for p in sorted((out/'beds').glob('*.bed'))}))
    print('Candidates fixed before loading experimental files', flush=True)

    maskpath = record(READY/'results/H3K4me3.common_mask.bed', 'existing experimental validity mask', 'a7d5df1d43823557ab4022b05cc012fe7077a11211dd06c4b53037d8133be274')
    refpath = record(READY/'results/H3K4me3.controlled.consensus.bed', 'fixed input-controlled replicate-concordant cores', '73bd24d0ac62640bf5e14cc2975018125fca6e3ff2fa4684c9f99ad597167eab')
    masks = intersect(prediction_mask, a.bed(maskpath))
    ref0 = a.bed(refpath)
    ref = intersect(ref0, masks)
    assert bp(ref) == sum(v.width for v in ref), 'reference cores overlap'
    bedwrite(out/'beds/evaluation_mask.bed', masks)
    bedwrite(out/'beds/reference_cores.bed', ref)
    table(out/'thresholds.tsv', thresholds)
    coverage = dict(windows=95, target_window_bp=bp(windows), prediction_eligible_bp=bp(prediction_mask),
                    evaluation_bp=bp(masks), missing_prediction_bp=bp(windows)-bp(prediction_mask),
                    experimental_mask_removed_bp=bp(prediction_mask)-bp(masks),
                    full_prediction_bins=len(allbins), heldout_prediction_bins=len(bins),
                    rejected_nonfinite_or_partial_records=rejected_records,
                    full_reference_count=len(ref0), heldout_reference_count=len(ref),
                    clipped_reference_pieces=sum(not any(v.ch==r.ch and v.s==r.s and v.e==r.e for r in ref0) for v in ref),
                    reference_width_stats=width_stats(ref), complete_gene_count=len(records),
                    split_counts={k:len(v) for k,v in splits.items()})
    rows, pairs, extra, contexts, shiftrows, cliprows = [], [], [], [], [], []
    fixed = promoter(tss, masks, 500)
    rr, pp = evaluate(fixed, ref, masks, dict(method='promoter_fixed_500bp_radius', budget='fixed', radius_bp=500))
    rows += rr; pairs += pp
    bedwrite(out/'beds/promoter_fixed500.bed', fixed)
    for tag, frozen in calls.items():
        model = intersect(frozen, masks)
        base, radius = match_budget(tss, masks, bp(model))
        random, shifts = rotate(model, masks, 20261031)
        shiftrows += [dict(budget=tag, **v) for v in shifts]
        cliprows.append(dict(budget=tag, before_n=len(frozen), after_n=len(model),
                             before_bp=bp(frozen), after_bp=bp(model),
                             promoter_radius=radius, promoter_bp_delta=bp(base)-bp(model)))
        for name, pred, rad in [('phytoformer_ch11', model, ''), ('promoter_coverage_matched', base, radius), ('circular_shift_seed20261031', random, '')]:
            bedwrite(out/f'beds/{name}_{tag}.bed', pred)
            meta = dict(method=name, budget=tag, radius_bp=rad)
            rr, pp = evaluate(pred, ref, masks, meta)
            rows += rr; pairs += pp
            if name != 'circular_shift_seed20261031':
                for context in ['proximal_2kb', 'distal_2kb', 'TSS_unavailable']:
                    def group(v):
                        d = distance(v, tss)
                        return 'TSS_unavailable' if not np.isfinite(d) else 'proximal_2kb' if d <= 2000 else 'distal_2kb'
                    subset = [v for v in pred if group(v)==context]
                    truth = [v for v in ref if group(v)==context]
                    for q in [0, .5]:
                        m, _ = a.metrics(subset, truth, q)
                        contexts.append(dict(**meta, context=context, criterion=q, **m))
        mr, _ = recovered(model, ref)
        br, _ = recovered(base, ref)
        model_only_bp = bp(model)-a.bp(model, base)['intersection_bp']
        extra.append(dict(budget=tag, model_recovered=len(mr), promoter_recovered=len(br),
                          shared_recovered=len(mr & br), model_only_recovered=len(mr-br),
                          promoter_only_recovered=len(br-mr), neither=len(ref)-len(mr|br),
                          model_only_bp=model_only_bp,
                          shared_prediction_bp=a.bp(model, base)['intersection_bp']))
        print(tag, 'complete', flush=True)

    # Replay old population and inclusive q10 definition; keep apart from held-out comparison.
    historical = asintervals(c.call_percentile(allbins, .1))
    oldcalls = a.bed(OLD/'results/primary.all_prediction_candidates.bed')
    assert sorted((v.ch,v.s,v.e) for v in historical) == sorted((v.ch,v.s,v.e) for v in oldcalls)
    assert len(historical) == 33366 and len(ref0) == 16755
    historical_rows, _ = evaluate(historical, ref0, a.bed(maskpath), dict(method='historical_ch11_genomewide_q10', budget='historical', radius_bp=''))
    assert [r['TP'] for r in historical_rows] == [12715, 5085]
    table(out/'historical_consistency.tsv', historical_rows)
    table(out/'RESULTS.tsv', rows)
    table(out/'matched_pairs.tsv', pairs)
    table(out/'context.tsv', contexts)
    table(out/'model_vs_promoter_recovery.tsv', extra)
    table(out/'random_offsets.tsv', shiftrows)
    table(out/'clipping_and_budget_matching.tsv', cliprows)
    dump(out/'coverage.json', coverage)
    dump(out/'inputs.json', provenance)
    dump(out/'environment.json', dict(python=sys.version, numpy=np.__version__, pyBigWig=pyBigWig.__version__,
                                     platform=platform.platform(), executable=sys.executable,
                                     container_expected_sha256='c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c'))
    print(json.dumps(coverage, indent=2), flush=True)
    print('PASS: fixed analyses and original channel11 counts reproduced', flush=True)


if __name__ == '__main__':
    main()
