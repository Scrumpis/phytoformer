# Corrected Figure 1c: observed and shuffled best matches — 2026-10-04

The preceding `publication_figures_20261004_fig1c_paired_violins_v1/` attempt used the wrong statistic for the corrected intent: category-specific all-pair distributions. Its sandbox render failed and its escalation was interrupted; no full figure exports were present when the correction began. It is abandoned and was not overwritten. This new candidate corrects panel c to compare only target-level observed and shuffled best matches. The canonical Figure 1 and the October 1 candidate remain unchanged.

## Exact inputs and selection

Canonical source directory:
`/mnt/gs21/scratch/john7932/enformer/athaliana/revalidation/figure1_publication_20260904_v7/source_data/`

- Observed: `fig1_best_matches_by_plant_category.tsv`, `best_pearson`, one maximum across 5,313 human outputs for each plant target. Category assignments come from `plant_category` in this same table.
- Shuffled: `fig1_shuffled_best_matches.tsv`, `shuffled_best_pearson`, the maximum over the same 5,313 human outputs after the canonical genomic-window shuffle. Joined to observed metadata on BOTH `plant_target_index` and `plant_identifier`.
- Validation-only for panel c: `fig1_pairwise_metrics.tsv` and `fig1_shuffled_pairwise_metrics.tsv`. Independent group-by maxima reproduce both best-match tables exactly; each full table has 935,088 unique pairs, all 176 targets and all 5,313 outputs. These all-pair distributions are NOT plotted in c. They remain inputs to panel a.

The candidate's `source_data/` files are byte-identical copies of the existing canonical inputs. The null was reused, not regenerated. No new null permutation, correlation calculation, category assignment, inference or best-match selection rule was introduced.

| Display category | Canonical category filter | Observed N | Shuffled N |
|---|---|---:|---:|
| Active histone | Active-associated histone marks | 56 | 56 |
| H2A.Z | H2A.Z | 11 | 11 |
| Accessibility | Accessibility | 64 | 64 |
| Repressive histone | H3K27me3 | 41 | 41 |
| Transcription | Transcription | 3 | 3 |

As before, the Total H3 target is excluded from the five-class panel: 175 observed and 175 shuffled values are plotted; a/b retain 176 targets. `plotted_best_match_values.tsv` records each raw value, target identity, class, layer, and actual plotting coordinates. `best_match_summary.tsv` records medians and other QC summaries. No pooled all-pairs or quantile-dot values occur in these plotted layers.

## Design

Adjacent grouped violins: left gray shuffled maximum, right observed maximum in the established class color. Both sides show all raw points; observed points are more opaque. Deterministic small horizontal offsets improve visibility and do not alter Pearson-r values. Black horizontal bars show medians; no boxplots or extra IQR bars. Two-line category/n labels, Arial, no gridlines, a light zero line, shared y limits −0.02 to 0.45, and the existing panel c key.

Eight density shapes cover the four larger categories × two layers. Gaussian KDE uses common bandwidth 0.025 and 512 evaluation positions, clipped to actual sample extrema; every shape has the same maximum width independent of sample count. Shapes are descriptive smoothing, not uncertainty intervals. For Transcription both sets of three values are shown as raw points and median bars WITHOUT KDE. The observed and shuffled medians/values are unchanged from their source tables.

Only panel c is replaced in the existing assembly geometry; a/b/d generation scripts and assembly dimensions are retained. Full Figure 1 remains 183 × 158 mm (PNG 3242 × 2799). No alternate candidate was generated for this correction.

## Files written

- Full candidate: `Fig1.svg`, `Fig1.pdf`, `Fig1.png`.
- Panel exports: `panels/Fig1c.svg`, `panels/Fig1c.pdf`, `panels/Fig1c.png`; unchanged a/b/d SVG/PDF copies regenerated for verification.
- Code: `code/fig1c_best_match_categories.R` rewritten; `code/render.sh` directs output here; `code/assemble_fig1_vector.R` preserves the parent geometry and removes the previous alternate export. Remaining panel/theme scripts are unchanged copies.
- Provenance/QC: `plotted_best_match_values.tsv`, `best_match_summary.tsv`, `density_qc.tsv`, `horizontal_density_qc.tsv`, `preserved_hashes.json`, `validate.py`, `validation.json`, this audit, and `OUTPUT_SHA256.json`. `source_data/` contains unchanged copies.
- Outside this candidate only the required repository `PUBLICATION_STATUS.md` progress entry was appended.

## Executed validation

`bash publication_figures_20261004_fig1c_best_match_null_v1/code/render.sh`: initial sandbox container extraction failed; approved escalation succeeded with the existing plotting container.

`/mnt/home/john7932/anaconda3/envs/enformer/bin/python publication_figures_20261004_fig1c_best_match_null_v1/validate.py`: PASS. Complete unique pair grids, exact max-selection reproduction, target identity, all 350 plotted values, all 10 medians, transcription without KDE, unchanged canonical/prior-candidate hashes, embedded Arial, a/b/d SVG byte identity, and identical full-figure pixels outside panel c. Full figure PNG visually inspected for class labels, density/point readability and panel balance.

Suggested caption: “For each regulatory class, paired violins compare observed best-match correlations (class colors) with genomic-window-shuffled best matches (gray), applying the same maximum over 5,313 human outputs per plant dataset; points denote individual datasets and bars indicate medians. Transcription (n = 3) is shown without density estimation.”

This plot concerns selected matches and their matched-selection null. The previously calculated all-pair mean/variance separation remains valid for panel a but must not be described as the statistic displayed in this revised c. No statistical error was found; the correction is to the chosen panel-c quantity.
