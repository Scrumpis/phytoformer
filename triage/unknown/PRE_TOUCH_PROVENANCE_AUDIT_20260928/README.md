# Pre-touch provenance snapshot — 2026-09-28

Read PROJECT_VERSION_SNAPSHOT_PRE_TOUCH_20260928.md and
FIG1C_VERSION_HISTORY_PRE_TOUCH_20260928.md. The all_files TSV stores original
nanosecond epoch mtimes AND UTC ISO strings; the directories TSV preserves directory
times. These table values, not the audit files' own mtimes, preserve chronology.

Scope: 10 related Phytoformer/Enformer SCRATCH roots, recorded in scan_metadata.json.
58,411 files and 5,297 directories, no scan errors. Unrelated projects and paths
outside scope are not covered. No symlinks were found in the scoped scan.
This is provenance protection, not a full model/raw-data backup.

All original file sizes/mtimes/ctimes and Git state are unchanged. Strict metadata
verification flagged two tool-associated directory mtime/ctime changes (.codex,
.agents) and normal access-time changes; original/post times are retained.
No audit command explicitly set timestamps or modified any existing project file.
See final_validation.json (raw REVIEW) and final_assessment.json (qualified PASS).
Existing PUBLICATION_STATUS.md was copied, NOT updated.

The initial SQL TSV exporter needed a directory-filter correction; final TSVs were
regenerated from the unchanged metadata DB by finalize_inventory.py and independently
validated. scan_metadata.json records the correction; original mtimes were not
rescanned/substituted. Scripts/run logs preserve the commands actually executed.

FINAL DELIVERY: PRE_TOUCH_PROVENANCE_AUDIT_20260928_FINAL.tar.gz
with FINAL_ARCHIVE_SHA256.txt and FINAL_PACKAGE_VALIDATION.json. The archive includes
FINAL_SHA256SUMS for the payload. It cannot include its own hash or the subsequent
package validation; retain those adjacent files with it. The earlier archive without
_FINAL is an intermediate, superseded by the clarified final package.

Copy the final archive and its two adjacent records to non-SCRATCH storage and
verify the archive checksum there BEFORE relying on the snapshot after touch/purge.
No off-SCRATCH copy was made, respecting the allowed-write scope of this task.
