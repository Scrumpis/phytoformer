#!/usr/bin/env python3
import runpy,sys,unittest
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
sys.path.insert(0,str(R));sys.path.insert(0,str(P))
suite=unittest.TestSuite()
paths=[P/'tests/test_metrics.py',R/'revalidation/fig3c_final_source_only_assessment_20261031/tests/test_assessment.py',
       R/'tests/test_chromatin_caller.py',R/'tests/publication_readiness/test_zero_shot_boundary_geometry.py',
       R/'tests/publication_readiness/test_merge_terminal_predictions.py']
for path in paths:
    for value in runpy.run_path(str(path)).values():
        if isinstance(value,type) and issubclass(value,unittest.TestCase):
            suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(value))
result=unittest.TextTestRunner(verbosity=2).run(suite)
sys.exit(not result.wasSuccessful())
