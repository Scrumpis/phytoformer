"""Seal the explicitly user-approved recovery; preserve every prior package."""
from pathlib import Path
import hashlib, json, shutil

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'publication_figures_20261012_fig2_recovered_measured_v1'
DEST = ROOT / 'manuscript/figure2_canonical_20261012'
def record(p):
    return dict(path=str(p.relative_to(ROOT)), sha256=hashlib.sha256(p.read_bytes()).hexdigest(), bytes=p.stat().st_size)
def write(p, data):
    p.write_text(json.dumps(data, indent=2)+'\n')

def main():
    for line in (SOURCE/'SHA256SUMS').read_text().splitlines():
        h, rel = line.split('  ',1)
        assert hashlib.sha256((SOURCE/rel).read_bytes()).hexdigest() == h, rel
    assert record(SOURCE/'Fig2.svg')['sha256'] == '14565e97915943b38ee1b66f08b8cba21685d894edb689d0a80c2b46400786d8'
    assert not DEST.exists(), 'Never overwrite a frozen package'
    shutil.copytree(SOURCE, DEST)
    approval = 'User: That Fig 2 is perfect in the proposed final files of 5. Freeze that and make sure it stays canonical manuscript version.'
    contract_path = ROOT/'revalidation/figure2_publication/CANONICAL_NATURE_PLANTS_FIG2.json'
    shutil.copy2(contract_path, DEST/'previous_canonical_manifest.json')
    shutil.copy2(ROOT/'CANONICAL_SCIENTIFIC_MANIFEST.json', DEST/'previous_scientific_manifest.json')
    shutil.copy2(ROOT/'publication_figures_20260910_scratch_comparison/code/fig1_theme.R', DEST/'code/fig1_theme.R')
    # Export script must resolve the existing font configuration from new location.
    p=DEST/'export_formats.py'
    p.write_text(p.read_text().replace("ROOT.parent/'plots/fontconfig-phytoformer.conf'", "ROOT.parents[1]/'plots/fontconfig-phytoformer.conf'"))
    write(DEST/'FREEZE.json', dict(status='FROZEN_USER_APPROVED', approval=approval,
        approved_source=str(SOURCE), scientific_authority='CANONICAL_SCIENTIFIC_MANIFEST.json',
        expected_series=['Fine-tuning','Scratch training'], tracks_per_distribution=176,
        overwrite_policy='New candidate directory and explicit approval required before replacement',
        historical_packages=['manuscript/figure2_canonical_20261004','publication_figures_20260910_scratch_comparison']))
    (DEST/'README.md').write_text('# Frozen canonical manuscript Figure 2 — 12 October 2026\n\nUser-approved recovered scratch-overlay figure, with Measured in panel c.\nExact approved SVG/PDF/450-dpi PNG and input tables copied without regeneration.\nAuthority: CANONICAL_SCIENTIFIC_MANIFEST.json. Fine-tuning and scratch-training\ndistributions (176 each) are mandatory. Previous versions preserved.\nRun verify_freeze.py before use. Never overwrite; explicit user approval is\nrequired to replace this artwork. Provenance: FREEZE.json and recovery_validation.json.\n')
    shutil.copy2(ROOT/'audit/figure2_recovery_20261012/check_artwork.py', DEST/'code/check_artwork.py')
    (DEST/'verify_freeze.py').write_text('''from pathlib import Path
import hashlib, json, importlib.util
p=Path(__file__).resolve().parent
for line in (p/'SHA256SUMS').read_text().splitlines():
    h,rel=line.split('  ',1)
    assert hashlib.sha256((p/rel).read_bytes()).hexdigest()==h,rel
spec=importlib.util.spec_from_file_location('qc',p/'code/check_artwork.py')
qc=importlib.util.module_from_spec(spec);spec.loader.exec_module(qc)
data=(p/'Fig2.svg').read_bytes();qc.check(data,data,figure2=True)
assert json.loads((p/'FREEZE.json').read_text())['status']=='FROZEN_USER_APPROVED'
print('PASS: frozen hashes, mandatory panels/series/medians, user approval')
''')
    (DEST/'SHA256SUMS').write_text(''.join(record(p)['sha256']+'  '+str(p.relative_to(DEST))+'\n' for p in sorted(DEST.rglob('*')) if p.is_file() and p.name!='SHA256SUMS'))
    mpath=ROOT/'CANONICAL_SCIENTIFIC_MANIFEST.json';m=json.loads(mpath.read_text())
    old='manuscript/figure2_canonical_20261004';new=str(DEST.relative_to(ROOT))
    def relocate(v):
        if isinstance(v,dict):
            if isinstance(v.get('path'),str) and v['path'].startswith(old+'/'):
                return record(ROOT/v['path'].replace(old,new,1))
            return {k:relocate(x) for k,x in v.items()}
        if isinstance(v,list):return [relocate(x) for x in v]
        return v
    for panel in ['2a','2b','2c']:
        v=relocate(m['panels'][panel]);v['historical_superseded'].append(old)
        v['assembly_script']=record(DEST/'code/assemble_fig2_vector.R')
        v['artwork_edit_script']=record(ROOT/'audit/figure2_recovery_20261012/recover.py')
        v['artwork_export_script']=record(DEST/'export_formats.py')
        v['current_script_note']='Frozen September scratch-overlay assembler plus exact Observed→Measured SVG edit; do not use August-only generator for manuscript artwork'
        v['generation_script_hashes']['plots/assemble_fig2_vector.R']=v['assembly_script']['sha256']
        v['provenance_evidence']='User-approved recovery; '+new+'/FREEZE.json and audit/figure2_recovery_20261012/REPORT.md'
        v['artwork_status']='FROZEN_USER_APPROVED';v['final_figure']=[record(DEST/('Fig2.'+ext)) for ext in ['svg','pdf','png']]
        m['panels'][panel]=v
    a=m['panels']['2a'];a['analysis']='Matched 176-track held-out Pearson distributions: fine tuning versus scratch training'
    a['input_results'].append(record(DEST/'source_data/paired_176_tracks.tsv'))
    a['input_results'].append(record(DEST/'histogram_bins.tsv'))
    a['statistics']['scratch']=json.loads((DEST/'statistics.json').read_text())
    a['scratch_model']={'sha256':'5f2ec399a90b52acd8eb5d1e1f7145728a19cbe1d02111d306f20514d3a7ac5e','path':json.loads((ROOT/'publication_controls/canonical_scratch_20260909/evaluation_selected/provenance.json').read_text())['checkpoint'],'initialization':'random; no learned pretrained state dict loaded','selection':'candidate B selected on validation only; seed42'}
    a['required_series']=['Fine-tuning','Scratch training']
    m['artwork_freeze_holds'].pop('Figure 2',None)
    heat=ROOT/'publication_figures_20261005_fig3a_finishing_v15'
    for line in (heat/'SHA256SUMS').read_text().splitlines():
        h,rel=line.split(None,1);rel=rel.strip().lstrip('*')
        p=Path(rel)
        if not p.is_absolute():p=heat/p
        assert hashlib.sha256(p.read_bytes()).hexdigest()==h,p
    artifacts=[record(heat/name) for name in ['Fig3a_heatmap.svg','Fig3a_heatmap.pdf','Fig3a_heatmap.png','Fig3_heatmap_candidate.svg','Fig3_heatmap_candidate.pdf','Fig3_heatmap_candidate.png','rows.tsv','provenance.json','validation.json','code/build.py']]
    m['figure3_artwork_decision']={'status':'UNFROZEN_ACTIVE_MANUSCRIPT_CANDIDATE','panel3a':'Use latest v15 heatmap as active manuscript artwork candidate; violin export is historical presentation reference','scientific_lineage':'September4v2 remains canonical for all Figure3 science/statistics','candidate_root':str(heat.relative_to(ROOT)),'artifacts':artifacts,'approval':'User prefers heatmap and explicitly says Figure3 cannot yet freeze'}
    m['artwork_freeze_holds']['Figure 3']={'status':'UNFROZEN','active_candidate':str(heat.relative_to(ROOT)),'reason':'Heatmap closest to manuscript ready; further user review/edits before freeze'}
    m['panels']['3a']['historical_final_figure']=m['panels']['3a']['final_figure']
    m['panels']['3a']['final_figure']=artifacts[:3]
    m['panels']['3a']['artwork_status']='UNFROZEN_ACTIVE_MANUSCRIPT_CANDIDATE'
    m['panels']['3a']['display_rule']='Active heatmap displays all176 outputs and352 correlations, including TotalH3n1; historical violin displayed175 per target'
    for k in ['3b','3c']:
        m['panels'][k]['artwork_status']='UNFROZEN; use active heatmap composite for manuscript review; sealed final_figure retained as scientific reference'
    m['freeze_status']='Figure2 artwork frozen by explicit user approval; Figure3 artwork unfrozen with v15 heatmap active; scientific lineage remains final; editable manuscript reconciliation pending'
    for p in DEST.rglob('*'):
        if p.is_file():r=record(p);m['artifact_inventory'][r['path']]=r
    for r in artifacts:m['artifact_inventory'][r['path']]=r
    write(mpath,m)
    c=json.loads(contract_path.read_text());c['canonical_output_root']=str(DEST);c['canonicalization_date']='2026-10-12'
    c['canonical_artifacts']={str(p.relative_to(DEST)):record(p)['sha256'] for p in DEST.rglob('*') if p.is_file() and p.name!='SHA256SUMS'}
    c['historical_noncanonical_outputs'].append(str(ROOT/old))
    c['generation_code']['plots/assemble_fig2_vector.R']=record(DEST/'code/assemble_fig2_vector.R')['sha256']
    c['presentation_update']={'change':'Restore finalized September scratch-overlay artwork and retain Measured; exact approved exports copied','approved_candidate':str(SOURCE),'approval':approval,'frozen_package':new,'audit':'audit/figure2_recovery_20261012/REPORT.md'}
    c['required_series']=['Fine-tuning','Scratch training'];c['scratch_model']=a['scratch_model'];write(contract_path,c)
    print('PASS: approved Figure2 copied and promoted; Figure3 heatmap candidate recorded unfrozen')

if __name__=='__main__':main()
