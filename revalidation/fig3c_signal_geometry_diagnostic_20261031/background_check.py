#!/usr/bin/env python3
"""Read-only indexed read-support diagnostic; no peak calls or reference modification."""
import csv,json,subprocess
from pathlib import Path
import numpy as np
import audit as u
e=u.e;P=u.P;ROOT=u.ROOT;OLD=u.OLD

def main():
    out=P/'background';out.mkdir(exist_ok=False)
    run=P/'run';d=np.load(run/'bins.npz')
    top=d['prediction']>=404
    summary=[]
    for label,sel in [('top1',top),('other',~top),('core_overlapping_bins',d['positive_bp']>0)]:
        summary.append(dict(group=label,bins=int(sel.sum()),prediction_mean=float(np.mean(d['prediction'][sel])),
                            prediction_median=float(np.median(d['prediction'][sel])),observed_mean=float(np.mean(d['experimental'][sel])),
                            observed_median=float(np.median(d['experimental'][sel])),observed_nonzero_fraction=float(np.mean(d['experimental'][sel]>0))))
    e.table(out/'signal_summary.tsv',summary)
    r=u.read(run/'TOP1_INTERVALS.tsv')
    assert all(int(z['reference_bp'])==0 for z in r)
    repcounts={runid:sum(int(z[runid+'_peak_overlaps']) for z in r) for runid in ['SRR1162929','SRR1162930']}
    # Exact overlap with known terminal-only corrected-coordinate spans, diagnostic only.
    merge=json.loads((ROOT/'manuscript/figure3_candidate_v23_boundary_corrected_20261025/provenance/merge_report.json').read_text())
    affected=[e.a.I(ch,z['first_start'],z['last_end']) for ch,z in merge['coordinates_per_chromosome'].items()]
    q1=e.a.bed(OLD/'run/beds/phytoformer_ch11_q01.bed')
    corrected_bp=e.bp(e.intersect(q1,affected))
    bamfiles={runid:ROOT/f'revalidation/matched_assay_20261028/symmetric_mapq30/alignments/{runid}.q30.primary.bam' for runid in ['SRR1162929','SRR1162930']}
    bamfiles['SRR1162935_input']=ROOT/'revalidation/phytoformer_cre_model_20261027/experimental_reference/alignments/SRR1162935.input.q30.dedup.bam'
    beds={'top1':OLD/'run/beds/phytoformer_ch11_q01.bed','reference_cores':OLD/'run/beds/reference_cores.bed','all_callable':OLD/'run/beds/evaluation_mask.bed'}
    commands=[];rows=[];libraries=[]
    for library,bam in bamfiles.items():
        index,header=u.bam_index_counts(bam)
        library_mapped=sum(z['mapped'] or 0 for z in index.values())
        libraries.append(dict(library=library,bam=str(bam),bam_bytes=bam.stat().st_size,index_sha256=e.sha(Path(str(bam)+'.bai')),library_mapped_records=library_mapped,
                              identity_scope='BAM path/header/index inspected; BAM bytes not rehashed in this regional diagnostic'))
        for label,bed in beds.items():
            command=['samtools','view','-c','-M','-L',str(bed),str(bam)]
            result=subprocess.run(command,text=True,capture_output=True,check=True)
            count=int(result.stdout.strip());commands.append(dict(command=command,stdout=result.stdout,stderr=result.stderr,exit=0))
            rows.append(dict(library=library,population=label,overlapping_read_records=count,library_mapped_records=library_mapped,
                             read_records_per_million=count/library_mapped*1e6,selected_bp=e.bp(e.a.bed(bed))))
    e.table(out/'indexed_read_support.tsv',rows);e.dump(out/'libraries.json',libraries);e.dump(out/'commands.json',commands)
    ratios=[]
    for label in beds:
        bg=next(r for r in rows if r['library']=='SRR1162935_input' and r['population']==label)
        for runid in ['SRR1162929','SRR1162930']:
            ip=next(r for r in rows if r['library']==runid and r['population']==label)
            ratios.append(dict(library=runid,population=label,RPM_IP_over_input=ip['read_records_per_million']/bg['read_records_per_million']))
    e.table(out/'read_support_ratios.tsv',ratios)
    e.dump(out/'summary.json',dict(top1_reference_bp=0,top1_original_replicate_peak_overlaps=repcounts,
           top1_bp_overlapping_terminal_correction=corrected_bp,top1_total_bp=int(d['total_bp'][top].sum()),
           note='Indexed overlap counts are descriptive, not MACS statistical enrichment. Read length, aligner history, deduplication and repeat mapping differ; no labels/masks/thresholds changed.',
           samtools_version=subprocess.run(['samtools','--version'],text=True,capture_output=True,errors='replace').stdout.splitlines()[0]))
    print('PASS: bounded indexed IP/input support diagnostic, no new references')

if __name__=='__main__':main()
