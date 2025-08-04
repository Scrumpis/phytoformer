# Prob not needed
#!/bin/bash

# Inputs
CONTAINER=~/at_enformer/finetune_At_enformer_pytorch/basenji_preprocess.sif
BAM_PREFIX=SRR32962270_TAIR10
INPUT_BAM=${BAM_PREFIX}.sorted.bam

# Step 1: Name sort
singularity exec "$CONTAINER" samtools sort -n -o ${BAM_PREFIX}.name_sorted.bam "$INPUT_BAM"

# Step 2: Fixmate
singularity exec "$CONTAINER" samtools fixmate -m ${BAM_PREFIX}.name_sorted.bam ${BAM_PREFIX}.fixmate.bam

# Step 3: Coordinate sort
singularity exec "$CONTAINER" samtools sort -o ${BAM_PREFIX}.coord_sorted.bam ${BAM_PREFIX}.fixmate.bam

# Step 4: Mark duplicates and remove them
singularity exec "$CONTAINER" samtools markdup -r ${BAM_PREFIX}.coord_sorted.bam ${BAM_PREFIX}.dedup.bam

echo "✅ Deduplicated BAM saved as: ${BAM_PREFIX}.dedup.bam"
