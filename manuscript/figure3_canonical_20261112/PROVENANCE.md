# Exact-copy canonical freeze

User approved the final Figure3 at source commit `1d1bb795e0085a9279b914cf8c637862c661b425`.
All6artwork files are copied byte-for-byte from
`audit/fig3c_top_axis_title_20261112/figures/`. No builder or export tool was run
for this promotion; the approved PDF/PNG/SVG bytes are the frozen deliverables.
`FREEZE.json` records source/destination hashes and the independent scientific
audit references. `source_data/MANIFEST_BEFORE_FREEZE.json` preserves the complete
prior registry, including the old3c scientific entry and v22 artwork decision.
Prior selected-artwork pointer text is also preserved, as are all earlier packages.

Panels a/b keep their existing scientific lineage and approved visual content.
Panel c now has annotation-aware AP as its primary scientific entry, superseding
top-q enrichment for main Figure3. This records the already audited/user-approved
change; no new scientific evaluation or selection was performed during the freeze.
The upstream independent audit is numerical authority, while the source candidate
contains exact renderer source, theme snapshot, verified outputs and render logs.

Reproduction source: `audit/fig3c_top_axis_title_20261112/code/build.py` and
its README/runtime records, bound by that package's committed SHA256SUMS.
Reproduce only into a new directory. Do not rebuild or reseal this frozen package.
Native standard-library verification: `python -B manuscript/figure3_canonical_20261112/code/verify_freeze.py`.
