"""Independent expected values for the manuscript's region AP mathematics."""
from pathlib import Path
import sys
import tempfile
import unittest
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'reproducibility/analyses/fig3c'))
import independent_math as independent
import production_math as production


class RegionalAP(unittest.TestCase):
    def test_exact_score_ties_are_not_broken_by_row_order(self):
        y=np.array([1,0,1],bool);s=np.array([2.,2.,1.])
        self.assertAlmostEqual(independent.ap(y,s),7/12)
        self.assertAlmostEqual(production.pr_curve(y,s)[0],7/12)
        self.assertAlmostEqual(independent.ap(y[[1,0,2]],s[[1,0,2]]),7/12)

    def test_constant_score_ap_is_positive_prevalence(self):
        self.assertEqual(production.pr_curve(np.array([1,0,0,1],bool),np.zeros(4))[0],.5)
        self.assertEqual(independent.ap(np.array([1,0,0,1],bool),np.zeros(4)),.5)

    def test_partial_bin_weights_and_half_open_mask(self):
        coordinates=np.array([0,128]);values=np.array([2.,6.]);regions=np.array([[64,256]])
        mean,maximum,bp=production.gene_summaries(coordinates,values,regions,np.array([[0,256]]))
        self.assertEqual(bp.tolist(),[192]);self.assertAlmostEqual(mean[0],14/3);self.assertEqual(maximum[0],6)
        matrix=independent.weights(regions,coordinates)
        self.assertEqual(matrix.toarray().tolist(),[[64.,128.]])
        other,other_max=independent.summaries(matrix,values)
        self.assertAlmostEqual(other[0],14/3);self.assertEqual(other_max[0],6)
        mask=np.array([[0,128],[256,384]]);queries=np.array([[128,256],[127,257]])
        self.assertEqual(independent.cover(queries,mask).tolist(),[0,2])
        self.assertEqual(production.covered(queries,mask).tolist(),[0,2])

    def test_source_group_means_differ_from_channel_pooling(self):
        # Two channels from one study and one from another: equal study weights.
        rows={'study_a':[.9,.7],'study_b':[.2]}
        value=np.mean([np.mean(v) for v in rows.values()])
        self.assertAlmostEqual(value,.5)
        self.assertNotAlmostEqual(value,np.mean([.9,.7,.2]))


if __name__=='__main__':unittest.main()
