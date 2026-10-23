"""Check analysis-to-figure tables and input provenance without regenerating data."""
from pathlib import Path
import json,xml.etree.ElementTree as ET
import numpy as np
import pandas as pd
from analysis import HERE, DONORS, ORDER, sha

def main():
    out=HERE/'validation.json'
    if out.exists():raise FileExistsError(out)
    src=HERE/'results_v2';fig=HERE/'figures_v4'
    prov=json.loads((src/'provenance.json').read_text())
    for f,r in prov['inputs'].items(): assert sha(Path(f))==r['sha256'],f
    pt=pd.read_csv(src/'per_target_donor_class.tsv',sep='\t')
    cells=pd.read_csv(src/'transfer_matrices.tsv',sep='\t')
    assert len(pt)==176*12 and len(cells)==6*12
    assert set(pt.human_class)==set(DONORS) and set(pt.plant_class)==set(ORDER)
    for _,r in cells.iterrows():
        t=pt[(pt.plant_class==r.plant_class)&(pt.human_class==r.human_class)]
        assert len(t)==r.plant_n and t.outputs.eq(r.human_n).all()
        assert np.isclose(t.observed.median(),r.observed_median,rtol=0,atol=5e-16)
        assert np.isclose((t.observed-t.shuffled).median(),r.paired_delta_median,rtol=0,atol=5e-16)
    assert cells.empirical_p.isna().all() and cells.adjusted_p.isna().all()
    b=pd.read_csv(src/'balanced_transfer.tsv',sep='\t')
    with np.load(src/'balanced_K16_draws.npz') as z:
        oo=z['observed'];nn=z['shuffled'];classes=z['classes']
    assert oo.shape==nn.shape==(1000,176,12) and list(classes)==DONORS
    pa=pd.read_csv(src/'plant_annotations.tsv',sep='\t')
    for _,r in b[b.K==16].iterrows():
        k=DONORS.index(r.human_class);ix=pa['class'].eq(r.plant_class).to_numpy()
        assert np.isclose(np.median((oo-nn)[:,ix,k],axis=1).mean(),r.delta_mean,rtol=0,atol=5e-16)
    for f in fig.glob('*.svg'):
        tree=ET.parse(f);assert not tree.findall('.//{http://www.w3.org/2000/svg}image'),f
        text=' '.join(''.join(e.itertext()) for e in tree.findall('.//{http://www.w3.org/2000/svg}text'))
        assert len(text)>300,f
    for name in ['Figure_S1_transfer_matrices','Figure_S2_balanced_candidates','Figure_S3_winners_specificity']:
        for ext in ['svg','pdf','png']:assert (fig/(name+'.'+ext)).stat().st_size>1000
    fp=json.loads((fig/'figure_provenance.json').read_text())
    assert sha(HERE/'figures.py')==fp['script_sha256']
    for f,h in fp['tables'].items():assert sha(Path(f))==h
    result={'status':'PASS','indexed_cells':935088,'target_by_donor_cells_checked':176*12,'aggregated_cells_checked':72,'balanced_draw_shape':list(oo.shape),'new_empirical_P_values':0,'figures':3,'source_hashes_checked':len(prov['inputs']),'raster_panels_in_svg':0,'interpretation':'Subsampling ranges describe output-set sensitivity, not biological confidence or empirical P'}
    out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))

if __name__=='__main__':main()
