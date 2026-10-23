import unittest
import numpy as np
from robustness import moment_r

class WindowContracts(unittest.TestCase):
    def test_sufficient_statistics_match_independent_correlations_after_removal(self):
        from scipy.stats import pearsonr
        x=np.array([[0.,1.,4.],[3.,2.,9.],[7.,5.,2.]])
        y=np.array([[8.,4.,1.],[5.,6.,0.],[3.,2.,1.]])
        sx=x.sum(1);sy=y.sum(1);sxx=(x*x).sum(1);syy=(y*y).sum(1);sxy=(x*y).sum(1)
        actual=moment_r(6,sx.sum()-sx,sy.sum()-sy,sxx.sum()-sxx,syy.sum()-syy,sxy.sum()-sxy)
        expected=[pearsonr(np.delete(x,i,axis=0).ravel(),np.delete(y,i,axis=0).ravel()).statistic for i in range(3)]
        np.testing.assert_allclose(actual,expected,atol=1e-14)
    def test_constant_windows_remain_undefined(self):
        self.assertTrue(np.isnan(moment_r(3,np.array([3.]),np.array([3.]),np.array([3.]),np.array([3.]),np.array([3.]))[0]))

if __name__=='__main__':unittest.main()
