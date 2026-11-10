"""Check species for every training output, including unplotted shared-trunk heads."""
from reconstruct import *

def main():
    metadata={x['Run']:x for x in read(AT/'data/arabidopsis_epigenomics_with_geo.tsv')}
    group_rows=read(AT/'data/replicate_groups_to_curate.tsv');group_id={x['Run']:x['Group_ID'] for x in group_rows}
    rows=[];targets=read(TARGET)
    assert len(targets)==176 and [int(t['index']) for t in targets]==list(range(176))
    for t in targets:
        first=t['identifier'].split('_')[0];members=[x['Run'] for x in group_rows if x['Group_ID']==group_id[first]]
        assert len(members)==int(t['identifier'].split('_avg')[1])
        assert t['genome']=='2' and '/athaliana/' in t['file'] and '/alyrata/' not in t['file']
        for run in members:
            m=metadata[run];assert m['ScientificName']=='Arabidopsis thaliana'
            rows.append(dict(channel=t['index'],identifier=t['identifier'],description=t['description'],run=run,
                species=m['ScientificName'],strategy=m['LibraryStrategy'],BioProject=m['BioProject'],GSM=m['GSM']))
    table('ALL_TRAINING_CHANNEL_COMPONENTS.tsv',rows)
    dump('verification/ALL_DONOR_CHANNELS_CHECK.json',dict(status='PASS',outputs=176,component_memberships=len(rows),unique_runs=len({x['run'] for x in rows}),
        all_recorded_source_species='Arabidopsis thaliana',source_genome_id=2,recipient_labels_not_in_recorded_target_manifest=True,
        target_signal_provenance_not_rebuilt_from_raw_reads=True))
    print('All donor channels PASS:176 outputs;',len(rows),'component memberships; all A.thaliana')

if __name__=='__main__':main()
