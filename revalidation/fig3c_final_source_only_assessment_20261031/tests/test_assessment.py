"""Small deterministic checks for realistic coordinate, tie and metric defects."""
import itertools
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import assess as e


class AssessmentTests(unittest.TestCase):
    def test_ties_kept_whole_and_gaps_windows_break_runs(self):
        bins = [e.c.SignalBin('c', 0, 128, 8, 'w1'),
                e.c.SignalBin('c', 128, 256, 8, 'w1'),
                e.c.SignalBin('c', 256, 384, 8, 'w2'),
                e.c.SignalBin('c', 512, 640, 8, 'w2')]
        calls = e.c.call_percentile(bins, .01)
        self.assertEqual([(v.start, v.end) for v in calls], [(0, 256), (256, 384), (512, 640)])
        self.assertEqual(e.c.percentile_cutoff(bins, .01), 8)

    def test_clip_both_sides_and_keep_difficult_crossers(self):
        mask = [e.a.I('c', 100, 300), e.a.I('c', 400, 500)]
        pred = e.intersect([e.a.I('c', 0, 600)], mask)
        ref = e.intersect([e.a.I('c', 200, 450)], mask)
        self.assertEqual([(v.s, v.e) for v in pred], [(100, 300), (400, 500)])
        self.assertEqual([(v.s, v.e) for v in ref], [(200, 300), (400, 450)])
        self.assertEqual(e.bp(pred), 300)

    def test_matching_denominators_and_halfopen_edges(self):
        pred = [e.a.I('c', 0, 512)]
        ref = [e.a.I('c', 0, 128), e.a.I('c', 384, 512)]
        rows, _ = e.evaluate(pred, ref, [e.a.I('c', 0, 1024)], {})
        self.assertEqual((rows[0]['TP'], rows[0]['precision'], rows[0]['recall']), (1, 1, .5))
        self.assertEqual(rows[0]['recovered_references_any'], 2)
        self.assertEqual(rows[1]['TP'], 0)
        self.assertEqual(e.a.graph([e.a.I('c', 512, 640)], ref), [[]])
        self.assertEqual(e.a.metrics([e.a.I('c', 0, 128)], [e.a.I('c', 0, 256)], .5)[0]['TP'], 1)

    def test_matcher_finds_augmenting_path_and_matches_bruteforce(self):
        self.assertEqual(len(e.a.matching([[0, 1], [0]], 2)), 2)
        for flags in itertools.product([0, 1], repeat=6):
            adj = [[j for j in range(3) if flags[3*i+j]] for i in range(2)]
            brute = max(sum(v >= 0 for v in z) for z in itertools.product(range(-1, 3), repeat=2)
                        if len([v for v in z if v >= 0]) == len(set(v for v in z if v >= 0))
                        and all(v < 0 or v in adj[i] for i, v in enumerate(z)))
            self.assertEqual(len(e.a.matching(adj, 3)), brute)

    def test_promoter_budget_uses_whole_distance_shells(self):
        masks = [e.a.I('c', 0, 1000)]
        tss = {'c': [100, 900]}
        pred, radius = e.match_budget(tss, masks, 100)
        self.assertEqual(radius, 24)  # 98 vs 102 bp: equal error, choose smaller radius.
        self.assertEqual(e.bp(pred), 98)
        self.assertEqual([(v.s, v.e) for v in pred], [(76, 125), (876, 925)])
        # Baseline has no reference argument, and missing annotation remains a coverage limitation.
        pred, _ = e.match_budget({}, masks, 100)
        self.assertEqual(pred, [])

    def test_circular_shift_preserves_bp_and_never_crosses_mask_gaps(self):
        masks = [e.a.I('c', 0, 100), e.a.I('c', 200, 300)]
        pred = [e.a.I('c', 0, 30), e.a.I('c', 270, 300)]
        p1, shifts = e.rotate(pred, masks, 20261031)
        p2, shifts2 = e.rotate(pred, masks, 20261031)
        self.assertEqual(p1, p2)
        self.assertEqual(shifts, shifts2)
        self.assertEqual(e.bp(p1), 60)
        self.assertTrue(all(any(m.ch==v.ch and m.s<=v.s<v.e<=m.e for m in masks) for v in p1))

    def test_gff_strand_and_one_based_coordinates(self):
        import tempfile
        with tempfile.TemporaryDirectory() as directory:
            gff = Path(directory)/'tiny.gff'
            gff.write_text('c\tx\tgene\t11\t30\t.\t+\t.\tID=plus\n'
                           'c\tx\tgene\t41\t80\t.\t-\t.\tID=minus\n')
            tss, _ = e.load_gff(gff, {'c': 100})
            self.assertEqual(tss, {'c': [10, 79]})
            self.assertEqual(e.distance(e.a.I('c', 11, 20), tss), 1)


if __name__ == '__main__':
    unittest.main()
