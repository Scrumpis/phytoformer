#!/bin/bash

# Downloads genomes from NCBI using the NCBI Datasets CLI
# Usage: ./ncbi_download_slurm.sh <fofn.tsv> [out_dir] [container]

# Variables
fofn=$1 # TSV file with columns: scientific_name, genome_source (fullpath or accession)
out_dir=${2:-$(realpath .)} # Set output directory or default to the current directory
container=$3 # Directory containing Singularity container

# Current container setup: singularity pull ncbi_cli.sif docker://biocontainers/ncbi-datasets-cli:16.22.1_cv1

# Ensure the fofn file exists
if [ -z "$fofn" ] || [ ! -f "$fofn" ]; then
    echo "Error: Provide a valid FOFN file as the first argument."
    exit 1
fi

# Output directories
log_dir="${out_dir}/logs"
mkdir -p "$log_dir"

# Generate the SLURM script
slurm_script="${out_dir}/run_ncbi_download.slurm"


cat <<EOF > "$slurm_script"
#!/bin/bash --login
#SBATCH --job-name=ncbi_download
#SBATCH -N 1
#SBATCH -n 40
#SBATCH -t 4:00:00   # 4hrs is max time allowed for MSU HPCC short partition (quicker queue)
#SBATCH -o "${log_dir}/stdout.%x.%j.%N"
#SBATCH -e "${log_dir}/stderr.%x.%j.%N"

date

# Create updated fofn
cp "${fofn}" "updated.${fofn}"

while IFS=$'\t' read -r scientific_name genome_source; do
    # Skip lines missing one of the entries and print the line to STDOUT
    if [[ -z "\$scientific_name" || -z "\$genome_source" ]]; then
        echo "Skipping invalid line: \$scientific_name, \$genome_source"
        continue
    fi

    # Check if local assembly (pattern contains one or more "/"), else assume it's an NCBI accession number 
    if [[ "\$genome_source" == */* ]]; then
        # Treat as a local assembly
        echo "Using local assembly for \$scientific_name"
        asm="\$genome_source"
        mkdir -p "${out_dir}/\${scientific_name}"
    else
        # Treat as an accession number and download genome
        echo "Downloading genome for \$scientific_name (\$genome_source)"
        singularity exec --cleanenv ${container}/ncbi_cli.sif datasets download genome accession \$genome_source --no-progressbar
        unzip ncbi_dataset.zip -d "${out_dir}/\${scientific_name}"
#        asm="${out_dir}/\${scientific_name}/ncbi_dataset/data/\${genome_source}/"
        asm=\$(find "${out_dir}/\${scientific_name}/ncbi_dataset/data/\${genome_source}" -type f -name "*.fna" | head -n 1) #grabs first fna file

    fi

# Update fofn to replace NCBI accession numbers with absolute paths if present
#    awk -v old="\$genome_source" -v new="\$asm" 'BEGIN{FS=OFS="\t"} \$2==old {\$2=new} 1' "$fofn" > "${fofn}.updated"
#    sed -i "s|$genome_source|$asm|g" "updated.${fofn}.tsv"
awk -v old="\$genome_source" -v new="\$asm" 'BEGIN{FS=OFS="\t"} \$2==old {\$2=new} 1' "updated.${fofn}" > "updated.${fofn}.tmp" && mv "updated.${fofn
}.tmp" "updated.${fofn}"

done < "$fofn"

rm "${out_dir}/ncbi_dataset.zip"

date
EOF

# Submit the single SLURM job
echo "Submitting SLURM job."
sbatch "$slurm_script"
