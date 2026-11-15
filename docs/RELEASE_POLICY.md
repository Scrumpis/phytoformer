# Release policy and candidate notes

This checkout is release preparation, not an asserted v0.1.0 release. Local tags were empty at inspection.
The owner plans to open GitHub and the existing private data/model record at preprint submission.
No source, image or data publication is automated by the prepared workflows.

Use semantic versions for reviewed software interfaces. Record the source commit, exact commands,
artifact manifest hashes and environment identities for every release. Corrected scientific results require
a separate approval/provenance record even when the software change is small. A new image build is a
release candidate until tested against the intended workflow; it is not the historical publication runtime.

Candidate changes in this task: concise stage guides; current figure routing; source-only CI;
artifact identity verification with corruption/path-boundary tests; container build-only workflow;
owner-approved Apache2.0 and third-party boundaries; data/container plans; private submission snapshot.
No scientific implementation, checkpoint, dataset, statistic or figure was changed.

Before a public release, close the [release gate](release_preparation_20261114/PUBLIC_RELEASE_GATE.md):
review Git history/private content and fonts, verify public data access and DOI type, build/test intended
images, validate scientific tests inside them, review citation authors, and verify a clone with only public
artifacts. Then the owner can approve a concrete release. This task creates no tags, commits or uploads.

[CITATION.cff](../CITATION.cff) uses a conservative collective software credit rather than assigning all
manuscript authors to software authorship. Authors should approve named software contributors and paper
citation metadata before release. The private DOI is not asserted as an independently verified software DOI.

The existing canonical GitHub repository retains its development history after a verified,
font-binary-only history update. `dev` is the development branch; `main` remains the default
for validated releases. Both start at cleaned commit `13842b5`. The obsolete audit branch is retired.
Do not merge old-history clones into either branch. Standalone font programs and the two artwork
rights holds remain excluded from review exports. This does not establish that old GitHub objects
or archives are inaccessible. The repository remains private pending the release gate.
Supported HPC bounded validation passed; new release-image builds/tests remain pending.
