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
Notes:
If you see this ```[WARN] NaN/Inf batch skipped``` begin to consume most of the epochs while finetuning, restart. Sometimes it seems to have a bad seed start or something.
