"""Targeted independent AP/tie check from retained regional labels/control scores.

Does not import prior metric functions, reconstruct native-bin controls, fit any
parameter, or alter scientific outputs. Construction is inspected in source code.
"""
from pathlib import Path
import csv,hashlib,json
import numpy as np
from sklearn.metrics import average_precision_score

H=Path(__file__).resolve().parents[1];R=H.parents[1]
AUD=R/'audit/fig3c_independent_publication_audit_20261110'

def AP(y,s):
    order=np.argsort(-s,kind='stable');v=s[order];labels=y[order]
    stops=np.r_[np.flatnonzero(v[:-1]!=v[1:])+1,len(v)]
    positives=np.cumsum(labels,dtype=np.int64)[stops-1]
    return float(np.sum(np.diff(np.r_[0,positives])/y.sum()*positives/stops))

def main():
    source=json.loads((H/'source_data/SUMMARY.json').read_text())
    results=[];inputs=[];ties=[]
    for mark in ['H3K4me3','H3K27me3']:
        path=AUD/f'results/{mark}_INDEPENDENT_SCORES.npz'
        inputs.append(dict(path=str(path.relative_to(R)),sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
        with np.load(path,allow_pickle=False) as z:
            y=z['y'];s=z[source[mark]['selected_control']];bp=z['eligible_bp'];length=z['annotation_length']
            assert y.dtype==bool and np.isfinite(s).all() and (bp>=128).all()
            n=len(y);positive=int(y.sum());prevalence=positive/n
            value=AP(y,s);constant=AP(y,np.zeros(n))
            assert abs(value-average_precision_score(y,s))<2e-12
            assert abs(value-source[mark]['AP'][source[mark]['selected_control']])<2e-12
            assert prevalence==source[mark]['prevalence'] or abs(prevalence-source[mark]['prevalence'])<1e-15
            assert abs(constant-prevalence)<1e-15
            assert n==source[mark]['n'] and positive==source[mark]['positive']
            values,counts=np.unique(s,return_counts=True)
            # Exact, not simulated finite random-permutation expectation; diagnostic only.
            harmonic=float(np.sum(1/np.arange(1,n+1,dtype=float)))
            finite_random=prevalence+(n-positive)/(n*(n-1))*(harmonic-1)
            r=dict(mark=mark,n=n,positive=positive,selected_control=source[mark]['selected_control'],
                prevalence=prevalence,constant_score_AP=constant,control_AP=value,
                difference_control_minus_prevalence=value-prevalence,
                unique_control_scores=len(values),control_score_min=float(s.min()),control_score_max=float(s.max()),
                full_region_coverage=int((bp==length).sum()),partial_region_coverage=int((bp<length).sum()),
                finite_random_permutation_expected_AP=finite_random,
                displayed_random=f'{prevalence:.3f}',displayed_control=f'{value:.3f}',
                baseline_construction='inspected independent reconstruction; saved region scores reused, no native-bin reconstruction in this pass')
            if mark=='H3K27me3':
                assert int((s==1).sum())==29906
                r.update(maximum_membership_one=int((s==1).sum()),maximum_membership_one_positive=int(y[s==1].sum()),
                    lower_membership=int((s<1).sum()),lower_membership_positive=int(y[s<1].sum()),
                    membership_one_fraction=float(np.mean(s==1)))
                for v,count in zip(values,counts):ties.append(dict(score=float(v),n=int(count),positive=int(y[s==v].sum())))
            else:
                # Repeat the existing predefined score-quartile diagnostic, not a fitted baseline.
                cuts=np.quantile(s,[.25,.5,.75]);q=np.searchsorted(cuts,s,side='right')
                r['existing_score_quartile_prevalence']=[dict(quartile=i+1,n=int((q==i).sum()),
                    positive=int(y[q==i].sum()),prevalence=float(y[q==i].mean())) for i in range(4)]
            results.append(r)
    old=AUD/'results/H3K27me3_POSITION_MAX_TIES.tsv'
    with old.open(newline='') as f:expected=list(csv.DictReader(f,delimiter='\t'))
    assert len(ties)==len(expected)
    for a,b in zip(ties,expected):assert a==dict(score=float(b['score']),n=int(b['n']),positive=int(b['positive']))
    inputs.append(dict(path=str(old.relative_to(R)),sha256=hashlib.sha256(old.read_bytes()).hexdigest()))
    (H/'verification/BASELINE_CHECK.json').write_text(json.dumps(dict(status='PASS',scope='existing region scores/labels; no score fitting or changed evaluation',
        inputs=inputs,results=results,H3K27me3_all_ties_match_existing=True),indent=2)+'\n')
    with (H/'verification/H3K27me3_CONTROL_TIES.tsv').open('w') as f:
        w=csv.DictWriter(f,['score','n','positive'],delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(ties)
    for r in results:print(r['mark'],r['positive'],'/',r['n'],'prevalence',repr(r['prevalence']),
        'control AP',repr(r['control_AP']),'difference',repr(r['difference_control_minus_prevalence']),
        'distinct scores',r['unique_control_scores'])
    print('PASS targeted baseline AP/tie calculations; all displayed values unchanged')

if __name__=='__main__':main()
