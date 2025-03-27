#!/bin/bash

# Submits BUSCO run on SLURM to calculate genome completeness.
# Usage: ./busco_slurm.sh <fofn.tsv> [out_dir] [lineage] [mode] [container]

# Variables
fofn=$1 # TSV of scientific_name, path_to_data (Eleusine_indica /home/genome.fa)
out_dir=${2:-$(realpath .)}
lineage_path=$3  # Lineage database path (must exist in specified directory)
mode=$4     # Must be genome, proteins, or transcriptome
container=$5  # Full path to singularity container (busco.sif)

# Ensure required arguments are provided
if [[ -z "$fofn" || ! -f "$fofn" ]]; then
    echo "Error: Provide a valid FOFN file as the first argument."
    exit 1
fi

if [[ -z "$lineage_path" || -z "$mode" || -z "$container" ]]; then
    echo "Error: Missing required arguments. Usage: ./busco_slurm.sh <fofn.tsv> [out_dir] [lineage_path] [mode] [container]"
    exit 1
fi

# Output directories
log_dir="${out_dir}/logs"
mkdir -p "$log_dir" "${out_dir}/run"

# Generate the SLURM script
slurm_script="${out_dir}/run_busco.slurm"

cat <<EOF > "$slurm_script"
#!/bin/bash --login
#SBATCH --job-name=multi_busco
#SBATCH -N 1
#SBATCH -n 10
#SBATCH -t 4:00:00   # 4-hour limit for short partition
#SBATCH -o "${log_dir}/stdout.%x.%j.%N"
#SBATCH -e "${log_dir}/stderr.%x.%j.%N"

date

while IFS=$'\t' read -r scientific_name genome_source; do
    # Skip invalid lines
    if [[ -z "\$scientific_name" || -z "\$genome_source" ]]; then
        echo "Skipping invalid line: \$scientific_name, \$genome_source"
        continue
    fi

    # Extract filename without extension for dir naming
    filename="\${genome_source##*/}"      # Extract just the filename from full path
    g_path=\$(dirname "\$genome_source")
    lineage=$(basename $lineage_path)
    lineages_dir=$(dirname $lineage_path)
    
    # Create individual BUSCO script
    busco_script="run/run_busco_\${filename}_\${lineage}.sh"

    cat <<BASH_EOF > "\$busco_script"
#!/bin/bash --login
#SBATCH --job-name=bus_\${filename}
#SBATCH -n 40
#SBATCH --mem=128G
#SBATCH --time=2:00:00
#SBATCH -o "${log_dir}/stdout.%x.%j.%N"
#SBATCH -e "${log_dir}/stderr.%x.%j.%N"

date

cd "\$out_dir"

singularity exec --cleanenv \\
    -B \${g_path}:/asmloc \\
    -B \${lineages_dir}:/lineages \\
    ${container} busco \\
    -i /asmloc/\${filename} \\
    -o \${filename}_busco_\${lineage} \\
    -l /lineages/\${lineage} \\
    -m ${mode} \\
    --download_path \$TMPDIR \\
    --metaeuk
    --offline \\
    -c 40

date
BASH_EOF

    chmod +x "\$busco_script"
    sbatch "\$busco_script"
    echo "Submitted BUSCO job for \$scientific_name"

done < "$fofn"

date
EOF

# Submit SLURM job
echo "Submitting SLURM job."
sbatch "$slurm_script"
