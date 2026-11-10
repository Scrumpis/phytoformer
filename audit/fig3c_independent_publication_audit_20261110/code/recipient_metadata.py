"""Bind retained full SRA/GEO recipient rows and resolve sample/study dependence."""
from reconstruct import *

def main():
    p=A/'preprocess/arabidopsis_lyrata_epigenomics_with_geo.tsv';record(p,'full recipient SRA/GEO metadata')
    rows=[r for r in read(p) if r['Run'] in {'SRR1162929','SRR1162930','SRR1162931','SRR1162932','SRR1162935'}]
    assert len(rows)==5 and {r['ScientificName'] for r in rows}=={'Arabidopsis lyrata'}
    assert {r['BioProject'] for r in rows}=={'PRJNA237509'} and len({r['BioSample'] for r in rows})==5
    assert {r['LibraryLayout'] for r in rows}=={'SINGLE'} and {int(r['avgLength']) for r in rows}=={40}
    table('RECIPIENT_LIBRARY_INVENTORY.tsv',rows);table('RECIPIENT_METADATA_HASH.tsv',inputs.values())
    dump('verification/RECIPIENT_METADATA_CHECK.json',dict(status='PASS',libraries=5,unique_BioSamples=5,recipient_BioProjects=1,
        study='SRP036730',single_end_bp=40,independent_biological_replicates_not_established_by_accession_count=True))
    print('Recipient full metadata PASS: five distinct library/BioSample records, one study')

if __name__=='__main__':main()
