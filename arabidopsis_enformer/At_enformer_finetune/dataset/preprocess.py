#!/usr/bin/env python3

# This script aims to replicate the preprocessing methods described in the Basenji2 paper.

import argparse
import os
import subprocess
import tempfile
import numpy as np
import pysam
import pyBigWig
from scipy.ndimage import gaussian_filter1d
from Bio import SeqIO

def parse_args():
    parser = argparse.ArgumentParser(description="Basenji-like ChIP-seq preprocessing pipeline.")
    parser.add_argument('--fastq_list', required=True, help='Text file with one FASTQ file path per line')
    parser.add_argument('--output_dir', required=True, help='Directory to save output bigWigs')
    parser.add_argument('--reference_fasta', required=True, help='Reference genome (FASTA) indexed with samtools faidx')
    parser.add_argument('--bowtie2_index', required=True, help='Path to Bowtie2 index prefix')
    parser.add_argument('--threads', type=int, default=8)
    parser.add_argument('--k', type=int, default=10, help='Number of multimaps to allow')
    return parser.parse_args()

def align_reads(fastq_path, bowtie2_index, threads, k):
    output_bam = tempfile.NamedTemporaryFile(suffix=".bam", delete=False).name
    cmd = [
        'bowtie2', '-x', bowtie2_index, '-U', fastq_path,
        '-p', str(threads), '-k', str(k)
    ]
    print(f"[INFO] Aligning {fastq_path}")
    with open(output_bam, 'wb') as out_bam:
        aln = subprocess.Popen(cmd, stdout=subprocess.PIPE)
        subprocess.run(['samtools', 'view', '-bS', '-'], stdin=aln.stdout, stdout=out_bam)
    return output_bam

def compute_coverage_with_em(bam_path, chrom_sizes, sigma=32, max_iter=5):
    print(f"[INFO] Computing coverage with EM on {bam_path}")
    samfile = pysam.AlignmentFile(bam_path, "rb")
    coverage = {chrom: np.zeros(size, dtype=np.float32) for chrom, size in chrom_sizes.items()}

    for read in samfile.fetch(until_eof=True):
        if read.is_unmapped or read.mapping_quality == 0:
            continue
        chrom = samfile.get_reference_name(read.reference_id)
        start = read.reference_start
        end = read.reference_end
        if chrom in coverage:
            coverage[chrom][start:end] += 1

    # EM iterations
    for i in range(max_iter):
        for chrom in coverage:
            coverage[chrom] = gaussian_filter1d(coverage[chrom], sigma)

    samfile.close()
    return coverage

def compute_gc_content(reference_fasta, chrom_sizes, window=101):
    print(f"[INFO] Calculating GC content")
    gc_profiles = {}
    half = window // 2
    genome = SeqIO.to_dict(SeqIO.parse(reference_fasta, "fasta"))
    for chrom, size in chrom_sizes.items():
        seq = str(genome[chrom].seq).upper()
        gc = np.zeros(size, dtype=np.float32)
        for i in range(size):
            start = max(0, i - half)
            end = min(size, i + half)
            window_seq = seq[start:end]
            gc[i] = (window_seq.count("G") + window_seq.count("C")) / max(len(window_seq), 1)
        gc_profiles[chrom] = gc
    return gc_profiles

def normalize_gc_bias(coverage, gc_content):
    print(f"[INFO] Normalizing GC bias")
    normalized = {}
    for chrom in coverage:
        x = gc_content[chrom]
        y = np.log2(coverage[chrom] + 1)
        mask = ~np.isnan(x) & ~np.isnan(y)
        coeffs = np.polyfit(x[mask], y[mask], 3)
        fitted = np.polyval(coeffs, x)
        residual = y - fitted
        normalized[chrom] = residual
    return normalized

def write_bigwig(track_dict, chrom_sizes, output_path):
    print(f"[INFO] Writing bigWig to {output_path}")
    bw = pyBigWig.open(output_path, "w")
    chroms = list(chrom_sizes.keys())
    sizes = [chrom_sizes[c] for c in chroms]
    bw.addHeader(list(zip(chroms, sizes)))
    for chrom in chroms:
        signal = track_dict[chrom]
        starts = np.arange(len(signal))
        ends = starts + 1
        values = signal.tolist()
        bw.addEntries([chrom]*len(starts), starts.tolist(), ends=ends.tolist(), values=values)
    bw.close()

def get_chrom_sizes(reference_fasta):
    print(f"[INFO] Reading chrom sizes from {reference_fasta}")
    with open(reference_fasta + ".fai") as f:
        return {line.split('\t')[0]: int(line.split('\t')[1]) for line in f}

def main():
    args = parse_args()
    os.makedirs(args.output_dir, exist_ok=True)
    chrom_sizes = get_chrom_sizes(args.reference_fasta)
    gc_content = compute_gc_content(args.reference_fasta, chrom_sizes)

    with open(args.fastq_list) as f:
        fastq_files = [line.strip() for line in f if line.strip()]

    for fastq_path in fastq_files:
        sample_name = os.path.basename(fastq_path).split('.')[0]
        bam = align_reads(fastq_path, args.bowtie2_index, args.threads, args.k)
        raw_cov = compute_coverage_with_em(bam, chrom_sizes)
        norm_cov = normalize_gc_bias(raw_cov, gc_content)
        out_bw = os.path.join(args.output_dir, sample_name + ".bw")
        write_bigwig(norm_cov, chrom_sizes, out_bw)
        os.remove(bam)

if __name__ == "__main__":
    main()
