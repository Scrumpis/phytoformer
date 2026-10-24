#!/usr/bin/env python3
"""Preserve every run's status; combine only all three complete, disjoint assays."""
import argparse
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

REPO = next(p for p in Path(__file__).resolve().parents if (p / 'finetune/finetune_enformer.py').is_file())


def common_population(frames):
    cols = ['chrom', 'start', 'end', 'category']
    first = frames[0][cols].reset_index(drop=True)
    for frame in frames[1:]:
        if not first.equals(frame[cols].reset_index(drop=True)):
            raise ValueError('Replicates do not share the identical evaluation bins/categories; do not silently compare different populations')


def main(design, out):
    config = json.loads(design.read_text())
    runs = config['runs']
    if len(runs) != 3 or len({r['identifier'] for r in runs}) != 3 or len({r['source_index'] for r in runs}) != 3:
        raise ValueError('Exactly three distinct single-track dataset replicates required')
    out.mkdir(parents=True, exist_ok=False)
    shutil.copy2(Path(__file__), out / 'summarize_replicates.source.py')
    shutil.copy2(design, out / 'replicate_runs.json')
    statuses, manifests = [], []
    for r in runs:
        root = REPO / r['path']
        manifest = json.loads((root / 'run_manifest.json').read_text())
        manifests.append(manifest)
        if manifest['config']['identifier'] != r['identifier'] or manifest['config']['source_index'] != r['source_index']:
            raise ValueError('Replicate identifier/source column mismatch')
        ep = root / 'execution.json'
        state = json.loads(ep.read_text()) if ep.exists() else dict(state='prepared/queued')
        statuses.append(dict(**r, state=state['state'], error=state.get('error', ''), elapsed_seconds=state.get('elapsed_seconds', '')))
    raw_runs = [m['config']['replicates'] for m in manifests]
    if len({s for rr in raw_runs for s in rr}) != sum(map(len, raw_runs)):
        raise ValueError('Underlying SRR overlap between dataset replicates')
    pd.DataFrame(statuses).to_csv(out / 'all_replicate_status.tsv', sep='\t', index=False)
    if not all(s['state'] == 'complete' for s in statuses):
        (out / 'summary.json').write_text(json.dumps(dict(status='incomplete_or_failed_sources', runs=statuses,
                                                       interpretation='No successful-only aggregate or figure generated; all three source outcomes remain visible'), indent=2) + '\n')
        print('Incomplete/failed source runs recorded; aggregate scientific figure withheld')
        return
    frames, metric_frames, enrichment_frames, loci, training = [], [], [], [], []
    hashes = {}
    for r, manifest in zip(runs, manifests):
        root = REPO / r['path']
        for name in ['metrics.tsv', 'enrichment.tsv', 'bins.tsv.gz', 'illustrative_locus.tsv', 'analysis_provenance.json']:
            p = root / 'analysis' / name
            hashes[str(p)] = hashlib.sha256(p.read_bytes()).hexdigest()
        frames.append(pd.read_csv(root / 'analysis/bins.tsv.gz', sep='\t'))
        for destination, filename in [(metric_frames, 'metrics.tsv'), (enrichment_frames, 'enrichment.tsv')]:
            d = pd.read_csv(root / 'analysis' / filename, sep='\t')
            d.insert(0, 'identifier', r['identifier']); d.insert(0, 'replicate', r['replicate'])
            destination.append(d)
        loci.append(pd.read_csv(root / 'analysis/illustrative_locus.tsv', sep='\t'))
        cm = json.loads((root / 'checkpoint_metadata.json').read_text())
        tm = json.loads((root / 'training_summary.json').read_text())
        test = json.loads((root / 'ath_test/summary.json').read_text())
        training.append(dict(replicate=r['replicate'], identifier=r['identifier'],
                             checkpoint_epoch=cm['checkpoint_epoch_one_based'], termination_epoch=tm['termination_epoch_one_based'],
                             validation_poisson_nll=cm['validation_poisson_nll'],
                             test_mean_pearson=test['mean_pearson'], test_mean_spearman=test['mean_spearman'],
                             checkpoint_sha256=cm['checkpoint_sha256']))
    common_population(frames)
    for locus in loci[1:]:
        if not loci[0][['chrom', 'start', 'h3k4me3', 'h3k27me3']].equals(locus[['chrom', 'start', 'h3k4me3', 'h3k27me3']]):
            raise ValueError('Illustrative locus observed signals/coordinates differ between runs')
    metrics = pd.concat(metric_frames, ignore_index=True)
    enrichment = pd.concat(enrichment_frames, ignore_index=True)
    for name, frame in [('cross_species_metrics', metrics), ('chromatin_context_enrichment', enrichment), ('training_and_heldout', pd.DataFrame(training))]:
        for suffix, sep in [('tsv', '\t'), ('csv', ',')]:
            frame.to_csv(out / (name + '.' + suffix), sep=sep, index=False)
    # No selecting successful assays or pooling their bins as independent runs.
    primary = manifests[0]['config']['analysis']['primary_mark_fraction']
    matched = enrichment[(enrichment.model == 'H2A.Z-only') & (enrichment.mark_fraction == primary) &
                         (enrichment.matching == 'promoter_distance_gc') & (enrichment.category.isin(['H3K4me3 only', 'H3K27me3 only']))]
    support = []
    for r in runs:
        sub = matched[matched.replicate == r['replicate']]
        passed = len(sub) == 2 and bool(((sub.mean_difference_low > 0) & (sub.high_enrichment_low > 1) & (sub.matched_fraction >= .8)).all())
        support.append(dict(replicate=r['replicate'], identifier=r['identifier'], both_contexts_pass_gate=passed))
    (out / 'summary.json').write_text(json.dumps(dict(status='complete', created_utc=datetime.now(timezone.utc).isoformat(),
        source_sha256=hashes, n_common_bins=len(frames[0]), support_by_dataset=support,
        datasets_passing=sum(s['both_contexts_pass_gate'] for s in support), dataset_replicates=3,
        gate='Both only-mark categories: mean-difference lower95% block CI>0; high-enrichment lower95% CI>1; shared-support fraction>=0.8',
        interpretation='One output per model is H2A.Z; cross-feature association only. Three different assay datasets are not random-seed replicates. No direct H3K4me3/H3K27me3 prediction or context-discrimination claim; pretraining contribution requires matched controls.'), indent=2) + '\n')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    for name in ['arial.ttf', 'ArialBold.ttf']:
        font_manager.fontManager.addfont(str(REPO / 'plots' / name))
    plt.rcParams.update({'font.family': 'Arial', 'font.size': 6, 'axes.titlesize': 7, 'svg.fonttype': 'none',
                         'pdf.fonttype': 42, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.linewidth': .5})
    colors = ['#3675A9', '#39846B', '#9063A0']
    fig = plt.figure(figsize=(7.2, 3.5))
    grid = fig.add_gridspec(1, 3, width_ratios=[1, 1.15, 1.35], wspace=.6)
    a, b = fig.add_subplot(grid[0]), fig.add_subplot(grid[1])
    for i, r in enumerate(runs):
        d = metrics[(metrics.replicate == r['replicate']) & (metrics.association == 'cross-feature association')]
        for j, mark in enumerate(['h3k4me3', 'h3k27me3']):
            pair = d[d.observed == mark].set_index('model')
            x = j + (i - 1) * .18
            y, ref = pair.loc['H2A.Z-only', 'pearson'], pair.loc['Full 176-track reference', 'pearson']
            a.plot([x, x], [ref, y], color=colors[i], lw=.5)
            a.scatter([x], [y], color=colors[i], s=16, label=f'Track {i+1}' if j == 0 else None)
            a.scatter([x], [ref], edgecolor=colors[i], facecolor='white', s=16, zorder=3)
    a.set(xticks=[0, 1], xticklabels=['H3K4me3', 'H3K27me3'], ylabel='Pearson r (cross-feature)', title='Three single-track adaptations')
    a.tick_params(axis='x', rotation=25); a.axhline(0, color='black', lw=.4)
    a.legend(frameon=False, fontsize=5)
    cats = ['H3K4me3 only', 'H3K27me3 only', 'Both']
    for i, r in enumerate(runs):
        for j, cat in enumerate(cats):
            d = enrichment[(enrichment.replicate == r['replicate']) & (enrichment.mark_fraction == primary) &
                           (enrichment.matching == 'promoter_distance_gc') & (enrichment.category == cat)].set_index('model')
            row = d.loc['H2A.Z-only']; x = j + (i - 1) * .18
            b.vlines(x, row.high_enrichment_low, row.high_enrichment_high, color=colors[i], lw=.6)
            b.scatter([x], [row.high_enrichment], color=colors[i], s=14)
            b.scatter([x], [d.loc['Full 176-track reference', 'high_enrichment']], edgecolor=colors[i], facecolor='white', s=14, zorder=3)
    b.axhline(1, color='black', ls=':', lw=.5)
    b.set(xticks=[0, 1, 2], xticklabels=['H3K4me3\nonly', 'H3K27me3\nonly', 'Both'],
          ylabel='High H2A.Z / matched neither', title='Promoter-distance + GC matched')
    cg = grid[2].subgridspec(4, 1, hspace=.3)
    for j, col in enumerate(['prediction', 'full', 'h3k4me3', 'h3k27me3']):
        ax = fig.add_subplot(cg[j])
        if j < 2:
            for i, d in enumerate(loci):
                ax.plot(d.start / 1e6, d[col].where(d.valid), color=colors[i], lw=.5)
        else:
            ax.fill_between(loci[0].start / 1e6, 0, loci[0][col].where(loci[0].valid), color=['#AA4B59', '#6363A6'][j-2], lw=0)
        ax.set_title(['H2A.Z-only outputs', 'Corresponding full-model H2A.Z', 'Observed H3K4me3', 'Observed H3K27me3'][j], loc='left', fontsize=6, pad=1)
        ax.tick_params(labelsize=5, labelbottom=j == 3)
        ax.set_ylim(bottom=0)
        if j == 3: ax.set_xlabel('scaffold_4 position (Mb); illustrative')
        if j == 0: ax.text(-.22, 1.5, 'c', transform=ax.transAxes, fontsize=8, weight='bold')
    for ax, label in [(a, 'a'), (b, 'b')]: ax.text(-.25, 1.08, label, transform=ax.transAxes, fontsize=8, weight='bold')
    fig.text(.04, -.02, 'Filled: H2A.Z-only model; open: corresponding output of the multi-assay model. Colors identify the three disjoint source datasets.', fontsize=5)
    for suffix in ['svg', 'pdf', 'png']:
        fig.savefig(out / ('Supplement_H2AZ_three_single_track.' + suffix), dpi=300, bbox_inches='tight')
    plt.close(fig)
    print(json.dumps(dict(status='complete', out=str(out), datasets_passing=sum(s['both_contexts_pass_gate'] for s in support))))


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--design', type=Path, required=True); p.add_argument('--out', type=Path, required=True)
    args = p.parse_args(); main(args.design.resolve(), args.out.resolve())
