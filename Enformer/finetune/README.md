# Finetune Enformer
### Request GPU
```
srun --gres=gpu:h200:1 --mem=300G --cpus-per-task=80 --time=1:59:00 --pty bash -l
```
### Load modules and activate enformer conda env
```
module purge
module load Conda/3
conda activate enformer
```
### Run finetune
```
python ../../finetune_enformer.py --train_glob "tfrecords/train-*.tfr" --valid_glob tfrecords/valid-0.tfr --num_tracks 1 --save_path alyrata_track0.pth
```
```
python ../../finetune_enformer_v28.py --train_glob "tfrecords/train-*.tfr" --valid_glob tfrecords/valid-*.tfr \
--dual_head --base_ckpt ../../../../athaliana/finetune/fine_tuned_enformer.pth --freeze_base_head \
--num_tracks_base 176 --num_tracks_new 1 --save_path alyrata_track0.pth
```
Dual head single track (athaliana base, alyrata new) took 15min.

Single athaliana head, finetune on new species with athaliana replay
```
python ../../finetune_small.py --train_glob "tfrecords/train-*.tfr" --valid_glob tfrecords/valid-*.tfr --base_ckpt ../../../../athaliana/finetune/fine_tuned_enformer.pth --track_idx 48 --ath_replay_glob "/mnt/gs21/scratch/john7932/enformer/athaliana/preprocess/tair10_targets/tfrecords/train-*.tfr"
```


```
python ../../finetune_small.py   --train_glob "tfrecords/train-*.tfr"   --valid_glob "tfrecords/valid-*.tfr"   --base_ckpt ../../../../athaliana/finetune/fine_tuned_enformer.pth   --track_idx 48   --unfreeze_last_blocks 0   --l2sp 0   --base_lr 1e-4   --head_lr_scale 0.5   --epochs 30   --patience 4   --min_delta 0.002   --accum_steps 4
```

Notes:
If you see this ```[WARN] NaN/Inf batch skipped``` begin to consume most of the epochs while finetuning, restart. Sometimes it seems to have a bad seed start or something.
