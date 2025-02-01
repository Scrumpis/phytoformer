#!/bin/bash

# Unfinished but close. Target_id before the assignment.

# Submits BUSCO run on SLURM to calculate genome completeness.
# Usage: ./busco_slurm.sh <fofn.tsv> [out_dir] [lineage] [mode] [container]

# Variables
fofn=$1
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
    #name="${filename%.*}"                # Remove extension from file name


    # Extract path and file extension
    g_path=\$(dirname "\$genome_source")
    lineage=$(basename $lineage_path)
    # lineage_base\$(basename "\$lineage_path")
    lineages_dir=$(dirname $lineage_path)
    #extension="${genome_source##*.}"


    # Check if lineage path exists
    #if [[ ! -d "\$lineage_path" ]]; then
    #    echo "Error: Lineage directory \$lineage_path does not exist."
    #    exit 1
    #fi

    # Create individual BUSCO script
    busco_script="run/run_busco_\${filename}_\${lineage}.sh"

    cat <<BASH_EOF > "\$busco_script"
#!/bin/bash --login
#SBATCH --job-name=busco_\${filename}
#SBATCH -n 40
#SBATCH --mem=64G
#SBATCH --time=4:00:00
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
    --offline \\
    -c \$SLURM_NPROCS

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
