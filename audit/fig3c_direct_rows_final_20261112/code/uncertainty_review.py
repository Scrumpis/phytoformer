"""Audit retained aggregation/metadata units; no confidence intervals are estimated."""
from pathlib import Path
import csv,json
H=Path(__file__).resolve().parents[1]
def read(p):
    with p.open(newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
def main():
    rows=[r for r in read(H/'source_data/TRACK_INVENTORY.tsv') if r['eligible']=='true']
    meta=read(H/'source_data/RECIPIENT_LIBRARY_INVENTORY.tsv')
    stats=json.loads((H/'source_data/SUMMARY.json').read_text());marks={}
    for mark in stats:
        rr=[r for r in rows if r['histone_mark']==mark]
        groups=sorted({r['independent_group'] for r in rr})
        assert len(rr)==stats[mark]['channels'] and len(groups)==stats[mark]['groups']
        marks[mark]=dict(outputs=len(rr),donor_groups=len(groups),groups=groups,
            interpretation='Descriptive donor-output groups sharing model/genome/recipient labels; not independent biological replicates of AP')
    assert len({r['Run'] for r in meta})==5
    assert {r['BioProject'] for r in meta}=={'PRJNA237509'}
    assert {r['Run'] for r in meta}=={'SRR1162929','SRR1162930','SRR1162931','SRR1162932','SRR1162935'}
    aggregation=(H/'source_data/INDEPENDENT_summarize.py').read_text()
    assert "df.groupby(['mark','group','scoring']" in aggregation
    assert "summary=gr.groupby(['mark','scoring']).AP.agg" in aggregation
    result=dict(status='PASS',marks=marks,recipient_studies=1,recipient_BioProject='PRJNA237509',
        recipient_libraries=5,IP_libraries_per_mark=2,shared_input_libraries=1,
        aggregation='Per-output AP -> mean within assay/donor BioProject -> equal mean across groups',
        eligible_gene_regions='Fixed common recipient loci/labels reused across outputs; overlapping/nearby regions correlated',
        current_independent_replication_for_headline_CI=False,confidence_intervals_estimated=False,
        recommendation='Retain point estimates; no inferential error bars. No validated genomic resampling units/superpopulation estimand in current evaluation.',
        conditional_genomic_interval='A predeclared spatial-cluster resampling analysis could target conditional locus variability, not between-study/species generalization; not performed here.')
    (H/'verification/UNCERTAINTY_UNITS.json').write_text(json.dumps(result,indent=2)+'\n')
    print('PASS aggregation and metadata inspection; no established independent AP replicates; no CI calculated or plotted')
if __name__=='__main__':main()
