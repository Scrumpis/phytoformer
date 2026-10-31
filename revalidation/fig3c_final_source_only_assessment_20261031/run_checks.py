#!/usr/bin/env python3
"""Run targeted assessment tests plus relevant existing unittest suites in SIF."""
import runpy
import sys
import unittest
from pathlib import Path

P=Path(__file__).resolve().parent
R=P.parents[1]
sys.path.insert(0,str(R))
sys.path.insert(0,str(P))
suite=unittest.TestSuite()
for path in [P/'tests/test_assessment.py',R/'tests/test_chromatin_caller.py',
             R/'tests/publication_readiness/test_zero_shot_boundary_geometry.py',
             R/'tests/publication_readiness/test_merge_terminal_predictions.py']:
    namespace=runpy.run_path(str(path))
    for value in namespace.values():
        if isinstance(value,type) and issubclass(value,unittest.TestCase):
            suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(value))
result=unittest.TextTestRunner(verbosity=2).run(suite)
sys.exit(not result.wasSuccessful())
