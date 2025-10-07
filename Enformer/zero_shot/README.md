# Zero-shot
Use to predict track values in an input genomic sequence using either base Enformer or a fine-tuned checkpoint, such as with Athaliana


Took a little over 1.5hrs to zeroshot all human tracks on half of chr4 with batchwindows 8 on h200 with bg16

See if we have flag for users to be able to select a single track or list of tracks to predict so they don't have to have all of it.

Add option for bedgraph output instead of bw for annotation
  
## split_genome_regions.sh (optional)
Used to split chrs or extract regions of interest to reduce prediction or evalutation compute resources and time
```
singularity exec ../singularity/basenji-preprocess.sif ./split_genome_region.sh \
-F GCF_000001735.4_TAIR10.1_genomic_clean.fa -G GCF_000001735.4_TAIR10.1_genomic_clean.gff \
-c Chr4 --split-half -O athaliana
```

## run_zero_shot.py
Would be nice to have run_zero_shot.py option to only predict regions based on input bed, like eval, so that you don't have to split a bunch of fastas up for separate runs.  
Give option for bedgraph output in addtion or in substitution of the bws  
  
Tips:  
Batch windows speeds up run time. Try as high of a value as you can get without OOM from the GPU, won't help with CPU. 2,4,8,16,32,etc.
```
srun --gres=gpu:h200:1 --mem=300G --cpus-per-task=80 --time=1:59:00 --pty bash -l
```
```
module purge
module load Conda/3
conda activate enformer
```
Athaliana (base enformer)
```
python run_zero_shot.py --targets targets_human.txt --use-base-enformer --fasta ../data/GCF_000001735.4_TAIR10.1_genomic_clean_chr4.fa --outdir .
```
Alyrata (Athaliana fine-tuned enformer)
```
python run_zero_shot.py --targets ../../athaliana/data/tair10_targets.txt --checkpoint ../../athaliana/finetune/fine_tuned_enformer.pth --fasta ../preprocess/Alyrata_384_v1_scaffolds1_15.fa --outdir .
```
Alyrata track 0 (Athaliana and Alyrata track 1 fine-tuned enformer)
```
python ../run_zero_shot.py --targets ../../../athaliana/data/tair10_targets.txt \
--checkpoint ../../finetune/track_1/alyrata_targets/alyrata_track1.pth \
--fasta ../../preprocess/Alyrata_384_v1_scaffs1-8.fa \
--finetuned-head base --batch-windows 8 --outdir .
```
Alyrata track 1 (Athaliana and Alyrata track 0 fine-tuned enformer)
```
python ../run_zero_shot.py --targets ../../../athaliana/data/tair10_targets.txt \
--checkpoint ../../finetune/track_0/alyrata_targets/alyrata_track0.pth \
--fasta ../../preprocess/Alyrata_384_v1_scaffs1-8.fa \
--finetuned-head base --batch-windows 16 --outdir .
```


## make_windows.sh (optional)
Alyrata
```
singularity exec ../../athaliana/singularity/basenji-preprocess.sif ./make_windows.sh \
-G Alyrata_384_v2.1.gene.gff3 \
-F Alyrata_384_v1_scaffolds1_15.fa \
-R '^scaffold_([1-8])$' -D greedy -O alyrata
```
Athaliana
```
singularity exec ../singularity/basenji-preprocess.sif ./make_windows_v2.sh \
-G athaliana.Chr4:9292529-18585056.gff3 -F athaliana.Chr4_9292529-18585056.fa \
-T gene -D greedy -O athaliana.Chr4_9292529-18585056
```


## eval_zero_shot.py
Use to compare predicted bws to actual bws preprocessed with the pipeline or other bws, if you have them for species. Gives idea of zero-shot accuracy. Scales with track count in model you are using. Base (5k+ tracks) is much slower to evaluate than Athaliana (176 tracks). We recommend using specific regions and using TSS centered windows for base evaluation.
```
srun --mem=300G --cpus-per-task=80 --time=8:00:00 --pty bash -l
module purge
module load Conda/3
conda activate enformer
```
  
Alyrata  
```
python eval_zero_shot.py   --pred-list preds_list.tsv --targ-list ../preprocess/alyrata_targets.txt   --whole-genome --bin 128   --jobs 2 --intra-threads 40 --cache-dir /mnt/gs21/scratch/john7932   --progress --flush-every 8 --skip-per-target-plots --use-target-sumstat-from-list   --outdir eval_zero_shot
```



### Print top 5 best and worst track matches for tracks with the same datatype (both ChIP or both ATAC)
```
python - <<'PY'
import csv

infile = "rankings.tsv"
outfile = "subset.tsv"
k = 5
cols = ["rank","targ_idx","pred_idx","pearson_raw","targ_dtype","pred_description","targ_description"]

with open(infile, encoding="utf-8", newline="") as f:
    r = csv.DictReader(f, delimiter="\t")
    all_rows = list(r)

# Filter: only rows where targ_dtype == pred_dtype (trimmed)
filtered = []
for row in all_rows:
    targ = (row.get("targ_dtype") or "").strip()
    pred = (row.get("pred_dtype") or "").strip()
    if targ == pred:
        filtered.append(row)

# Select only desired columns, in order
filtered = [{c: row.get(c, "") for c in cols} for row in filtered]

n = len(filtered)
top = filtered[:k]
start_tail = max(k, n - k)   # avoids duplicates when n <= 2k
bottom = filtered[start_tail:]
subset = top + bottom

with open(outfile, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, delimiter="\t")
    w.writerow(cols)
    for row in subset:
        w.writerow([row[c] for c in cols])

print(f"Kept {len(filtered)} rows after dtype filter; wrote {len(subset)} rows (+ header) to {outfile}")
PY

```
