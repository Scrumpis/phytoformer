import os
"""Plot-only ED6 renderer extracted from the recorded summary builder.
Reads existing results; never reads genome-wide bins, trains, or re-evaluates.
"""
from pathlib import Path
import argparse,json
import pandas as pd
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from matplotlib_style import export
REPO=next(p for p in Path(__file__).resolve().parents if (p/'plots/fig1_theme.R').is_file())

def main(source,out):
    out.mkdir(parents=True,exist_ok=False)
    runs=json.loads((source/'replicates.json').read_text())
    metrics=pd.read_csv(REPO/'reproducibility/results/h2az/cross_species_metrics.tsv',sep='\t')
    enrichment=pd.read_csv(REPO/'reproducibility/results/h2az/chromatin_context_enrichment.tsv',sep='\t')
    loci=[pd.read_csv(source/r['locus'],sep='\t') for r in runs]
    primary=runs[0]['primary_mark_fraction']
    assert all(r['primary_mark_fraction']==primary for r in runs)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    for name in ['arial.ttf', 'ArialBold.ttf']:
        font_manager.fontManager.addfont(str(Path(os.environ['PHYTOFORMER_ARIAL_DIR']) / name))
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
    a.set(xticks=[0, 1], xticklabels=['H3K4me3', 'H3K27me3'], ylabel='Pearson $r$ (cross-feature)', title='Three single-track adaptations')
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
        if j == 0: c_top = ax
    tag_y = a.get_position().y0 + 1.08 * a.get_position().height
    for ax, label, offset in [(a, 'a', .25), (b, 'b', .25), (c_top, 'c', .22)]:
        bounds = ax.get_position()
        fig.text(bounds.x0 - offset * bounds.width, tag_y, label, fontsize=8, weight='bold')
    fig.text(.04, -.02, 'Filled: H2A.Z-only model; open: corresponding output of the multi-assay model. Colors identify the three disjoint source datasets.', fontsize=5)
    export(fig,out,6,dpi=300)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();main(a.source.resolve(),a.out.resolve())
