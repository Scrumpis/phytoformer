"""CPU contracts against plausible orientation, identity, and selection errors."""
import unittest
import numpy as np
import pandas as pd
from analysis import matrix_from_pairs, check_metadata, class_maxima, balanced_draw, pearson

class Contracts(unittest.TestCase):
    def test_matrix_orientation_and_duplicate_cells(self):
        t=pd.DataFrame({'pred_idx':[1,0,1,0], 'targ_idx':[1,0,0,1], 'pearson':[4,1,3,2]})
        np.testing.assert_array_equal(matrix_from_pairs(t,2,2),[[1,2],[3,4]])
        with self.assertRaises(ValueError): matrix_from_pairs(pd.concat([t,t.iloc[:1]]),2,2)
    def test_metadata_permutation_rejected(self):
        a=pd.DataFrame({'index':[0,1],'identifier':['a','b'],'description':['x','y']})
        b=a.rename(columns={'description':'raw_description'})
        check_metadata(a,b)
        with self.assertRaises(ValueError): check_metadata(a,b.iloc[::-1])
    def test_class_selection_not_global_winner(self):
        m=np.array([[.9,.1],[.8,.2],[.3,.7]])
        np.testing.assert_allclose(class_maxima(m,{'a':np.array([0,1]),'b':np.array([2])}),[[.9,.3],[.2,.7]])
    def test_balanced_null_uses_identical_candidates(self):
        m=np.arange(24).reshape(6,4)/24; groups={'a':np.array([0,1,2]),'b':np.array([3,4,5])}
        o,n=balanced_draw(m,-m,groups,2,np.random.default_rng(7))
        self.assertTrue(np.all(o+n>0))
        o,n=balanced_draw(m,m,groups,2,np.random.default_rng(7))
        np.testing.assert_array_equal(o,n)
        with self.assertRaises(ValueError): balanced_draw(m,m,groups,4,np.random.default_rng(7))
    def test_correlation_independent_analytic_expectation(self):
        self.assertAlmostEqual(pearson([0,1,2],[4,2,0]),-1)
        self.assertAlmostEqual(pearson([0,1,0],[1,0,-1]),0)

if __name__=='__main__': unittest.main()
