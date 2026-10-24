# Proposed recovered Figure 2 — not yet canonical

Saved finalized September scratch-overlay SVG, with only two Observed→Measured
text substitutions. All other SVG bytes and all source metrics unchanged.
SVG is authoritative for geometry; PDF/450-dpi PNG are existing-renderer exports.
See audit/figure2_recovery_20261012/REPORT.md, recovery_validation.json,
raster_validation.json and export_validation.json. Canonical frozen outputs
remain untouched pending explicit user visual approval.

Recovery: python3 -B audit/figure2_recovery_20261012/recover.py (requires absent output directory).
Export: env -u LD_LIBRARY_PATH /usr/bin/python3 -B publication_figures_20261012_fig2_recovered_measured_v1/export_formats.py
