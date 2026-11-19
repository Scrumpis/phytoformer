"""Observational training records and complete epoch-boundary resume state."""
import json
import math
import random
import time
from pathlib import Path

from control import numerical_boundary, sha, write_json


def save_torch_atomic(value, path):
    import torch
    path = Path(path)
    temp = path.with_suffix(path.suffix+'.tmp')
    torch.save(value, temp)
    temp.replace(path)


class Recorder:
    def __init__(self, directory, optimizer):
        self.directory = Path(directory)
        self.start = time.monotonic()
        self.counts = dict(attempted=0,successful=0,suppressed=0,consecutive=0)
        self.actual_steps = 0
        self.nonfinite_train = 0
        self.nonfinite_valid = 0
        self.oom = 0
        self.consecutive_nonfinite = 0
        self.best_epoch = None
        self.absolute_minimum = math.inf
        self.history = []
        # The optimizer post-hook executes only when GradScaler actually calls step.
        self.hook = optimizer.register_step_post_hook(self._on_step)

    def _on_step(self, *unused):
        self.actual_steps += 1

    def event(self, **value):
        value['elapsed_seconds'] = time.monotonic()-self.start
        with (self.directory/'numerical_diagnostics.jsonl').open('a') as f:
            f.write(json.dumps(value,allow_nan=False)+'\n')

    def boundary(self, before, scale_before, scale_after, lr, epoch):
        performed = self.actual_steps > before
        # Preserve the failing event before raising on severe instability.
        self.event(event='optimizer_boundary',epoch=epoch,performed=performed,
                   scale_before=scale_before,scale_after=scale_after,lr=lr,
                   overflow_detected=not performed,attempted=self.counts['attempted']+1)
        return numerical_boundary(self.counts, performed, scale_after)

    def nonfinite(self, split, epoch):
        if split == 'train':
            self.nonfinite_train += 1
            self.consecutive_nonfinite += 1
        else:
            self.nonfinite_valid += 1
        self.event(event='nonfinite_batch',split=split,epoch=epoch,
                   consecutive=self.consecutive_nonfinite)
        if split == 'valid' or self.consecutive_nonfinite >= 8:
            raise RuntimeError('Nonfinite validation or eight consecutive nonfinite training batches; stop, no precision fallback')

    def epoch(self, epoch, train_loss, valid_loss, train_batches, valid_batches,
              best, early_counter, model, optimizer, scaler, warmup, plateau,
              improved, initialization):
        import torch
        import numpy as np
        if valid_batches != 23 or not math.isfinite(valid_loss):
            raise RuntimeError('Incomplete or nonfinite validation: cannot select a checkpoint')
        self.absolute_minimum = min(self.absolute_minimum, valid_loss)
        if improved:
            self.best_epoch = epoch
        row = dict(epoch=epoch,train_loss=train_loss,validation_full_poisson_nll=valid_loss,
                   lr=optimizer.param_groups[0]['lr'],train_batches=train_batches,
                   validation_batches=valid_batches,checkpoint_saved=improved,
                   best_checkpoint_validation_nll=best,best_epoch=self.best_epoch,
                   **self.counts,nonfinite_training_batches=self.nonfinite_train,
                   nonfinite_validation_batches=self.nonfinite_valid,oom_batches=self.oom,
                   elapsed_seconds=time.monotonic()-self.start)
        self.history.append(row)
        self.event(event='epoch',**row)
        write_json(self.directory/'validation_history.json',self.history)
        import csv
        with (self.directory/'validation_history.tsv').open('w') as f:
            writer=csv.DictWriter(f,fieldnames=list(row),delimiter='\t')
            writer.writeheader();writer.writerows(self.history)
        # Exact epoch boundary: next epoch starts at first record; no mid-epoch resume claim.
        save_torch_atomic(dict(model=model.state_dict(),optimizer=optimizer.state_dict(),
            scaler=scaler.state_dict(),warmup=warmup.state_dict(),plateau=plateau.state_dict(),
            completed_epoch=epoch,next_epoch=epoch+1,next_record=0,global_step=self.counts['attempted'],
            counters=self.counts,best_val_loss=best,best_epoch=self.best_epoch,
            early_stop_counter=early_counter,python_rng=random.getstate(),numpy_rng=np.random.get_state(),
            torch_rng=torch.get_rng_state(),cuda_rng=torch.cuda.get_rng_state_all(),
            recorder_state=dict(nonfinite_train=self.nonfinite_train,nonfinite_valid=self.nonfinite_valid,
                oom=self.oom,absolute_minimum=self.absolute_minimum,actual_steps=self.actual_steps,
                consecutive_nonfinite=self.consecutive_nonfinite,elapsed_seconds=time.monotonic()-self.start),
            initialization=initialization,config=json.loads((self.directory/'config.json').read_text()),
            resume_scope='epoch_boundary_only',history=self.history),self.directory/'last_resume_state.pt')

    def finish(self, epoch, best, reason):
        ck=self.directory/'best_model.pth'
        write_json(self.directory/'final_status.json',dict(status='complete',reason=reason,
            stopping_epoch=epoch,best_epoch=self.best_epoch,best_validation_nll=best,
            absolute_minimum_observed_validation_nll=self.absolute_minimum,
            checkpoint=str(ck),checkpoint_sha256=sha(ck),**self.counts,
            nonfinite_training_batches=self.nonfinite_train,nonfinite_validation_batches=self.nonfinite_valid,
            oom_batches=self.oom,wall_clock_seconds=time.monotonic()-self.start,
            selection_rule='canonical saved checkpoint: improvement > 0.001; no test access'))
