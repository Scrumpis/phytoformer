"""Validate saved canonical metrics before making plotting-only source copies."""
import csv, hashlib, json, math, shutil, statistics as st
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'publication_figures_20260910_scratch_comparison'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
    with p.open() as f: return list(csv.DictReader(f,delimiter='\t'))
def main():
    contract_path=ROOT/'reproducibility/protocols/figure2_publication/CANONICAL_NATURE_PLANTS_FIG2.json'
    c=json.loads(contract_path.read_text()); old=Path(c['canonical_output_root'])
    sources=[contract_path]
    for rel,h in c['canonical_artifacts'].items():
        p=old/rel; assert sha(p)==h,(p,'frozen hash mismatch'); sources.append(p)
    script=ROOT/'plots/assemble_fig2_vector.R'
    control=ROOT/'publication_controls/canonical_scratch_20260909'
    pair=control/'comparison_selected/paired_176_tracks.tsv'
    ft=Path(c['full_model']['evaluation'])/'per_track_metrics.tsv'
    sc=control/'evaluation_selected/per_track_metrics.tsv'
    target=Path(c['dataset_root'])/'targets.txt'
    assert sha(target)=='90b6a1ed0bf5535ffcdfba3b38299222928d980fca66f48c6764ff4e90d6649d'
    prov=control/'evaluation_selected/provenance.json'; proof=control/'runs/candidate_B_random_seed42_lr1e-04_fp16_epochs150/initialization_proof.json'
    p=json.loads(prov.read_text()); assert p['checkpoint_sha256']=='5f2ec399a90b52acd8eb5d1e1f7145728a19cbe1d02111d306f20514d3a7ac5e'
    assert 'candidate_B_random_seed42_lr1e-04_fp16_epochs150' in p['checkpoint']
    init=json.loads(proof.read_text())
    assert init['initialization']=='random' and init['seed']==42 and init['learned_pretrained_state_dict_loaded'] is False
    sources += [pair,ft,sc,target,prov,proof,control/'comparison_selected/provenance.json']
    a,b,d,e,t=map(rows,[pair,ft,sc,old/'source_data/fig2a_per_track_metrics.tsv',target])
    assert all(len(v)==176 for v in [a,b,d,e,t]); assert len({r['identifier'] for r in a})==176
    for i,(v,w,x,y,z) in enumerate(zip(a,b,d,e,t)):
        assert all(int(r['index'])==i for r in [v,w,x,y,z])
        assert len({r['identifier'] for r in [v,w,x,y,z]})==1
        assert len({r['description'] for r in [v,w,x,y,z]})==1
        assert v['assay']==w['assay_category']==x['assay_category']==z['description'].split(':')[0]
        assert float(v['finetuned_pearson'])==float(w['pearson_r'])==float(y['pearson_r'])
        assert float(v['scratch_pearson'])==float(x['pearson_r'])
        assert float(v['delta_r'])==float(v['finetuned_pearson'])-float(v['scratch_pearson'])
    f=[float(r['finetuned_pearson']) for r in a]; s=[float(r['scratch_pearson']) for r in a]; delta=[x-y for x,y in zip(f,s)]
    assert all(map(math.isfinite,f+s+delta)) and min(delta)>0
    stats={'n':176,'fine_tuning_mean':st.mean(f),'fine_tuning_median':st.median(f),'scratch_mean':st.mean(s),'scratch_median':st.median(s),'mean_delta':st.mean(delta),'median_delta':st.median(delta),'minimum_delta':min(delta),'maximum_delta':max(delta),'improved':sum(x>0 for x in delta),'percent_improved':100*sum(x>0 for x in delta)/176,'scratch_min':min(s),'scratch_max':max(s),'assays':{}}
    for key,val in [('fine_tuning_mean',.737),('fine_tuning_median',.749),('scratch_mean',.623),('scratch_median',.645),('mean_delta',.115)]: assert abs(stats[key]-val)<.0005
    for assay,n in [('ATAC',64),('CHIP',109),('CAGE',3)]:
        v=[float(r['delta_r']) for r in a if r['assay']==assay]; assert len(v)==n
        stats['assays'][assay]={'n':n,'mean_delta':st.mean(v)}
    assert abs(stats['assays']['ATAC']['mean_delta']-.102)<.0005 and abs(stats['assays']['CHIP']['mean_delta']-.124)<.0005
    OUT.mkdir(exist_ok=False); (OUT/'source_data').mkdir(); (OUT/'code').mkdir()
    for p in (old/'source_data').glob('*.tsv'): shutil.copy2(p,OUT/'source_data'/p.name)
    shutil.copy2(pair,OUT/'source_data/paired_176_tracks.tsv')
    (OUT/'statistics.json').write_text(json.dumps(stats,indent=2)+'\n')
    (OUT/'input_hashes.json').write_text(json.dumps({str(p):sha(p) for p in sources},indent=2)+'\n')
    print(json.dumps(stats,indent=2))
if __name__=='__main__': main()
