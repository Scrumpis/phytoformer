# Figure 3c: matching top-axis title

Starting candidate: `audit/fig3c_micro_polish_20261112/`, commit082fe3b.
Only change: add `Average precision` below the upper AP axis, centered at local
x105/y163.11pt, matching the lower title's Arial6pt style and15.11pt axis offset.
All other SVG objects/attributes and every numerical value are identical, including
panel a/b, b-label alignment and lower-title anchor. Existing figures are preserved.
This is a new review candidate, not a manuscript-artwork promotion.

Outputs: `figures/Fig3.{svg,pdf,png}` and standalone `figures/Fig3c.{svg,pdf,png}`.
SVG text is editable; PDFs remain vector; PNGs are450dpi. Source snapshots and
SHA256 identities are in source_data/INPUTS.json; existing renderer changed by
one text insertion plus its status message (RENDERER_UPDATE.diff). Final structural
verification proves removal of the added title restores both prior SVGs exactly.
Text bounds show no clipping/collisions; actual PDF extraction/document checks
pass. Full assembled150dpi PDF preview inspected: title matches, adequate room
before lower assay, no other layout change. No statistical reevaluation performed.
Prior package70-file content seal passes. SHA256SUMS records this package without
reliance on filesystem timestamps.

## Exact commands and outcomes

From repository root, preflight PASS:
`python -B analysis_records/20261022/verify_record.py` (72reviewed files);
`python -B tools/validate_repository_structure.py` (2083hashes,958local not requested,
33caches excluded).

Fresh SIF hash from `sha256sum /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif`:
`c10042e841c4025460f9546a1b7def87d50baaaf32637c504898898dc365ca0c`.

```sh
singularity exec --cleanenv --env PYTHONDONTWRITEBYTECODE=1,OPENBLAS_NUM_THREADS=1,OMP_NUM_THREADS=1 /mnt/gs21/scratch/john7932/test_phytoformer/enformer-pytorch.sif python -u audit/fig3c_top_axis_title_20261112/code/build.py > audit/fig3c_top_axis_title_20261112/logs/build.log 2>&1
FONTCONFIG_FILE=/mnt/gs21/scratch/john7932/test_phytoformer/phytoformer/plots/fontconfig-phytoformer.conf PYTHONDONTWRITEBYTECODE=1 python -B audit/fig3c_top_axis_title_20261112/code/render.py > audit/fig3c_top_axis_title_20261112/logs/render.log 2>&1
python -B audit/fig3c_top_axis_title_20261112/code/verify.py > audit/fig3c_top_axis_title_20261112/logs/verification.log 2>&1
python -B audit/fig3c_top_axis_title_20261112/code/inspect_pdf.py --rasters > audit/fig3c_top_axis_title_20261112/logs/pdf_inspection.log 2>&1
```

All exit0. Build uses verified SIF; export uses existing documented secondary
native librsvg/Cairo/Fontconfig route. Native verify is standard-library XML/hash/
bounds structural inspection, not numerical science computation. Renderers refuse
to overwrite existing outputs; reproduce in a fresh output copy. Seal/verify:

```sh
python -B audit/fig3c_top_axis_title_20261112/code/seal.py
python -B audit/fig3c_top_axis_title_20261112/code/seal.py --verify
```

No remaining blocker. Next action: author reviews updated figure. No push.
