"""Independently check published statistics from retained numerical sources (level A).

No predictions, inference, fitting, or artwork writes. Run in the model SIF.
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
FIGURES=ROOT/'reproducibility/figures'


def same(actual,expected,tolerance=1e-12):
    if not np.allclose(actual,expected,rtol=0,atol=tolerance,equal_nan=False):
        raise AssertionError((actual,expected))


def main():
    source=FIGURES/'fig1/data'
    observed=pd.read_csv(source/'fig1_pairwise_metrics.tsv',sep='\t')
    shuffled=pd.read_csv(source/'fig1_shuffled_pairwise_metrics.tsv',sep='\t')
    matrices=[]
    for table in [observed,shuffled]:
        assert len(table)==935088 and not table[['pred_idx','targ_idx']].duplicated().any()
        assert set(table.pred_idx)==set(range(5313)) and set(table.targ_idx)==set(range(176))
        assert np.isfinite(table.pearson).all()
        matrices.append(table.pivot(index='pred_idx',columns='targ_idx',values='pearson').to_numpy())
    best=pd.read_csv(source/'fig1_best_matches_by_plant_category.tsv',sep='\t').sort_values('plant_target_index')
    null=pd.read_csv(source/'fig1_shuffled_best_matches.tsv',sep='\t')
    same(matrices[0].max(axis=0),best.best_pearson)
    assert np.array_equal(matrices[0].argmax(axis=0),best.human_pred_index)
    same(matrices[1].max(axis=0),null.shuffled_best_pearson)
    same([np.median(matrices[0]),np.median(best.best_pearson),np.median(null.shuffled_best_pearson)],
         [0.02485463731785468,0.19615490429706514,0.053064570516193])
    source=FIGURES/'fig2/data'
    metrics=pd.read_csv(source/'fig2a_per_track_metrics.tsv',sep='\t')
    paired=pd.read_csv(source/'paired_176_tracks.tsv',sep='\t')
    assert len(metrics)==len(paired)==176 and metrics.identifier.tolist()==paired.identifier.tolist()
    same(metrics.pearson_r,paired.finetuned_pearson)
    same(paired.finetuned_pearson-paired.scratch_pearson,paired.delta_r)
    assert (paired.delta_r>0).all()
    same([metrics.pearson_r.mean(),metrics.pearson_r.median()],[0.7372829224914312,0.748722106218338])
    aggregate=pd.read_csv(source/'fig2b_subset_aggregate_metrics.tsv',sep='\t')
    cells=pd.read_csv(source/'fig2b_subset_cell_metrics.tsv',sep='\t')
    assert len(cells)==42 and len(aggregate)==14
    for row in aggregate.itertuples():
        values=cells[(cells.model_type==row.model_type)&(cells.subset_size==row.subset_size)].sort_values('replicate').median_pearson.to_numpy()
        assert len(values)==row.n_replicate_subsets==3
        same(values,[row.replicate_1_median_pearson,row.replicate_2_median_pearson,row.replicate_3_median_pearson])
        same([np.mean(values),np.std(values,ddof=1),np.std(values,ddof=1)/np.sqrt(3)],
             [row.mean_of_replicate_median_pearson,row.sd_of_replicate_median_pearson,row.se_of_replicate_median_pearson])
    same([paired.scratch_pearson.mean(),paired.delta_r.mean(),paired.delta_r.median()],
         [0.6225478738885034,0.11473504860292781,0.08832001686096191])
    heatmap=pd.read_csv(FIGURES/'fig3/data/heatmap_rows.tsv',sep='\t')
    assert len(heatmap)==176 and heatmap.track_index.nunique()==176
    assert np.isfinite(heatmap[['H3K4me3_correlation','H3K27me3_correlation']]).all().all()
    global_metrics=pd.read_csv(ROOT/'reproducibility/data/fig3/pairwise_metrics.original.csv')
    assert len(global_metrics)==352 and not global_metrics[['pred_idx','targ_idx']].duplicated().any()
    for row in heatmap.itertuples():
        for target,column in [(1,'H3K4me3_correlation'),(0,'H3K27me3_correlation')]:
            values=global_metrics[(global_metrics.pred_idx==row.track_index)&(global_metrics.targ_idx==target)].pearson_raw
            assert len(values)==1
            same(values.iloc[0],getattr(row,column))
    ap=pd.read_csv(ROOT/'reproducibility/analyses/fig3c/reference/CHANNEL_AP.tsv',sep='\t')
    assert len(ap)==294
    print('PASS: Fig1 935088 observed/null cells and 176 maxima; Fig2/ED5 176 paired tracks; 42 subset cells and 14 independent-subset summaries; Fig3a 352 values and Fig3c 294 frozen AP rows')
    print('Scope: saved numerical-source consistency, not raw-input evaluation or model reproduction')


if __name__=='__main__':main()
