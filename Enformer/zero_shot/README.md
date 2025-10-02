python run_zero_shot.py --targets ../../athaliana/data/tair10_targets.txt --checkpoint ../../athaliana/finetune/fine_tuned_enformer.pth --fasta ../preprocess/Alyrata_384_v1_scaffolds1_15.fa --outdir .



nohup python eval_zero_shot.py   --pred-list preds_list.tsv --targ-list ../preprocess/alyrata_targets.txt   --whole-genome --bin 128   --jobs 2 --intra-threads 38   --cache-dir /mnt/gs21/scratch/john7932   --progress --flush-every 8 --skip-per-target-plots --use-target-sumstat-from-list   --outdir eval_zero_shot &
