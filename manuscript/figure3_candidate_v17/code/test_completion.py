"""Detect wrong denominator, dropped ties, zero imputation and BED bin origin changes."""
import unittest
import numpy as np
import pandas as pd
from compute import independent_counts, retrieval

class CompletionTests(unittest.TestCase):
    def test_tied_sets_use_actual_sizes_not_nominal_fraction(self):
        df=retrieval.add_scaled_columns(pd.DataFrame({'pred':[0,1,2,3,3], 'true':[0,1,3,3,2]}),'rank')
        counts,_=independent_counts(df,0.2)
        self.assertEqual(counts[:4],(5,2,2,1))
        self.assertAlmostEqual(counts[-1],1.25)
        _,summary,_,_=retrieval.compute_peak_metrics(df,0.2)
        self.assertEqual(summary['fold_enrichment_over_random'],counts[-1])

    def test_zero_overlap_is_valid_zero(self):
        df=retrieval.add_scaled_columns(pd.DataFrame({'pred':[3,2,1,0], 'true':[0,1,2,3]}),'rank')
        counts,_=independent_counts(df,0.25)
        self.assertEqual(counts[3],0)
        self.assertEqual(counts[-1],0)

    def test_nonfinite_rank_is_rejected(self):
        with self.assertRaises(AssertionError):
            independent_counts(pd.DataFrame({'pred_scaled':[1,np.nan], 'true_scaled':[0,1]}),0.5)

    def test_bins_start_at_bed_origin(self):
        self.assertEqual(list(retrieval.iter_bins([('scaffold_1',17,273)],128)),[('scaffold_1',17,145),('scaffold_1',145,273)])

if __name__=='__main__':
    unittest.main()
