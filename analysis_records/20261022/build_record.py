#!/usr/bin/env python3
"""Archive small reviewed result tables; leave raw data/predictions/checkpoints local."""
from pathlib import Path
import hashlib,json,shutil

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(8<<20),b''):h.update(b)
    return h.hexdigest()
def main():
    manifest=OUT/'RECORD_MANIFEST.json'
    if manifest.exists():raise FileExistsError(manifest)
    rows={}
    def copy(source,destination):
        src=ROOT/source;dst=OUT/destination
        if dst.exists():raise FileExistsError(dst)
        if src.stat().st_size>5_000_000:raise ValueError('Only small documentation tables may be archived')
        dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
        rows[destination]={'original':source,'sha256':sha(src),'bytes':src.stat().st_size}
        assert sha(dst)==rows[destination]['sha256']
    hz='experiments/h2az_only/runs/three_single_track_summary_v1'
    for n in ['summary.json','all_replicate_status.tsv','training_and_heldout.tsv','cross_species_metrics.tsv','chromatin_context_enrichment.tsv','replicate_runs.json']:
        copy(f'{hz}/{n}',f'h2az/{n}')
    fu='experiments/full176_seed_repeats/runs/seed41_42_43_summary_v1'
    for n in ['summary.json','seed_metrics.tsv','per_track_seed_metrics.tsv','all_seed_status.tsv']:copy(f'{fu}/{n}',f'full176/{n}')
    for n in ['all_logged_runs.tsv','fine_tuning_summary.tsv','provenance.json','Supplementary_runtime_table.md']:
        copy(f'{fu}/runtime_inventory/{n}',f'runtime/{n}')
    ds='revalidation/fig1_donor_structure_20261022'
    for n in ['human_annotations.tsv','plant_annotations.tsv','exact_assay_mapping.tsv','human_class_counts.tsv','plant_class_counts.tsv','reproduction.json','correspondence.json','transfer_matrices.tsv','per_target_donor_class.tsv','balanced_transfer.tsv','balanced_pairwise_contrasts.tsv','balanced_correspondence.tsv','balanced_per_target.tsv','topk_composition.tsv','winner_assignments.tsv','individual_donor_influence.tsv','donor_profile_similarity.tsv','descriptive_decomposition.json','provenance.json']:
        copy(f'{ds}/results_v2/{n}',f'fig1/{n}')
    for n in ['remove_five_influential_outputs.tsv','fine_plant_mark_sensitivity.tsv','window_sensitivity_per_target.tsv','window_sensitivity_summary.tsv','provenance.json']:
        copy(f'{ds}/robustness_v1/{n}',f'fig1/robustness/{n}')
    for name in ['primary_seed42_bf16_v3','singletrack_rep2_idx38_bf16_v1','singletrack_rep3_idx99_bf16_v1']:
        for n in ['training_summary.json','checkpoint_metadata.json','execution.json','run_manifest.json','analysis/analysis_provenance.json','analysis/interpretation.json','analysis/categories.tsv','analysis/thresholds.tsv']:
            copy(f'experiments/h2az_only/runs/{name}/{n}',f'h2az/provenance/{name}/{n}')
    for name in ['seed41_fp16_canonical_v1','seed43_fp16_canonical_v1']:
        for n in ['training_summary.json','execution.json','run_manifest.json','evaluation/provenance.json','evaluation/summary.json']:
            copy(f'experiments/full176_seed_repeats/runs/{name}/{n}',f'full176/provenance/{name}/{n}')
    manifest.write_text(json.dumps({'status':'current reviewed analyses; not automatic manuscript promotion','analyses_date':'2026-10-22 America/Detroit; completed 2026-10-23 UTC','files':rows,'large_artifacts':'Retained at original run paths; not committed. No raw genomic data, checkpoints, predictions, runtime logs or neural tensors copied.'},indent=2)+'\n')
    print(f'Archived and hash-checked {len(rows)} small result/provenance files')
if __name__=='__main__':main()
