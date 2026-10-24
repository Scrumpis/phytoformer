from pathlib import Path
import json,hashlib
import pandas as pd
r=Path(__file__).resolve().parents[1]
h=json.loads((r/'input_hashes.json').read_text())
assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==v for p,v in h.items())
can=Path('/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7')
for name in ['Fig1a.svg','Fig1b.svg','Fig1d.svg']:
 assert (r/'panels'/name).read_bytes()==(can/'panels'/name).read_bytes(),name
for p in (can/'source_data').iterdir():assert p.read_bytes()==(r/'source_data'/p.name).read_bytes()
e=json.loads((r/'effect_sizes.json').read_text())
def table(name):
 d=pd.read_csv(r/name,sep='\t');return '| '+' | '.join(d.columns)+' |\n|'+ '|'.join(['---']*len(d.columns))+'|\n'+'\n'.join('| '+' | '.join(str(v) if not isinstance(v,float) else format(v,'.12g') for v in row)+' |' for row in d.itertuples(index=False,name=None))
text='''# Figure 1 collaborator candidate, 2026-09-14 v1

Candidate only; canonical Figure 1 and all other figures preserved.
Branch publication-audit-hpc; base commit 11bb642ebe9b1d897c22149f474cad4e9004e0fc.

## Scope and provenance

The scientific question is whether complete category-wise zero-shot correlation distributions differ from the genomic alignment null, and how the overall distributions differ in mean and variance. No training, inference, new shuffle, category inference, or existing significance analysis was repeated.

Canonical parent: `/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7`.
All source_data files are copied byte-for-byte; input_hashes.json records exact absolute paths and SHA-256 hashes. The operative inputs are fig1_pairwise_metrics.tsv, fig1_shuffled_pairwise_metrics.tsv, fig1_best_matches_by_plant_category.tsv and fig1_shuffled_best_matches.tsv. Binary identity checks use fig1_pearson_matrix.npy and publication_audit/fig1a_zero_spike/empirical_null_pearson_matrix.npy. Panel d reuses fig1d_track_values.tsv. figure1_source_manifest.json preserves the upstream lineage.

Previously audited lineage: canonical human-head Enformer predictions on TAIR10, 46 held-out windows, 896 bins of 128 bp per window (41,216 bins per track); canonical dataset dataset_403c3e65774b1253, sum/scale1 soft clipping ATAC256/CAGE64/ChIP608. Pearson correlations compare 5,313 human outputs with 176 plant targets. The null permutes complete 896-bin target windows with a single derangement, seed 20260903, preserving within-window structure. Upstream checkpoint and data hashes remain recorded in the copied manifest; model/data lineage was not re-audited or regenerated for this focused update.

## Verification and discrepancies

PASS: unique complete 176 × 5,313 pairs in each TSV, finite values, exact TSV/binary equality, exact observed maxima and selected channel identities, exact shuffled maxima, unique plant identifiers and matched indices. Five category memberships are copied directly from the canonical table; counts are 56/11/64/41/3. Only the previously excluded total-H3 track SRR9119433_avg2 is absent from panel c (175 targets), while overall summaries retain all 176.

Panel a observed median 0.02485463731785468; null median -0.000041616247800827535. Panel b observed median 0.19615490429706514; max-selected null median 0.05306457051619304. Observed maxima exceed paired null maxima for 164/176 (93.1818%); 157/176 (89.2045%) exceed 0.1. Category best-hit medians reproduce the manuscript rounding. No numerical discrepancy was found. Existing category permutation/adjusted comparisons were not rerun or changed.

Independent protections: paired-block moment calculations were checked against six directly expanded pooled arrays; an analytic fixture checks inclusion of between-track variance. All original source/artwork hashes remain unchanged. New panels a, b and d SVGs are byte-identical to their canonical counterparts. The renderer is an isolated copy of the canonical assembler/theme/panel scripts; only panel c is replaced.

## Overall statistics

Population SD and variance (ddof=0) describe the complete plotted finite distributions; quantiles use linear interpolation. Fractions use strict greater-than thresholds.

'''+table('overall_statistics.tsv')+'\n\n## Effect sizes and uncertainty\n\n'+json.dumps(e,indent=2)+'''

Paired target-track block bootstrap, 10,000 replicates, seed 20260914, percentile 95% intervals. Each sampled target retains all 5,313 outputs and its matched shuffled block. First and second block moments give pooled variance including between-target variation without allocating 9 billion bootstrap values. All 176 targets are eligible. No independent-correlation test/bootstrap or new P value was used. These intervals are conditional on this one shuffled matrix and the fixed human outputs; they do not represent uncertainty over shuffle realizations or independent studies. Targets may share biological/study dependence beyond this block definition.

## Categories

'''+table('category_statistics.tsv')+'''

Full per-target observed and shuffled best-match distributions are retained in target_qc.tsv, including the explicit total-H3 exclusion metadata. The null maximum is a diagnostic only, not a fourth plotted distribution.

## Visual change

Panel c shows left-to-right shuffled null (gray), total observed (blue), and observed best hits (existing category colors), using offset densities on one Pearson-r axis. Densities use all values, a common absolute Gaussian bandwidth 0.008, 1,024 evaluation points, trim at the actual extrema, and independent equal maximum widths. Width therefore does not encode sample size. Black bars mark medians. Transcription best hits remain three points and a median, without a KDE. Counts and pair-versus-track units are explicit. Gridlines are off; category order, Arial 5–7 pt type, 183 × 158 mm full-figure size, and panel layout follow the canonical pipeline. Panels a/b/d are unchanged.

Outputs: Fig1.svg, Fig1.pdf, Fig1.png; individual candidate panel panels/Fig1c.svg and panels/Fig1c.pdf. Full-precision values are in TSV/JSON files, with all bootstrap replicates retained.

## Commands and validation

Executed successfully:
- `/mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_figures_20260914_fig1_collaborator_v1/code/prepare.py`
- `bash publication_figures_20260914_fig1_collaborator_v1/code/render.sh` (existing plotting SIF; sandbox attempt failed at container extraction, approved external retry succeeded).
- `/mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_figures_20260914_fig1_collaborator_v1/code/report.py` (source preservation and unchanged-panel byte checks).

No unrelated scientific tests or GPU/HPC jobs were needed. Smallest next action: collaborator visual review; canonical promotion is not performed.

## Manuscript-ready addition

'''+f'The observed all-pairs correlations had a higher mean than the genomic-window-shuffled correlations (0.0298370 versus 0.00110668; Δmean = {e["delta_mean"]:.7f}, paired target-block bootstrap 95% CI {e["delta_mean_ci"][0]:.7f}–{e["delta_mean_ci"][1]:.7f}) and greater variance (0.00276351 versus 0.000177477; variance ratio {e["variance_ratio"]:.4f}, 95% CI {e["variance_ratio_ci"][0]:.4f}–{e["variance_ratio_ci"][1]:.4f}).\n'
(r/'AUDIT.md').write_text(text)
print('PASS: canonical sources/artwork unchanged; panels a/b/d byte-identical; report written.')
