"""Deterministic tests detecting ties, boundary weights and interval identity errors."""
from reconstruct import *
from scipy.stats import rankdata

def main():
    y=np.array([1,0,1,0],bool);s=np.array([2.,2.,1.,0.])
    assert abs(ap(y,s)-(0.5/2+2/3/2))<1e-15
    assert abs(ap(y,np.zeros(4))-.5)<1e-15
    assert ap(y,s)==average_precision_score(y,s)
    coordinates=np.array([S,S+128,S+384]);regions=arr([[S+64,S+160],[S+256,S+400]])
    w=weights(regions,coordinates);means,maxima=summaries(w,np.array([2.,8.,10.]))
    np.testing.assert_array_equal(np.asarray(w.sum(1)).ravel(),[96,16])
    np.testing.assert_allclose(means,[4,10]);np.testing.assert_array_equal(maxima,[8,10])
    pred=arr([[S,S+128],[S+256,S+384]]);ref=arr([[S,S+512]])
    m=match_metrics(pred,ref);assert m['precision']==m['recall']==1 and m['precision_reciprocal50']==0 and m['recall_reciprocal50']==0
    # One broad core can support multiple parent predictions; cannot borrow overlaps.
    assert m['matched_predicted']==2 and m['recovered_experimental']==1
    p=arr([[S,S+128]]);r=arr([[S+128,S+256]])
    assert match_metrics(p,r)['precision']==0 # half-open touching is not overlap
    ref=arr([[S+50,S+100],[S+180,S+300]])
    np.testing.assert_array_equal(cover(arr([[S,S+200],[S+100,S+180]]),ref),[70,0])
    # Actual unique-score count/N of the figure, with arbitrary tied value distribution.
    # Arithmetic interpolation of equal ranks must not expel the entire tie block.
    for n in [10,101,1346562]:
        v=np.repeat(np.array([0.,1.,2.]),[n//2,n//3,n-n//2-n//3])
        ranks=rankdata(v)/n
        for q in [.1,.5,1,2,5,10]:
            threshold=np.quantile(ranks,1-q/100,method='linear');actual=ranks>=threshold
            rawcut=np.sort(v)[int(np.ceil((n-1)*(1-q/100)))];np.testing.assert_array_equal(actual,v>=rawcut)
    dump('verification/FIXTURES.json',dict(status='PASS',checks=['tied AP','constant AP','partial-bin weighting','missing-bin exclusion','many-to-one identities','reciprocal full widths','half-open boundary','union base coverage','inclusive rank ties']))
    print('Independent implementation fixtures PASS')

if __name__=='__main__':main()
