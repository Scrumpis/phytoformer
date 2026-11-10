"""Read-only provenance, source metadata and checkpoint-structure verification."""
from reconstruct import *
import itertools, subprocess, shutil, importlib.metadata
import torch

def main():
    train=AT/'finetune/revalidation_sum_scale1_softclip_atac256_cage64_chip608_no_overlap_epochs100'
    can=A/'revalidation/figure3_final_canonical_ath_checkpoint_20260904_v2'
    cor=BW.parent.parent;checkpoint=train/'seed42/model.pth'
    paths=[checkpoint,train/'seed42.provenance.20260828T082502-0400.txt',train/'seed42.training.20260828T082502-0400.log',
        train/'historical_code/finetune_enformer.py',train/'historical_code/training_utils.py',
        TARGET,TARGET.parent/'sequences.bed',TARGET.parent/'statistics.json',FA,Path(str(FA)+'.fai'),GFF,
        can/'provenance/run_identity.tsv',can/'provenance/prediction_command.txt',can/'provenance/prediction_bigwigs.sha256',
        cor/'provenance/inputs.sha256',cor/'provenance/job_identity.txt',cor/'provenance/terminal_inference.log',cor/'corrected_full/merge_report.json',
        AT/'data/arabidopsis_epigenomics_with_geo.tsv',AT/'data/replicate_groups_to_curate.tsv',A/'preprocess/filtered_metadata.tsv',A/'preprocess/replicate_groups_to_curate.tsv',
        R/'zero_shot/run_zero_shot.py',R/'revalidation/merge_terminal_predictions.py',R/'revalidation/run_fig3_final_canonical_checkpoint.sh',
        R/'revalidation/matched_assay_20261028/scripts/symmetric_q30.slurm',R/'revalidation/phytoformer_cre_model_20261027/scripts/readback_experimental_peaks.slurm',
        R/'revalidation/phytoformer_cre_model_20261027/scripts/make_replicate_consensus.py',
        R/'audit/fig3c_genomewide_metadata_matched_20261108/code/freeze_metadata.py',R/'audit/fig3c_genomewide_metadata_matched_20261108/METADATA_FREEZE.json',
        R/'audit/fig3c_annotation_aware_evaluation_20261109/POLICY.json',R/'CANONICAL_SCIENTIFIC_MANIFEST.json']
    base=Path('/mnt/home/john7932/.cache/huggingface/hub/models--EleutherAI--enformer-official-rough/snapshots/affe5713ae9017460706a44108289b13c5fee16c')
    paths.extend([base/'config.json',base/'pytorch_model.bin'])
    for p in paths:
        if p.exists():record(p,'execution/training provenance')
        else:print('MISSING provenance',p,flush=True)
    actual={r['path']:r for r in read(H/'INPUT_HASHES.tsv')};expected={r['path']:r for r in read(R/'audit/fig3c_genomewide_metadata_matched_20261108/INPUT_PROVENANCE.tsv')}
    hashchecks=[]
    for p,v in dict(actual,**inputs).items():
        if p in expected:
            hashchecks.append(dict(path=p,current=v['sha256'],recorded=expected[p]['sha256'],status='PASS' if v['sha256']==expected[p]['sha256'] else 'FAIL'))
    table('verification/HISTORICAL_INPUT_HASH_CHECK.tsv',hashchecks);assert all(r['status']=='PASS' for r in hashchecks)
    merge_report=json.loads((cor/'corrected_full/merge_report.json').read_text());bwchecks=[]
    for t in read(H/'TRACK_INVENTORY.tsv'):
        p=str(BW/(t['identifier']+'.pred.bin128.bw'));entry=next(r for r in merge_report['tracks'] if r['identifier']==t['identifier'])
        assert actual[p]['sha256']==entry['merged_sha256'];bwchecks.append(dict(channel=t['channel_index'],**entry))
    table('verification/MERGE_HASH_CHECK.tsv',bwchecks)
    assert inputs[str(checkpoint)]['sha256']=='52a66b1b345a053a0d07afbe738689a587d37f7a728e83d0b9274f84cd9eecb4'
    state=torch.load(checkpoint,map_location='cpu',weights_only=True)
    shape={k:list(v.shape) for k,v in state.items() if k.startswith('to_tracks')}
    assert any(176 in sh for sh in shape.values()),shape
    dump('verification/CHECKPOINT_STRUCTURE.json',dict(state_keys=len(state),adapter_shapes=shape,torch=torch.__version__,base_config=json.loads((base/'config.json').read_text()),
        no_forward_pass=True,no_strict_reload_or_training_reexecution=True))
    del state
    # Match every included component from the original metadata and replicate groups.
    meta={x['Run']:x for x in read(AT/'data/arabidopsis_epigenomics_with_geo.tsv')}
    groups=read(AT/'data/replicate_groups_to_curate.tsv');gids={x['Run']:x['Group_ID'] for x in groups};components=[]
    tracks=read(H/'TRACK_INVENTORY.tsv');targets=read(TARGET)
    for t in tracks:
        ch=int(t['channel_index']);assert targets[ch]['identifier']==t['identifier']
        run=t['identifier'].split('_')[0];member=[x['Run'] for x in groups if x['Group_ID']==gids[run]]
        assert set(member)==set(t['component_runs'].split(';'))
        assert len(member)==int(t['replicates_already_averaged'])
        assert t['independent_group']==t['histone_mark']+':'+','.join(sorted({meta[x]['BioProject'] for x in member}))
        for run in member:
            x=meta[run];assert x['ScientificName']=='Arabidopsis thaliana' and x['LibraryStrategy'].lower()=='chip-seq'
            text=' '.join(x.get(k,'') for k in ['GEO_Title','GEO_Characteristics','GEO_Description','GEO_Extraction_Protocol']).lower()
            assert t['histone_mark'].lower() in text
            components.append(dict(channel=ch,mark=t['histone_mark'],group=t['independent_group'],**x))
    table('SOURCE_COMPONENT_INVENTORY.tsv',components)
    shared=[]
    for a,b in itertools.combinations(tracks,2):
        for field in ['component_runs','GSM','SRX','BioSample','BioProject']:
            common=(set(a[field].split(';'))&set(b[field].split(';')))-{'','NA'}
            if common:shared.append(dict(channel_a=a['channel_index'],channel_b=b['channel_index'],mark_a=a['histone_mark'],mark_b=b['histone_mark'],field=field,accessions=';'.join(sorted(common))))
    assert all(x['field']=='BioProject' for x in shared)
    table('results/SHARED_SOURCE_ACCESSIONS.tsv',shared)
    sourceinfo=dict(channels=len(tracks),components=len(components),unique_BioProjects=len({x['BioProject'] for x in components}),
        shared_BioProjects_across_marks=len({x['BioProject'] for x in components if x['mark']=='H3K4me3'} & {x['BioProject'] for x in components if x['mark']=='H3K27me3'}))
    # Verify full input-context separation from center-target BED, not just target spans.
    splits={}
    for label,p in [('source',TARGET.parent/'sequences.bed'),('recipient_historical',A/'revalidation/figure3_target_preprocessing_20260831/canonical_dataset/sequences.bed')]:
        record(p,'split manifest');win=[]
        for l in p.read_text().splitlines():
            c,s,e,part=l.split();win.append((c,int(s)-40960,int(e)+40960,part));assert int(e)-int(s)==114688
        counts=collections.Counter(x[3] for x in win);cross=[]
        for i,a in enumerate(win):
            for b in win[i+1:]:
                if a[3]!=b[3] and a[0]==b[0] and max(a[1],b[1])<min(a[2],b[2]):cross.append((a,b))
        splits[label]=dict(counts=dict(counts),cross_split_full_context_pairs=len(cross));assert not cross
    # Fresh BAM headers only. Do not stream/remap reads or claim raw-data reproduction.
    headers={};samtools=shutil.which('samtools')
    bam_paths=[A/f'preprocess/{run}/{run}.dedup.bam' for run in ['SRR1162929','SRR1162930','SRR1162931','SRR1162932']]
    bam_paths += [R/'revalidation/phytoformer_cre_model_20261027/experimental_reference/alignments/SRR1162935.input.q30.dedup.bam']
    lengths={f[0]:int(f[1]) for l in Path(str(FA)+'.fai').read_text().splitlines() if (f:=l.split())}
    for p in bam_paths:
        if not samtools or not p.exists():headers[str(p)]=dict(status='UNVERIFIED');continue
        out=subprocess.check_output([samtools,'view','-H',str(p)],text=True);name=p.name+'.header.sam';(H/'verification'/name).write_text(out)
        sq={}
        for l in out.splitlines():
            if l.startswith('@SQ'):
                f=dict(x.split(':',1) for x in l.split('\t')[1:]);sq[f['SN']]=int(f['LN'])
        assert sq==lengths
        headers[str(p)]=dict(status='PASS_header_reference_lengths',bytes=p.stat().st_size,header=name,raw_read_bytes_rehashed=False)
    # Record plotting sources, final vector and bitmap identities without modifying them.
    plot=R/'audit/fig3c_lollipop_redesign_20261110'
    for p in list((plot/'code').glob('*.py'))+[plot/'LEGEND.md',plot/'AUDIT.md']+list((plot/'source_data').glob('*.tsv'))+[plot/'figures'/f'Fig3c_A.{e}' for e in ['svg','pdf','png']]:record(p,'figure/source-table lineage')
    for folder in ['fig3c_annotation_aware_evaluation_20261109','fig3c_annotation_final_scientific_audit_20261109','fig3c_peak_precision_recall_20261108','fig3c_genomewide_metadata_matched_20261108','fig3c_tss_window_repeat_assessment_20261108']:
        for p in (R/'audit'/folder/'code').glob('*.py'):record(p,'historical producing analysis code')
    table('PROVENANCE_HASHES.tsv',inputs.values())
    dump('verification/PROVENANCE_CHECK.json',dict(status='PASS',source_metadata=sourceinfo,splits=splits,headers=headers,
        input_hashes_compared=len(hashchecks),merged_tracks_compared=len(bwchecks),
        software={k:importlib.metadata.version(k) for k in ['numpy','scipy','pandas','scikit-learn','pyBigWig','torch','enformer-pytorch']},
        samtools=subprocess.check_output([samtools,'--version']).splitlines()[0].decode('ascii') if samtools else None))
    print('Provenance checks PASS',sourceinfo,flush=True)

if __name__=='__main__':main()
