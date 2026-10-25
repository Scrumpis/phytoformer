"""Check numerical artwork fidelity and preservation after vector/raster export."""
import json
import math
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image

from audit import OUT, REPO, CAN, MARKS, TICKS, read, sha

def main():
    provenance=json.loads((OUT/'plot_provenance.json').read_text())
    rows=read(OUT/'results/enrichment_all_thresholds.tsv')
    root=ET.parse(OUT/'Fig3_v17.svg')
    errors=[]
    for mark in MARKS:
        data=sorted([r for r in rows if r['chromatin_mark']==mark],key=lambda r:float(r['threshold_pct']))
        assert len(data)==17
        transform=provenance['transforms'][mark]
        points=[e for e in root.iter() if e.get('class')=='measured-threshold' and e.get('data-mark')==mark]
        assert len(points)==9
        assert sorted(float(e.get('data-threshold-pct')) for e in points)==TICKS
        for e in points:
            q=float(e.get('data-threshold-pct'))
            row=next(r for r in data if float(r['threshold_pct'])==q)
            assert float(e.get('data-enrichment-fold'))==float(row['enrichment_fold'])
            assert math.isfinite(float(row['enrichment_fold']))
        curves=[e for e in root.iter() if e.get('data-role')=='computed-enrichment-curve' and e.get('data-mark')==mark]
        assert len(curves)==1
        coords=[tuple(map(float,s.split(','))) for s in curves[0].get('points').split()]
        assert len(coords)==17
        for r,(x,y) in zip(data,coords):
            q=2**((x-transform['x_offset'])/transform['x_log2_slope'])
            fold=(y-transform['y_offset'])/transform['y_slope']
            np.testing.assert_allclose(q,float(r['threshold_pct']),rtol=3e-8,atol=1e-7)
            np.testing.assert_allclose(fold,float(r['enrichment_fold']),rtol=1e-7,atol=1e-7)
            errors.append(abs(fold-float(r['enrichment_fold'])))
    # Exact pixels outside c verify no incidental typography/layout changes.
    old=np.asarray(Image.open(REPO/'manuscript/figure3_candidate_v16/Fig3_heatmap_candidate.png').convert('RGBA'))
    new=np.asarray(Image.open(OUT/'Fig3_v17.png').convert('RGBA'))
    assert old.shape==new.shape
    changed=np.any(old!=new,axis=2)
    yy,xx=np.nonzero(changed)
    assert len(xx)>0
    assert xx.min()>=int(354*450/72) and yy.min()>=int(140*450/72)
    assert not changed[:int(140*450/72),:].any()
    assert not changed[int(140*450/72):,:int(354*450/72)].any()
    protected=json.loads((OUT/'audit/protected_sha256.json').read_text())
    for path,digest in protected.items():
        assert sha(path)==digest,path
    historical={line.split(None,1)[1]:line.split()[0] for line in (CAN/'provenance/input_checksums.sha256').read_text().splitlines()}
    for path in ['annotation/regulatory_retrieval_metrics.py','revalidation/run_retrieval_threshold_grid.py','revalidation/select_fig3c_channels.py']:
        assert sha(REPO/path)==historical[str(REPO/path)]
    result=dict(status='PASS',numerical_rows=34,labeled_tick_rows=18,markers=18,maximum_inverse_svg_fold_error=max(errors),panel_a_pixels_identical=True,panel_b_pixels_identical=True,changed_pixel_bounds=[int(xx.min()),int(yy.min()),int(xx.max()),int(yy.max())],protected_sources_unchanged=len(protected),production_computation_scripts_match_original_execution_hashes=True)
    (OUT/'artwork_validation.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    main()
