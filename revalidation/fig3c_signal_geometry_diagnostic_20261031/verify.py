#!/usr/bin/env python3
"""Independent sklearn ranking check and original interval/base-count reconciliation."""
import csv,json,sys,subprocess
from pathlib import Path
import numpy as np
from sklearn.metrics import roc_auc_score,average_precision_score
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
OLD=ROOT/'revalidation/fig3c_final_source_only_assessment_20261031'
sys.path.insert(0,str(OLD));import assess as e
import metrics

def main():
    d=np.load(P/'run/bins.npz');rows=list(csv.DictReader((P/'run/RANKING.tsv').open(),delimiter='\t'))
    scopes={'all':('total_bp','positive_bp'),'fixed500_promoters':('promoter500_bp','promoter500_positive_bp'),
            'fixed349_promoters':('promoter349_bp','promoter349_positive_bp')}
    checked=0
    for scope,(total,pos) in scopes.items():
        for name,scores in [('phytoformer_ch11',d['prediction']),('annotation_negative_midpoint_TSS_distance',-d['tss_distance'])]:
            y=np.tile([1,0],len(scores));s=np.repeat(scores,2);w=np.column_stack([d[pos],d[total]-d[pos]]).ravel();keep=w>0
            auroc=roc_auc_score(y[keep],s[keep],sample_weight=w[keep]);ap=average_precision_score(y[keep],s[keep],sample_weight=w[keep])
            row=next(r for r in rows if r['scope']==scope and r['predictor']==name)
            assert abs(auroc-float(row['auroc']))<1e-12 and abs(ap-float(row['ap']))<1e-12
            checked+=1
    previous=list(csv.DictReader((OLD/'run/RESULTS.tsv').open(),delimiter='\t'))
    for tag,cutoff in [('q01',404),('q05',104.5),('q10',78.5)]:
        select=d['prediction']>=cutoff
        row=next(r for r in previous if r['method']=='phytoformer_ch11' and r['budget']==tag and r['criterion']=='any_positive_overlap')
        assert d['total_bp'][select].sum()==int(row['pred_bp']) and d['positive_bp'][select].sum()==int(row['intersection_bp'])
    for line in (OLD/'SHA256SUMS').read_text().splitlines():
        digest,path=line.split('  ',1);assert e.sha(ROOT/path)==digest
    assert e.sha(P/'POLICY.json')==(P/'POLICY.sha256').read_text().split()[0]
    bg=P/'background/libraries.json';libraries_checked=0
    if bg.exists():
        for row in json.loads(bg.read_text()):
            command=['samtools','idxstats',row['bam']]
            result=subprocess.run(command,text=True,capture_output=True,check=True)
            total=sum(int(line.split('\t')[2]) for line in result.stdout.splitlines())
            assert total==row['library_mapped_records'];libraries_checked+=1
    e.dump(P/'run/independent_verification.json',dict(status='PASS',sklearn_independent_rankings=checked,
           exact_fixed_threshold_bp_checks=3,original_package_unchanged=True,policy_hash_valid=True,
           BAI_library_totals_independently_checked_by_samtools=libraries_checked))
    print('PASS: six rankings independently reproduced by sklearn; all fixed-threshold BP counts and original package seal agree')

if __name__=='__main__':main()
