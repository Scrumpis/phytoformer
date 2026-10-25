"""Save exact coverage masks beside the completed rank caches, without reranking."""
import json
import numpy as np
import pandas as pd
import pyBigWig
from audit import OUT, CAN, read, sha

def main():
    checks={}
    for row in read(CAN/'channel_selection_validation.tsv'):
        mark=row['mark']
        with np.load(OUT/f'results/cache/{mark}_test_ranked_arrays.npz') as archive:
            cache={key:archive[key] for key in archive.files}
        result=pd.DataFrame({k:cache[k] for k in ['chrom','start','end']})
        for label,key in [('pred','prediction_path'),('true','target_path')]:
            covered=np.zeros(len(result),dtype=np.int16)
            with pyBigWig.open(row[key]) as bw:
                # Consecutive runs of rows reconstruct the same95 original windows.
                boundaries=[0]+[i for i in range(1,len(result)) if cache['chrom'][i]!=cache['chrom'][i-1] or cache['start'][i]!=cache['end'][i-1]]+[len(result)]
                assert len(boundaries)==96
                for left,right in zip(boundaries,boundaries[1:]):
                    a=np.asarray(bw.values(str(cache['chrom'][left]),int(cache['start'][left]),int(cache['end'][right-1]),numpy=True),dtype=float).reshape(-1,128)
                    assert not np.isinf(a).any()
                    counts=(~np.isnan(a)).sum(axis=1)
                    covered[left:right]=counts
                    means=np.divide(np.nansum(a,axis=1),counts,out=np.zeros(len(a)),where=counts>0)
                    np.testing.assert_array_equal(means,cache[label][left:right])
            result[label+'_covered_bp']=covered
        dest=OUT/f'results/cache/{mark}_test_coverage.tsv.gz'
        assert not dest.exists()
        result.to_csv(dest,sep='\t',index=False)
        checks[mark]=dict(pred_uncovered=int((result.pred_covered_bp==0).sum()),pred_partial=int(((result.pred_covered_bp>0)&(result.pred_covered_bp<128)).sum()),true_uncovered=int((result.true_covered_bp==0).sum()),mask_path=str(dest),mask_sha256=sha(dest),matches_saved_arrays=True)
    (OUT/'results/coverage_validation.json').write_text(json.dumps(checks,indent=2)+'\n')
    print(json.dumps(checks,indent=2))

if __name__=='__main__':
    main()
