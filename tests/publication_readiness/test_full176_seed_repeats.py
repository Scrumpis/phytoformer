"""Protect matched seed repeats from obsolete targets and changed selection rules."""
import unittest
from pathlib import Path
import numpy as np

from reproducibility.experiments.full176_seed_repeats.workflow import flanking_seeds, build_training_command, selected_checkpoint_from_log, matching_dataset
from reproducibility.experiments.full176_seed_repeats.summarize import validate_alignment


class Full176SeedContract(unittest.TestCase):
    def test_summary_catches_permuted_track_labels_or_observations(self):
        y = np.array([[[1., 2.]]])
        validate_alignment(['A', 'B'], ['A', 'B'], y, y.copy())
        with self.assertRaises(ValueError):
            validate_alignment(['A', 'B'], ['B', 'A'], y, y)
        with self.assertRaises(ValueError):
            validate_alignment(['A', 'B'], ['A', 'B'], y, y[..., ::-1])

    def test_flanks_are_relative_to_verified_canonical_seed(self):
        self.assertEqual(flanking_seeds(42), [41, 43])
        self.assertEqual(flanking_seeds(43), [42, 44])

    def test_obsolete_targets_do_not_match_even_with_same_split(self):
        expected = {'sequences.bed': 'same', 'statistics.json': 'same', 'targets.txt': 'new', 'tfrecords/test-0.tfr': 'new_tensor'}
        self.assertFalse(matching_dataset({**expected, 'targets.txt': 'old', 'tfrecords/test-0.tfr': 'old_tensor'}, expected))
        self.assertFalse(matching_dataset({'sequences.bed': 'same', 'statistics.json': 'same'}, expected))
        self.assertTrue(matching_dataset(expected, expected))

    def test_use_actual_saved_epoch_not_absolute_rounded_loss_minimum(self):
        log = '\n'.join(['[Train] Epoch 1 - Avg Loss: 12.0000', '[Valid] Epoch 1 - Avg Loss: 10.0000',
                          '[INFO] New best model found. Saving...', '[Valid] Epoch 2 - Avg Loss: 9.9995',
                          '[Valid] Epoch 3 - Avg Loss: 9.9989', '[INFO] New best model found. Saving...',
                          '[Valid] Epoch 4 - Avg Loss: 9.9988', '[INFO] Training complete. Best model saved to: fixture'])
        result = selected_checkpoint_from_log(log)
        self.assertEqual(result['checkpoint_epoch_one_based'], 3)
        self.assertEqual(result['termination_epoch_one_based'], 4)
        self.assertEqual(result['validation_poisson_nll_rounded_from_log'], 9.9989)

    def test_skipped_batches_are_reported_separately(self):
        log = '[WARN] Skipping NaN/Inf batch in training\n[WARN] Skipping NaN/Inf batch in validation\n[OOM] Clearing cache, skipping batch'
        result = selected_checkpoint_from_log(log)
        self.assertEqual(result['skipped_nonfinite_training_batches'], 1)
        self.assertEqual(result['skipped_nonfinite_validation_batches'], 1)
        self.assertEqual(result['oom_batches'], 1)

    def test_all176_outputs_and_original_trainer_interface(self):
        cfg = dict(python='python', base_model='/original/mammalian', data='/canonical/data')
        a = build_training_command(cfg, Path('/fresh/run'), 41)
        b = build_training_command(cfg, Path('/fresh/run'), 43)
        self.assertEqual([i for i, (x, y) in enumerate(zip(a, b)) if x != y], [a.index('--seed') + 1])
        for option, expected in [('--num_tracks', '176'), ('--epochs', '100'), ('--warmup_steps', '625'), ('--accum_steps', '8')]:
            self.assertEqual(a[a.index(option) + 1], expected)
        self.assertEqual(a[a.index('--base_model') + 1], '/original/mammalian')
        self.assertNotIn('--target_indices', a)
        self.assertNotIn('--amp-mode', a)  # Archived trainer fixes FP16 internally.


if __name__ == '__main__':
    unittest.main()
