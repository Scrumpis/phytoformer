#!/bin/bash

# Submits QUAST run on SLURM to calculate standard assembly quality metrics (N50, L50, etc.)
# Usage: ./quast_slurm.sh <fofn.tsv> [out_dir] [container]

# Variables
fofn=$1 # TSV file with columns: scientific_name, genome_source (full path)
out_dir=${2:-$(realpath .)} # Default to the current directory for output
container=$3 # Full path to QUAST singularity container (quast.sif)

# Current Container Setup: singularity pull quast_v5.0.2.sif docker://staphb/quast/QUAST:v5.0.2

# Ensure the fofn file exists
if [ -z "$fofn" ] || [ ! -f "$fofn" ]; then
    echo "Error: Provide a valid FOFN file as the first argument."
    exit 1
fi

# Output directories
log_dir="${out_dir}/logs"
mkdir -p "$log_dir"

# Generate the SLURM script
slurm_script="${out_dir}/run_quast.slurm"

cat <<EOF > "$slurm_script"
#!/bin/bash --login
#SBATCH --job-name=quast
#SBATCH -N 1
#SBATCH -n 40
#SBATCH -t 4:00:00   # 4hrs is max time allowed for MSU HPCC short partition (quicker queue)
#SBATCH -o "${log_dir}/stdout.%x.%j.%N"
#SBATCH -e "${log_dir}/stderr.%x.%j.%N"

date

while IFS=$'\t' read -r scientific_name genome_source; do
    # Skip lines with missing entries
    if [[ -z "\$scientific_name" || -z "\$genome_source" ]]; then
        echo "Skipping invalid line: \$scientific_name, \$genome_source"
        continue
    fi

    # QUAST Analysis
    mkdir -p "${out_dir}/\${scientific_name}/quast"

    singularity exec --cleanenv ${container} quast.py \\
      --large \\
      -o "${out_dir}/\${scientific_name}/quast" \\
      -t \$SLURM_NPROCS \\
      \$genome_source

    echo "Processing complete for \$scientific_name"l
done < "$fofn"

date
EOF

# Submit the single SLURM job
echo "Submitting SLURM job."
sbatch "$slurm_script"
