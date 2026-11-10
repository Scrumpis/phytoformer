"""Structural content/progress checkpoint; deliberately never read filesystem times.

Standard library only. Does not stage, commit, push, touch or run scientific code.
"""
from pathlib import Path
import csv, hashlib, json, subprocess, collections, sys

H=Path(__file__).resolve().parents[1];R=H.parents[1]
PLOT=R/'audit/fig3c_lollipop_redesign_20261110'
AUDIT=R/'audit/fig3c_independent_publication_audit_20261110'

def git(*args):return subprocess.check_output(['git','-C',str(R),*args])
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):h.update(b)
    return h.hexdigest()
def table(name,rows):
    keys=list(dict.fromkeys(k for r in rows for k in r))
    with (H/name).open('w') as f:
        w=csv.DictWriter(f,keys,delimiter='\t');w.writeheader();w.writerows(rows)
def dump(name,data):(H/name).write_text(json.dumps(data,indent=2)+'\n')
def identity(p,role):
    return dict(path=str(p.relative_to(R)),resolved_path=str(p.resolve()),role=role,bytes=p.stat().st_size,
        sha256=digest(p),symlink_target=str(p.readlink()) if p.is_symlink() else '')

def main():
    artifacts=[];checks=[];commit_paths=set()
    for folder,role in [(PLOT,'new publishing-direction figure candidate; WIP, not promoted'),(AUDIT,'independent scientific audit; QUALIFIED GO')]:
        n=0
        for line in (folder/'SHA256SUMS').read_text().splitlines():
            expected,name=line.split('  ',1);p=folder/name
            assert digest(p)==expected,('sealed content changed',p)
            artifacts.append(identity(p,role));commit_paths.add(str(p.relative_to(R)));n+=1
        artifacts.append(identity(folder/'SHA256SUMS',role+'; original package seal'))
        commit_paths.add(str((folder/'SHA256SUMS').relative_to(R)))
        checks.append(dict(package=str(folder.relative_to(R)),files=n,status='PASS'))
    for name,role in [
        ('audit/fig3c_annotation_final_scientific_audit_20261109','earlier AP scientific assessment'),
        ('audit/fig3c_annotation_aware_evaluation_20261109','original annotation-aware evaluation'),
        ('audit/fig3c_peak_precision_recall_20261108','fixed input-controlled interval evaluation'),
        ('audit/fig3c_genomewide_metadata_matched_20261108','source cohort/native coverage'),
        ('audit/fig3c_tss_window_repeat_assessment_20261108','technical proxies/window assessment'),
        ('manuscript/figure3c_annotation_AP_final_candidate_20261109','preceding AP-only artwork'),
        ('manuscript/figure3_candidate_v22','frozen historical Figure3 appearance')]:
        folder=R/name
        for leaf in ['SHA256SUMS','REPORT.md','README.md']:
            if (folder/leaf).is_file():artifacts.append(identity(folder/leaf,role+'; provenance anchor'))
    for rel,role in [
        ('manuscript/FIGURE3_SELECTION.md','unchanged prior selected-artwork record; no promotion of A'),
        ('revalidation/fig3c_enrichment_frozen_style_v26_20261107/Fig3_v26.svg','prior selected combined artwork'),
        ('revalidation/fig3c_enrichment_frozen_style_v26_20261107/Fig3_v26.pdf','prior selected combined artwork'),
        ('CANONICAL_SCIENTIFIC_MANIFEST.json','scientific-lineage registry; historical candidate identities remain distinct'),
        ('docs/FIG3_WORKING_STATE.md','current semantic resume note'),('PUBLICATION_STATUS.md','append-only publication activity log')]:
        if (R/rel).is_file():artifacts.append(identity(R/rel,role))
    table('ARTIFACT_INDEX.tsv',artifacts)
    # Merge verified provenance records; do not silently describe them as fresh raw-file hashes.
    external=collections.defaultdict(lambda:dict(roles=set(),records=set(),bytes=set()))
    record_paths=[AUDIT/x for x in ['INPUT_HASHES.tsv','PROVENANCE_HASHES.tsv','SOURCE_RECORD_HASHES.tsv','RECIPIENT_METADATA_HASH.tsv']]
    record_paths.append(PLOT/'source_data/SOURCE_PROVENANCE.tsv')
    for p in record_paths:
        with p.open() as f:
            for row in csv.DictReader(f,delimiter='\t'):
                key=(row['path'],row['sha256']);e=external[key];e['roles'].add(row.get('role','scientific input'));e['records'].add(str(p.relative_to(R)));e['bytes'].add(row.get('bytes',''))
    table('EXTERNAL_INPUT_INDEX.tsv',[dict(path=p,sha256=h,bytes=';'.join(sorted(v['bytes'])),roles='; '.join(sorted(v['roles'])),
        identity_source_records=';'.join(sorted(v['records'])),verification_scope='recorded prior verified identity; no new large-input rehash in this preservation pass') for (p,h),v in sorted(external.items())])
    # Record source/worktree identity without sorting or selecting by mtime.
    tracked={p for p in git('ls-files','-z').decode().split('\0') if p}
    untracked={p for p in git('ls-files','--others','--exclude-standard','-z').decode().split('\0') if p}
    (H/'GIT_STATUS.txt').write_bytes(git('status','--short','--untracked-files=all'))
    (H/'TRACKED_DIFF.patch').write_bytes(git('diff','--binary','HEAD'))
    (H/'UNTRACKED_PATHS.txt').write_text('\n'.join(sorted(untracked))+'\n')
    source=[];skipped=[];extensions={'.py','.R','.r','.sh','.sb','.slurm','.md','.json','.yaml','.yml','.toml','.txt','.conf'}
    if '--refresh-log' in sys.argv:
        # After the append-only status entry, keep the completed broad snapshot and
        # refresh precisely the changed resume/log documents, avoiding redundant I/O.
        with (H/'SOURCE_STATE.tsv').open() as f:source=list(csv.DictReader(f,delimiter='\t'))
        skipped=json.loads((H/'SNAPSHOT_SUMMARY.json').read_text())['source_state_skipped']
        for row in source:
            if row['path'] in ['PUBLICATION_STATUS.md','docs/FIG3_WORKING_STATE.md']:
                row.update(identity(R/row['path'],row['role']))
    else:
        for rel in sorted(tracked|untracked):
            p=R/rel
            if p.is_relative_to(H) or not p.is_file():continue
            if rel not in tracked and (p.suffix not in extensions or 'render_cache' in p.parts):continue
            if p.stat().st_size>8*1024**2:
                skipped.append(dict(path=rel,reason='larger than8MiB source-state limit; primary scientific inputs/artifacts have separate identities'));continue
            source.append(identity(p,'tracked worktree content' if rel in tracked else 'untracked source/config/document content'))
    table('SOURCE_STATE.tsv',source)
    # Only explicit sealed artifacts; no force-add of incidental render caches/raw inputs.
    commit_paths.update(['docs/FIG3_WORKING_STATE.md','PUBLICATION_STATUS.md'])
    expected=['README.md','COMMIT_COMMANDS.md','COMMIT_PATHS.txt','STATE.json','ARTIFACT_INDEX.tsv','EXTERNAL_INPUT_INDEX.tsv','SOURCE_STATE.tsv',
        'GIT_STATUS.txt','TRACKED_DIFF.patch','UNTRACKED_PATHS.txt','VERIFICATION.json','SNAPSHOT_SUMMARY.json','SHA256SUMS','code/snapshot.py']
    commit_paths.update(str((H/name).relative_to(R)) for name in expected)
    (H/'COMMIT_PATHS.txt').write_text('\n'.join(sorted(commit_paths))+'\n')
    dump('STATE.json',dict(identity_basis='SHA256 bytes + paths + declared semantic role; filesystem times ignored',
        git_branch=git('branch','--show-current').decode().strip(),base_commit=git('rev-parse','HEAD').decode().strip(),
        observed_upstream=git('rev-parse','--abbrev-ref','@{upstream}').decode().strip(),origin=git('remote','get-url','origin').decode().strip(),
        figure_status='WIP; user says probable Fig3 publishing direction; not finished or promoted',
        preferred_candidate=str((PLOT/'figures/Fig3c_A.svg').relative_to(R)),alternative=str((PLOT/'figures/Fig3c_B.svg').relative_to(R)),
        latest_scientific_audit=str((AUDIT/'REPORT.md').relative_to(R)),verdict='QUALIFIED GO; all displayed values verified',
        manuscript_status='unchanged; Results/Methods/Discussion/legend drafts live in independent audit only',
        next_action='author presentation review, then separately authorized figure/manuscript changes; no new optimization campaign',
        commit_push_executed=False,recursive_touch_executed=False,unrelated_source_changes_staged=False))
    dump('SNAPSHOT_SUMMARY.json',dict(source_files_hashed=len(source),source_state_size_limit_bytes=8*1024**2,source_state_skipped=skipped,
        primary_artifact_files_indexed=len(artifacts),recorded_input_identities=len(external),
        note='Source state is an identification snapshot, not a copy/backup of all raw data. Snapshot package excludes itself from SOURCE_STATE to avoid circular identities.'))
    missing=[p for p in sorted(commit_paths) if not (R/p).exists() and p!=str((H/'SHA256SUMS').relative_to(R)) and p!=str((H/'VERIFICATION.json').relative_to(R))]
    assert not missing,missing
    large=[p for p in commit_paths if (R/p).is_file() and (R/p).stat().st_size>=100*1024**2]
    assert not large,large
    dump('VERIFICATION.json',dict(status='PASS',sealed_packages_checked=checks,commit_paths=len(commit_paths),
        no_commit_file_over100MiB=True,commit_path_missing=missing,staging_area_empty=not git('diff','--cached','--name-only').strip(),
        no_use_of_filesystem_times=True,scientific_recalculation=False))
    print(json.dumps(dict(status='PASS',packages=checks,source_files=len(source),recorded_inputs=len(external),commit_paths=len(commit_paths))))

if __name__=='__main__':main()
