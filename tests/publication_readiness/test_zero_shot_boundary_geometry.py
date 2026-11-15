"""Synthetic BigWig contracts for zero-shot chromosome window boundaries."""

import tempfile
import unittest
from pathlib import Path

import pyBigWig
import torch

from zero_shot.run_zero_shot import (
    open_bw_writers,
    plan_input_starts,
    terminal_window_and_emit_start,
    write_window_to_bws,
)


BIN_BP = 128
SEQUENCE_BP = 196_608
TARGET_BINS = 896
TARGET_SPAN_BP = BIN_BP * TARGET_BINS
OFFSET_BP = (SEQUENCE_BP - TARGET_SPAN_BP) // 2
STRIDE_BP = TARGET_SPAN_BP


class ZeroShotBoundaryGeometryTest(unittest.TestCase):
    def _write_chromosome(self, chrom_len, stride_bp=STRIDE_BP):
        with tempfile.TemporaryDirectory(prefix="phytoformer-boundary-") as tmp:
            rows = [
                {"index": 0, "identifier": "track_a"},
                {"index": 1, "identifier": "track_b"},
            ]
            writers, last_written = open_bw_writers(
                tmp, {"ChrSynthetic": chrom_len}, rows, BIN_BP
            )
            try:
                for window_index, input_start in enumerate(
                    plan_input_starts(chrom_len, SEQUENCE_BP, stride_bp, BIN_BP)
                ):
                    # Distinct values make track/window ordering errors observable.
                    predictions = torch.empty((TARGET_BINS, 2), dtype=torch.float32)
                    predictions[:, 0] = window_index + 1
                    predictions[:, 1] = 1000 + window_index
                    write_window_to_bws(
                        "ChrSynthetic",
                        input_start + OFFSET_BP,
                        BIN_BP,
                        predictions,
                        writers,
                        chrom_len,
                        [0, 1],
                        last_written,
                        warn_label="(synthetic-test)",
                    )
            finally:
                for writer in writers.values():
                    writer.close()

            results = {}
            for index, row in enumerate(rows):
                path = Path(tmp) / "predictions" / f"{row['identifier']}.pred.bin{BIN_BP}.bw"
                with pyBigWig.open(str(path)) as bigwig:
                    self.assertEqual(bigwig.chroms(), {"ChrSynthetic": chrom_len})
                    results[index] = bigwig.intervals("ChrSynthetic") or ()
            return results

    def test_terminal_remainders_keep_one_contiguous_global_bin_grid(self):
        # Include exact alignment, sub-bin remainders, and the Chr1 remainder
        # from the bounded run (68,119 bp past the preceding regular start).
        for terminal_extension in (512, 513, 535, 639, 640, 767, 68_119):
            terminal_remainder = terminal_extension % BIN_BP
            with self.subTest(terminal_extension=terminal_extension):
                chrom_len = SEQUENCE_BP + 3 * STRIDE_BP + terminal_extension
                starts = plan_input_starts(chrom_len, SEQUENCE_BP, STRIDE_BP, BIN_BP)
                self.assertEqual(starts[-1] % BIN_BP, 0)
                results = self._write_chromosome(chrom_len)
                intervals_a = list(results[0])
                intervals_b = list(results[1])

                self.assertEqual(
                    [(start, end) for start, end, _ in intervals_a],
                    [(start, end) for start, end, _ in intervals_b],
                    "all target tracks must share identical coordinates",
                )
                self.assertTrue(intervals_a)
                self.assertEqual(intervals_a[0][0], OFFSET_BP)
                self.assertEqual(intervals_a[0][0] % BIN_BP, OFFSET_BP % BIN_BP)
                self.assertEqual(intervals_a[-1][1] % BIN_BP, OFFSET_BP % BIN_BP)

                for start, end, _value in intervals_a:
                    self.assertEqual(end - start, BIN_BP, "do not emit partial bins")
                    self.assertLessEqual(end, chrom_len)
                for previous, current in zip(intervals_a, intervals_a[1:]):
                    self.assertEqual(previous[1], current[0], "unexpected gap or overlap")

                aligned_final_input_start = (
                    (chrom_len - SEQUENCE_BP) // BIN_BP
                ) * BIN_BP
                expected_end = aligned_final_input_start + OFFSET_BP + TARGET_SPAN_BP
                self.assertEqual(intervals_a[-1][1], expected_end)
                self.assertEqual(chrom_len - expected_end, OFFSET_BP + terminal_remainder % BIN_BP)

                # Per-track data must remain associated with the requested channel.
                self.assertEqual(intervals_a[0][2], 1.0)
                self.assertEqual(intervals_b[0][2], 1000.0)

    def test_overlapping_internal_windows_drop_only_duplicate_bins(self):
        stride_bp = TARGET_SPAN_BP // 2
        terminal_remainder = 23
        chrom_len = SEQUENCE_BP + 5 * stride_bp + terminal_remainder
        results = self._write_chromosome(chrom_len, stride_bp=stride_bp)
        intervals_a = list(results[0])
        intervals_b = list(results[1])

        self.assertEqual(
            [(start, end) for start, end, _ in intervals_a],
            [(start, end) for start, end, _ in intervals_b],
        )
        self.assertTrue(intervals_a)
        self.assertEqual(intervals_a[0][0], OFFSET_BP)
        self.assertEqual(intervals_a[0][0] % BIN_BP, OFFSET_BP % BIN_BP)
        for previous, current in zip(intervals_a, intervals_a[1:]):
            self.assertEqual(previous[1], current[0], "overlap suppression created a gap")
        self.assertTrue(all(end - start == BIN_BP for start, end, _ in intervals_a))
        self.assertEqual(
            intervals_a[-1][1],
            ((chrom_len - SEQUENCE_BP) // BIN_BP) * BIN_BP
            + OFFSET_BP + TARGET_SPAN_BP,
        )
        self.assertTrue(
            all(abs(value_b - value_a - 999.0) < 1e-6
                for (_s1, _e1, value_a), (_s2, _e2, value_b)
                in zip(intervals_a, intervals_b))
        )

    def test_chromosomes_shorter_than_input_have_no_windows(self):
        self.assertEqual(
            plan_input_starts(SEQUENCE_BP - 1, SEQUENCE_BP, STRIDE_BP, BIN_BP), []
        )

    def test_exact_input_length_emits_only_the_central_complete_bins(self):
        chrom_len = SEQUENCE_BP
        starts = plan_input_starts(chrom_len, SEQUENCE_BP, STRIDE_BP, BIN_BP)
        self.assertEqual(starts, [0])
        results = self._write_chromosome(chrom_len)
        expected_start = (SEQUENCE_BP - TARGET_SPAN_BP) // 2
        expected_end = expected_start + TARGET_SPAN_BP
        for intervals in results.values():
            self.assertEqual(
                [(s, e) for s, e, _value in intervals],
                [(s, s + BIN_BP) for s in range(expected_start, expected_end, BIN_BP)],
            )
            self.assertLess(expected_end, chrom_len)

    def test_stride_larger_than_output_span_documents_exact_gaps(self):
        # The supported geometry allows a stride greater than the output span;
        # this deliberately leaves one 128 bp gap between adjacent windows.
        stride_bp = TARGET_SPAN_BP + BIN_BP
        terminal_remainder = 23
        chrom_len = SEQUENCE_BP + 3 * stride_bp + terminal_remainder
        expected_input_starts = [0, stride_bp, 2 * stride_bp, 3 * stride_bp]
        self.assertEqual(
            plan_input_starts(chrom_len, SEQUENCE_BP, stride_bp, BIN_BP),
            expected_input_starts,
        )
        results = self._write_chromosome(chrom_len, stride_bp=stride_bp)

        # Independently construct the expected interval sequence from the
        # documented Enformer center offset, output span, and explicit starts.
        expected = []
        for input_start in expected_input_starts:
            output_start = input_start + OFFSET_BP
            expected.extend(
                (start, start + BIN_BP)
                for start in range(output_start, output_start + TARGET_SPAN_BP, BIN_BP)
            )
        for intervals in results.values():
            observed = [(s, e) for s, e, _value in intervals]
            self.assertEqual(observed, expected)
            gaps = [current[0] - previous[1] for previous, current in zip(observed, observed[1:])]
            self.assertEqual(gaps.count(BIN_BP), 3)
            self.assertEqual([gap for gap in gaps if gap], [BIN_BP] * 3)
            self.assertTrue(all((s % BIN_BP) == (OFFSET_BP % BIN_BP) for s, _e in observed))
            self.assertEqual(
                chrom_len - observed[-1][1],
                OFFSET_BP + terminal_remainder,
            )

    def test_terminal_only_plan_matches_full_tiling_new_contribution(self):
        for extension in (128, 255, 535, 68_119):
            with self.subTest(extension=extension):
                chrom_len = SEQUENCE_BP + 3 * STRIDE_BP + extension
                starts = plan_input_starts(chrom_len, SEQUENCE_BP, STRIDE_BP, BIN_BP)
                terminal = terminal_window_and_emit_start(
                    chrom_len, SEQUENCE_BP, STRIDE_BP, BIN_BP, TARGET_BINS
                )
                self.assertIsNotNone(terminal)
                input_start, emit_start = terminal
                self.assertEqual(input_start, starts[-1])
                self.assertEqual(emit_start, starts[-2] + OFFSET_BP + TARGET_SPAN_BP)
                self.assertEqual(emit_start % BIN_BP, OFFSET_BP % BIN_BP)

                # Independently determine the intervals retained from the final
                # window after the preceding regular window has emitted its span.
                final_output_start = input_start + OFFSET_BP
                final_output_end = min(final_output_start + TARGET_SPAN_BP, chrom_len)
                expected = [
                    (s, s + BIN_BP)
                    for s in range(final_output_start, final_output_end, BIN_BP)
                    if s >= emit_start
                ]
                self.assertTrue(expected)
                self.assertEqual(expected[0][0], emit_start)
                self.assertEqual(
                    [b - a for (a, _), (b, _) in zip(expected, expected[1:])],
                    [BIN_BP] * (len(expected) - 1),
                )

        aligned = SEQUENCE_BP + 2 * STRIDE_BP
        self.assertIsNone(
            terminal_window_and_emit_start(
                aligned, SEQUENCE_BP, STRIDE_BP, BIN_BP, TARGET_BINS
            )
        )



# Promoted independent review contracts: literal/physical coordinate oracles and
# a context-sensitive sentinel; no neural weights or baseline source duplication.
import contextlib
import csv
import hashlib
import io
import sys
from unittest.mock import patch
from zero_shot import run_zero_shot as candidate

S=196608; B=128; T=114688; C=40960; N=896
def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def allowed_bins(length):
    if length < 196608:
        return []
    return [(g,g+128) for g in range(0,length,128) if g>=40960 and g+128+40960<=length]
def read_intervals(path,chrom='chrA'):
    with pyBigWig.open(str(path)) as handle:
        return list(handle.intervals(chrom) or ())

class IndependentGeometry(unittest.TestCase):
    def test_literal_window_table(self):
        cases={196607:[],196608:[0],196609:[0],196735:[0],196736:[0,128],196737:[0,128],
               311295:[0,114560],311296:[0,114688],311423:[0,114688],311424:[0,114688,114816],
               608791:[0,114688,229376,344064,412160]}
        for length,expected in cases.items():
            with self.subTest(length=length):
                self.assertEqual(candidate.plan_input_starts(length,S,T,B),expected)

    def test_all_terminal_residues_independent_physical_coverage(self):
        for q in [0,1,3]:
            for remainder in range(128):
                length=S+q*T+128+remainder
                plan=candidate.plan_input_starts(length,S,T,B)
                seen=[];end=-1
                for start in plan:
                    self.assertGreaterEqual(start,0);self.assertLessEqual(start+S,length)
                    self.assertEqual(start%128,0)
                    for j in range(896):
                        interval=(start+40960+j*128,start+40960+(j+1)*128)
                        if interval[0]>=end:seen.append(interval);end=interval[1]
                self.assertEqual(seen,allowed_bins(length),(q,remainder))

    def test_real_writer_matches_independent_bins_at_critical_lengths(self):
        lengths=[196608,196609,196735,196736,196737,311295,311296,311297,311423,311424,608791]
        for length in lengths:
            with self.subTest(length=length),tempfile.TemporaryDirectory() as d:
                rows=[{'index':0,'identifier':'x'}]
                writers,last=candidate.open_bw_writers(d,{'chrA':length},rows,B)
                try:
                    for i,start in enumerate(candidate.plan_input_starts(length,S,T,B)):
                        candidate.write_window_to_bws('chrA',start+C,B,torch.full((896,1),float(i+1)),writers,length,[0],last)
                finally:writers[0].close()
                got=read_intervals(Path(d)/'predictions/x.pred.bin128.bw')
                self.assertEqual([(a,b) for a,b,v in got],allowed_bins(length))

    def test_literal_terminal_only_cutoff_and_absence(self):
        expected={196608:None,196609:None,196735:None,196736:(128,155648),196737:(128,155648),
                  311296:None,311423:None,311424:(114816,270336),608791:(412160,499712)}
        for length,value in expected.items():
            self.assertEqual(candidate.terminal_window_and_emit_start(length,S,T,B,N),value,length)

    def test_invalid_helper_parameters_are_rejected(self):
        for args in [(S,0,T,B),(S,S,0,B),(S,S,T,0),(S,S,129,B)]:
            with self.assertRaises(ValueError):candidate.plan_input_starts(*args)

    def test_half_stride_full_writer_has_no_gaps(self):
        length=426113;plan=candidate.plan_input_starts(length,S,T//2,B)
        got=[];last=-1
        for start in plan:
            for j in range(896):
                interval=(start+C+j*B,start+C+(j+1)*B)
                if interval[0]>=last:got.append(interval);last=interval[1]
        self.assertEqual(got,allowed_bins(length))

class ContextSentinel(torch.nn.Module):
    """No weights: sentinel depends only on the first input base, preserving output shape."""
    def __init__(self):
        super().__init__()
        self.calls = 0
    def forward(self,x):
        self.calls += 1
        v=x[:,0,:].argmax(-1).float()+1
        out=v[:,None,None].repeat(1,896,2)
        out[:,:,1]+=1000
        return out

class EntryPointChecks(unittest.TestCase):
    def invoke(self,mod,base,length=311425,extra=(),out=None,chroms=None,on_load=None):
        base=Path(base);base.mkdir(exist_ok=True)
        fasta=base/'input.fa';targets=base/'targets.tsv'
        sequence=list('A'*length)
        if length>114817:sequence[114816]='G';sequence[114817]='C'
        if chroms is None:chroms=[('chrA',''.join(sequence))]
        fasta.write_text(''.join('>'+name+'\n'+seq+'\n' for name,seq in chroms))
        with targets.open('w',newline='') as f:
            w=csv.writer(f,delimiter='\t');w.writerow(['index','genome','identifier','file','sum_stat','description'])
            for i in range(2):w.writerow([i,'3','track_'+str(i),'unused','sum','fixture'])
        out=Path(out or base/'result')
        args=['inference','--targets',str(targets),'--fasta',str(fasta),'--outdir',str(out),
              '--checkpoint','unused.pt','--device','cpu','--dtype','fp32','--min-chrom-len','0',*extra]
        self.last_model = ContextSentinel()
        def load_fixture(**kwargs):
            if on_load is not None:
                on_load()
            return self.last_model, 'single', 'fixture', 2
        with patch.object(sys, 'argv', args), patch.object(mod, 'load_model_finetuned', side_effect=load_fixture) as loader, contextlib.redirect_stdout(io.StringIO()):
            self.last_loader = loader
            mod.main()
        return out

    def test_corrected_context_and_coordinates_differ_from_literal_historical_tail(self):
        # The old run's literal tail is [270337,270465), value2 for this sentinel.
        # The expected corrected coordinates are specified independently of planning.
        with tempfile.TemporaryDirectory() as d:
            out=self.invoke(candidate, d)
            observed=read_intervals(out/'predictions/track_0.pred.bin128.bw')
            expected_prefix=[(g,g+128,1.0) for g in range(40960,270336,128)]
            self.assertEqual(observed[:-1], expected_prefix)
            self.assertEqual(observed[-1], (270336,270464,3.0))
            self.assertNotEqual(observed[-1], (270337,270465,2.0))

    def test_exact_regular_boundary_matches_literal_legacy_outputs(self):
        with tempfile.TemporaryDirectory() as d:
            out=self.invoke(candidate,d,length=311296)
            observed=read_intervals(out/'predictions/track_0.pred.bin128.bw')
            self.assertEqual(observed,[(g,g+128,1.0) for g in range(40960,270336,128)])

    def test_terminal_only_equals_full_S_final_bin(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            full=self.invoke(candidate,root/'full')
            tail=self.invoke(candidate,root/'tail',extra=['--chromosomes','chrA','--terminal-only'])
            f=read_intervals(full/'predictions/track_0.pred.bin128.bw')
            t=read_intervals(tail/'predictions/track_0.pred.bin128.bw')
            self.assertEqual(t,[(270336,270464,3.0)])
            self.assertEqual(t,f[-1:])

    def test_chromosome_selection_preserves_exact_names(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            out=self.invoke(candidate,root/'run',extra=['--chromosomes','chrB'],chroms=[('chrA','A'*S),('chrB','C'*S)])
            with pyBigWig.open(str(out/'predictions/track_0.pred.bin128.bw')) as h:self.assertEqual(h.chroms(),{'chrB':S})
            with self.assertRaisesRegex(SystemExit,'absent'):
                self.invoke(candidate,root/'bad',extra=['--chromosomes','ChrB'],chroms=[('chrA','A'*S),('chrB','C'*S)])

    def test_terminal_only_requires_explicit_selection(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(SystemExit,'requires an explicit'):
                self.invoke(candidate,d,extra=['--terminal-only'])

    def test_terminal_only_must_not_overwrite_existing_full_prediction(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            out=self.invoke(candidate,root/'run')
            bw=out/'predictions/track_0.pred.bin128.bw';before=digest(bw)
            try:self.invoke(candidate,root/'run',out=out,extra=['--chromosomes','chrA','--terminal-only'])
            except (SystemExit,ValueError,FileExistsError):pass
            self.assertEqual(digest(bw),before,'Existing full predictions were replaced by terminal-only output')

    def test_existing_empty_output_is_rejected_before_model_loading(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/'existing';out.mkdir()
            with self.assertRaisesRegex(SystemExit,'distinct new'):
                self.invoke(candidate,Path(d)/'run',out=out,extra=['--terminal-only','--chromosomes','chrA'])
            self.last_loader.assert_not_called()
            self.assertEqual(list(out.iterdir()),[])

    def test_terminal_only_rejects_symlink_and_dangling_output_aliases(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);existing=root/'existing';existing.mkdir();(existing/'keep').write_text('original')
            for name,target in [('alias',existing),('dangling',root/'missing')]:
                alias=root/name;alias.symlink_to(target,target_is_directory=True)
                with self.assertRaisesRegex(SystemExit,'distinct new'):
                    self.invoke(candidate,root/'run',out=alias,extra=['--terminal-only','--chromosomes','chrA'])
                self.last_loader.assert_not_called()
            self.assertEqual((existing/'keep').read_text(),'original')
            self.assertFalse((root/'missing').exists())

    def test_terminal_only_reservation_rechecks_destination_after_setup(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);out=root/'raced'
            def other_process():
                out.mkdir();(out/'keep').write_text('concurrent owner')
            with self.assertRaisesRegex(SystemExit,'distinct new'):
                self.invoke(candidate,root/'run',out=out,on_load=other_process,extra=['--terminal-only','--chromosomes','chrA'])
            self.assertEqual((out/'keep').read_text(),'concurrent owner')
            self.assertEqual(self.last_model.calls,0)
            self.assertFalse((out/'predictions').exists())

    def test_short_chromosome_has_valid_empty_output_and_no_forward_pass(self):
        with tempfile.TemporaryDirectory() as d:
            out=self.invoke(candidate,d,length=196607)
            self.assertEqual(self.last_model.calls,0)
            with pyBigWig.open(str(out/'predictions/track_0.pred.bin128.bw')) as handle:
                self.assertEqual(handle.header()['nBasesCovered'],0)


class AdditionalGeometrySafety(unittest.TestCase):
    def test_all_sub_bin_terminal_extensions_have_no_novel_windows(self):
        for q in (0,1,3):
            for residue in range(128):
                length=196608+q*114688+residue
                self.assertIsNone(candidate.terminal_window_and_emit_start(length,196608,114688,128,896))
                self.assertEqual(len(candidate.plan_input_starts(length,196608,114688,128)),q+1)


if __name__ == "__main__":
    unittest.main()
