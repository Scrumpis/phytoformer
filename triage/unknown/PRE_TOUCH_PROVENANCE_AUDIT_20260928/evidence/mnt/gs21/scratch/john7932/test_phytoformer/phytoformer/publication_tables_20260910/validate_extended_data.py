"""Detect ambiguous condition/delta cells and validate clarified statistics independently."""
import csv,json,math,statistics
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def validate():
    with (ROOT/'Extended_Data_Table_scratch_vs_pretraining.tsv').open() as f:
        table=list(csv.DictReader(f,delimiter='\t'))
    assert 'Paired difference' not in table[0], 'Ambiguous paired-difference column remains beside condition summaries'
    assert len(table)==33
    with (ROOT/'Supplementary_Table_At176_scratch_vs_pretrained.tsv').open() as f:
        paired=list(csv.DictReader(f,delimiter='\t'))
    lookup={(r['Scope'],r['Statistic']):r for r in table};assert len(lookup)==33
    report={}
    for scope in ['Overall','ATAC','ChIP','CAGE']:
        source=paired if scope=='Overall' else [r for r in paired if r['assay']==scope]
        metrics=[('pearson_r',"Pearson's r",'delta r'),('spearman_rho',"Spearman's rho",'delta rho'),('poisson_nll','Poisson NLL','delta Poisson NLL')]
        for key,label,delta_label in metrics if scope=='Overall' else metrics[:1]:
            a=[float(r['random_initialization_'+key]) for r in source]
            b=[float(r['mammalian_pretrained_fine_tuned_'+key]) for r in source]
            delta=[y-x for x,y in zip(a,b)]
            for stat,fn in [('Mean',statistics.fmean),('Median',statistics.median)]:
                r=lookup[scope,stat+' '+label]
                assert int(r['Tracks'])==len(source)
                assert math.isclose(float(r['Random initialization']),fn(a),abs_tol=1e-12,rel_tol=0)
                assert math.isclose(float(r['Mammalian pretrained → fine-tuned']),fn(b),abs_tol=1e-12,rel_tol=0)
                assert r['Comparison value']==r['Count']==''
                d=lookup[scope,stat+' per-track '+delta_label]
                assert d['Random initialization']==d['Mammalian pretrained → fine-tuned']==d['Count']==''
                assert math.isclose(float(d['Comparison value']),fn(delta),abs_tol=1e-12,rel_tol=0)
            between=statistics.median(b)-statistics.median(a)
            r=lookup[scope,'Difference between condition medians ('+label+')']
            assert float(r['Comparison value'])==between
            assert r['Random initialization']==r['Mammalian pretrained → fine-tuned']==r['Count']==''
            report[scope+' '+label]={'difference_between_condition_medians':between,'median_per_track_delta':statistics.median(delta)}
    for title,count in [("Higher Pearson's r after mammalian pretraining",176),("Equal Pearson's r",0),("Lower Pearson's r after mammalian pretraining",0)]:
        r=lookup['Overall',title];assert int(r['Count'])==count
        assert r['Random initialization']==r['Mammalian pretrained → fine-tuned']==r['Comparison value']==''
    with (ROOT/'Extended_Data_Table_scratch_vs_pretraining.csv').open() as f:assert table==list(csv.DictReader(f))
    # Human-readable formats retain every explicit distinction and formatted value.
    for suffix in ['md','html']:
        content=(ROOT/f'Extended_Data_Table_scratch_vs_pretraining.{suffix}').read_text()
        for r in table:
            assert r['Statistic'] in content
            if r['Comparison value']:assert f"{float(r['Comparison value']):.6f}" in content
    return {'status':'PASS','rows':33,'condition_and_delta_rows_disjoint':True,'CSV_TSV_equal':True,'median_distinctions':report}
if __name__=='__main__':print(json.dumps(validate(),indent=2))
