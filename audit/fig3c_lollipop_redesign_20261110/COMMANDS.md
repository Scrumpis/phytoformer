# Reproduction and actual checks

2026-11-10; repository `/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer`; branch `main`, commit `e702a2d6116b4c99da7ce6fb64e47a86949a9752`. New-only directory: `audit/fig3c_lollipop_redesign_20261110/`, plus the required appended PUBLICATION_STATUS.md entry. Existing manuscript, all prior figures/predictions/analyses and dirty work preserved. No commit/promotion, browser locus, inference, peak calling, fit, threshold/window optimization, installation, download or scheduler job.

Read AGENTS, audit/reproduction skills, publication status/audit/local paths, current routing/readiness/manifest and container map. Read latest annotation/final audits and code, fixed-reference peak audit and later validation, earlier95-window definitions, old nested reference-informed prioritization and source-only reports. Exact scientific/style input paths and hashes are in SOURCE_PROVENANCE.tsv. No external literature claim or new literature search is needed for this source-bound redesign.

## Runtime and structural route

```bash
sha256sum /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif > audit/fig3c_lollipop_redesign_20261110/logs/runtime.sha256
python -B analysis_records/20261022/verify_record.py
python -B tools/validate_repository_structure.py
```

PASS: documented Enformer analysis SIF SHA256 `c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c`;72 reviewed result/provenance files;2,083 relocated hashes,958 local artifacts not requested,33 caches excluded. Native Python is used only for this explicitly documented structural validation; figure/source calculations use the verified SIF. This is a cached-result rendering/audit boundary, not updated-Dockerfile release validation or full biological reproduction.

## Source audit and rendering

From repository root:

```bash
singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u audit/fig3c_lollipop_redesign_20261110/code/prepare.py > audit/fig3c_lollipop_redesign_20261110/logs/prepare.log 2>&1
singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u audit/fig3c_lollipop_redesign_20261110/code/plot.py > audit/fig3c_lollipop_redesign_20261110/logs/plot.log 2>&1
```

Both exit0. Preparation freshly verifies five protected package seals, exactly rebuilds1,346,562 annotation-only nearest-TSS scores, checks synthetic constant-width examples−1000/−687.5 without labels, and records four actual annotation/phase/coverage examples. No AP or interval outcome was re-fitted/re-selected.18 frozen metric rows are extracted; all displayed AP and P/R means agree with their saved source-group aggregation and later unfiltered-baseline reproduction.

The first two layouts are preserved under `attempts/initial_layouts/`, including script, source/geometry/bounds and SVG/PDF/PNG outputs. Final styling moves numeric labels consistently to the right with an invisible white text background so the nearby null cannot strike through the0.1781 label, and names the dashed line an AP *reference* rather than an exact empirical random-ranking result. Source values, plot geometry, populations and layout dimensions did not change. Final render:

```bash
singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u audit/fig3c_lollipop_redesign_20261110/code/plot.py > audit/fig3c_lollipop_redesign_20261110/logs/plot.final.log 2>&1
```

Exit0; both layouts183×132mm; editable SVG, vector PDF and450dpiPNG. Scripts refuse already generated plot/source files; replay in a fresh candidate directory. Approved direct SIF execution, CPU/single numerical thread; no automatic-review rejection or host scientific fallback.

The label-refined exports and their validation are additionally preserved under `attempts/label_refinement/`. A final styling-only render applies the explicitly requested0.25pt hairlines to lollipop stems/nulls, with geometry and numbers unchanged:

```bash
singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u audit/fig3c_lollipop_redesign_20261110/code/plot.py > audit/fig3c_lollipop_redesign_20261110/logs/plot.hairlines.log 2>&1
```

Exit0. The PDF inspection commands and final verifier below were repeated on these delivered exports; earlier label-refinement validation also remains preserved. No scientific stage was repeated.

## Actual-PDF and final-size inspection

Native Poppler is used only for artifact inspection:

```bash
for layout in A B; do
  pdffonts "audit/fig3c_lollipop_redesign_20261110/figures/Fig3c_$layout.pdf" > "audit/fig3c_lollipop_redesign_20261110/logs/$layout.pdffonts.txt"
  pdfinfo "audit/fig3c_lollipop_redesign_20261110/figures/Fig3c_$layout.pdf" > "audit/fig3c_lollipop_redesign_20261110/logs/$layout.pdfinfo.txt"
  pdfimages -list "audit/fig3c_lollipop_redesign_20261110/figures/Fig3c_$layout.pdf" > "audit/fig3c_lollipop_redesign_20261110/logs/$layout.pdfimages.txt"
  pdftoppm -r 72 -png -singlefile "audit/fig3c_lollipop_redesign_20261110/figures/Fig3c_$layout.pdf" "audit/fig3c_lollipop_redesign_20261110/verification/$layout.print_72dpi"
  pdftoppm -r 180 -png -singlefile "audit/fig3c_lollipop_redesign_20261110/figures/Fig3c_$layout.pdf" "audit/fig3c_lollipop_redesign_20261110/verification/$layout.detail_180dpi"
done
singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u audit/fig3c_lollipop_redesign_20261110/code/verify.py > audit/fig3c_lollipop_redesign_20261110/logs/verify.log 2>&1
singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u audit/fig3c_lollipop_redesign_20261110/code/verify.py > audit/fig3c_lollipop_redesign_20261110/logs/verify.final.log 2>&1
git diff --check
```

All exit0. Actual183mm PDF page dimensions checked;72dpi publication-size and180dpi detail rasters visually inspected for both layouts. No clipped content, text collisions, dot/number collisions or through-label reference lines. Exact numeric/source checks PASS:26 displayed values across A/B,50 SVG line/dot coordinates,8 bar geometries. PDF embeds regular/bold Arial CID TrueType with no Type3/raster objects; SVG text stays editable. Text sizes5/5.5/6/7pt with8pt panel letter, no text<5pt. `A_TEXT_BOUNDS.json`/`B_TEXT_BOUNDS.json` contain final-size text rectangles; automatic pairwise collision and page-bound checks pass. No error bars or significance tests.

Final verification also rechecks every SOURCE_PROVENANCE hash and protected seals: final annotation audit29 entries, annotation evaluation408, fixed-peak audit423, whole-window/proxy audit195, previous final-candidate figure31. All unchanged. `verification/FINAL_VALIDATION.json` is the definitive scope record; no full pytest/GPU/weights/raw-read or fresh biological validation claimed.

## Checksum inventory

From the new candidate directory, byte hashing only:

```bash
rg --files --hidden --no-ignore -0 -g '!SHA256SUMS' -g '!render_cache/**' -g '!**/__pycache__/**' | sort -z | xargs -0 sha256sum > /tmp/phyto_fig3c_lollipop_sums
mv /tmp/phyto_fig3c_lollipop_sums SHA256SUMS
sha256sum --quiet -c SHA256SUMS
```

Recommended A is a candidate for user review, not an automatic replacement or promotion. No figure-generation blocker remains. Scientific limits and the decision not to import favorable incompatible interval numbers are stated in AUDIT.md and LEGEND.md. No further analyses are required for this redesign.
