import sys
import unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import metrics as m

class RankingTests(unittest.TestCase):
    def test_perfect_reverse_and_ties(self):
        self.assertEqual(m.from_counts([2,0],[0,3])['auroc'],1)
        self.assertEqual(m.from_counts([2,0],[0,3])['ap'],1)
        self.assertEqual(m.from_counts([0,2],[3,0])['auroc'],0)
        z=m.from_counts([2],[3]);self.assertEqual(z['auroc'],.5);self.assertEqual(z['ap'],.4)

    def test_fractional_bin_labels_equal_expanded_bases(self):
        from sklearn.metrics import roc_auc_score, average_precision_score
        scores=np.repeat([9,5,5,1],[4,2,3,5]);labels=np.array([1,1,0,0,1,0,1,0,0,0,0,0,0,0])
        levels,p,n,names=m.grouped([9,5,5,1],[2,1,1,0],[4,2,3,5],['c']*4)
        z=m.from_counts(p.sum(0),n.sum(0))
        self.assertAlmostEqual(z['auroc'],roc_auc_score(labels,scores))
        self.assertAlmostEqual(z['ap'],average_precision_score(labels,scores))

    def test_cluster_grouping_preserves_label_mass_and_ties(self):
        levels,p,n,names=m.grouped([9,9,1],[2,1,0],[4,2,5],['b','a','a'])
        self.assertEqual(levels.tolist(),[9,1]);self.assertEqual(names.tolist(),['a','b'])
        self.assertEqual(p.sum(),3);self.assertEqual(n.sum(),8)
        self.assertAlmostEqual(m.from_counts(p.sum(0),n.sum(0))['auroc'],(5+1.5)/8)

    def test_no_positive_clusters_not_false_zero_accuracy(self):
        self.assertTrue(np.isnan(m.from_counts([0],[100])['auroc']))

    def test_empty_high_score_groups_do_not_make_AP_nan(self):
        # Conditional promoter masks and cluster resampling can give top groups zero weight.
        z=m.from_counts([0,2,0],[0,0,3])
        self.assertEqual(z['ap'],1)
        self.assertEqual(z['auroc'],1)

if __name__=='__main__':unittest.main()
