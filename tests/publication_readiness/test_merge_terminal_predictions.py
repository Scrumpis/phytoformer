"""Synthetic contract test for non-destructive terminal BigWig overlays."""

import csv
import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pyBigWig


ROOT = Path(__file__).resolve().parents[2]
MERGER = ROOT / "reproducibility" / "protocols" / "merge_terminal_predictions.py"


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_bw(path, header, records):
    bw = pyBigWig.open(str(path), "w")
    bw.addHeader(header)
    for chrom, intervals in records.items():
        if intervals:
            bw.addEntries([chrom] * len(intervals), [x[0] for x in intervals],
                          ends=[x[1] for x in intervals], values=[x[2] for x in intervals])
    bw.close()


class MergeTerminalPredictionsTest(unittest.TestCase):
    def test_overlay_replaces_only_tail_and_preserves_sources(self):
        with tempfile.TemporaryDirectory(prefix="phytoformer-merge-") as tmp:
            root = Path(tmp)
            source_dir = root / "source"
            overlay_dir = root / "overlay"
            source_dir.mkdir()
            overlay_dir.mkdir()
            old_rows, overlay_rows = [], []
            for idx in range(2):
                ident = f"track_{idx}"
                old_path = source_dir / f"{ident}.bw"
                overlay_path = overlay_dir / f"{ident}.bw"
                base = float(idx + 1)
                write_bw(old_path, [("chrA", 311552), ("chrB", 196608)], {
                    "chrA": [(269952, 270080, base), (270080, 270208, base + 1),
                             (270208, 270336, base + 2), (270336, 270464, base + 3),
                             (270464, 270592, base + 4)],
                    "chrB": [(40960, 41088, base + 5)],
                })
                write_bw(overlay_path, [("chrA", 311552)], {
                    "chrA": [(270336, 270464, base + 9), (270464, 270592, base + 10)],
                })
                row = {"index": idx, "genome": "3", "identifier": ident,
                       "file": str(old_path), "sum_stat": "sum", "description": "fixture"}
                old_rows.append(row)
                overlay_rows.append({**row, "file": str(overlay_path)})
            original_hashes = [digest(row["file"]) for row in old_rows]

            def save_manifest(path, rows):
                with open(path, "w", newline="") as handle:
                    writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t")
                    writer.writeheader()
                    writer.writerows(rows)

            old_list, overlay_list = root / "old.tsv", root / "overlay.tsv"
            save_manifest(old_list, old_rows)
            save_manifest(overlay_list, overlay_rows)
            outdir = root / "merged"
            subprocess.run([
                sys.executable, str(MERGER), "--source-list", str(old_list),
                "--overlay-list", str(overlay_list), "--outdir", str(outdir),
                "--expected-total-bins", "2", "--expected-chromosomes", "1",
            ], check=True)

            for idx, row in enumerate(old_rows):
                self.assertEqual(digest(row["file"]), original_hashes[idx])
                merged_path = outdir / "predictions" / Path(row["file"]).name
                with pyBigWig.open(str(merged_path)) as bw:
                    self.assertEqual(bw.chroms(), {"chrA": 311552, "chrB": 196608})
                    self.assertEqual(list(bw.intervals("chrA")), [
                        (269952, 270080, float(idx + 1)), (270080, 270208, float(idx + 2)),
                        (270208, 270336, float(idx + 3)),
                        (270336, 270464, float(idx + 10)), (270464, 270592, float(idx + 11)),
                    ])
                    self.assertEqual(list(bw.intervals("chrB")), [(40960, 41088, float(idx + 6))])



# Promoted independent failure cases and transactional output contracts.
import json
import os
from unittest.mock import patch
from reproducibility.protocols import merge_terminal_predictions as merger

def _write_review_bw(path,records,length):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with pyBigWig.open(str(path),'w') as handle:
        handle.addHeader([('chrA',length)])
        if records:
            handle.addEntries(['chrA']*len(records),[x[0] for x in records],ends=[x[1] for x in records],values=[float(x[2]) for x in records])

class MergerAdversarialChecks(unittest.TestCase):
    def fixtures(self,root,duplicate=False,suffix=False,nan=False,bad_width=False,bad_seam=False,tracks=1,nan_track=None,remainder=0,invalid_value=None):
        root=Path(root);oldrows=[];newrows=[]
        for i in range(tracks):
            name='signal.bw' if duplicate else f'track_{i}.bw'
            old=root/'source'/str(i)/name;new=root/'overlay'/str(i)/name
            source=[(269952,270080,1+i),(270080,270208,2+i),(270208,270336,3+i),
                    (270336+remainder,270464+remainder,4+i),(270464+remainder,270592+remainder,5+i)]
            start=270337 if bad_seam else (270080 if suffix else 270336)
            end=start+127 if bad_width else start+128
            overlay=[(start,end,invalid_value if invalid_value is not None else (float('nan') if nan and (nan_track is None or i==nan_track) else 20+i)),(end,end+128,30+i)]
            _write_review_bw(old,source,311552+remainder);_write_review_bw(new,overlay,311552+remainder)
            row={'index':i,'genome':'3','identifier':f'track_{i}','file':str(old),'sum_stat':'sum','description':'fixture'}
            oldrows.append(row);newrows.append({**row,'file':str(new)})
        def manifest(p,rows):
            p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
            with p.open('w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter='\t');w.writeheader();w.writerows(rows)
        oldlist=root/'source.tsv';newlist=root/'overlay.tsv';manifest(oldlist,oldrows);manifest(newlist,newrows)
        return oldlist,newlist,oldrows,newrows,manifest

    def invoke(self,old,new,out,defaults=False):
        args=[sys.executable,str(ROOT/'reproducibility/protocols/merge_terminal_predictions.py'),'--source-list',str(old),'--overlay-list',str(new),'--outdir',str(out)]
        if not defaults:args+=['--expected-total-bins','2','--expected-chromosomes','1']
        return subprocess.run(args,text=True,capture_output=True,timeout=30)

    def test_existing_source_manifest_in_outdir_must_not_be_overwritten(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);old,new,rows,_overlay,save=self.fixtures(root)
            out=root/'existing';old=out/'preds_list.tsv';save(old,rows);before=digest(old)
            result=self.invoke(old,new,out)
            self.assertEqual(digest(old),before,'Input source manifest was overwritten through existing outdir')
            self.assertNotEqual(result.returncode,0)
            self.assertFalse((out/'predictions').exists())

    def test_duplicate_output_basenames_must_be_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);old,new,*_=self.fixtures(root,duplicate=True,tracks=2)
            result=self.invoke(old,new,root/'out')
            self.assertNotEqual(result.returncode,0,'Two distinct targets silently share one overwritten output BigWig')
            self.assertIn('Duplicate input basenames',result.stderr)
            self.assertFalse((root/'out').exists())

    def test_nonterminal_overlay_must_not_drop_source_suffix(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);old,new,*_=self.fixtures(root,suffix=True)
            result=self.invoke(old,new,root/'out')
            self.assertNotEqual(result.returncode,0,'Middle-of-chromosome overlay silently truncates valid suffix')
            self.assertIn('canonical terminal region',result.stderr)
            self.assertFalse((root/'out').exists())

    def test_nonfinite_overlay_must_be_rejected(self):
        for value in [float('nan'), float('inf'), -float('inf')]:
            with self.subTest(value=value), tempfile.TemporaryDirectory() as d:
                root=Path(d);old,new,*_=self.fixtures(root,invalid_value=value)
                before=[digest(old),digest(new)]
                result=self.invoke(old,new,root/'out')
                self.assertNotEqual(result.returncode,0)
                self.assertIn('Nonfinite overlay',result.stderr)
                self.assertFalse((root/'out').exists())
                self.assertEqual([digest(old),digest(new)],before)

    def test_partial_bins_and_bad_seams_are_rejected(self):
        for kwargs in [{'bad_width':True},{'bad_seam':True}]:
            with self.subTest(**kwargs),tempfile.TemporaryDirectory() as d:
                root=Path(d);old,new,*_=self.fixtures(root,**kwargs)
                self.assertNotEqual(self.invoke(old,new,root/'out').returncode,0)

    def test_defaults_are_specific_guard_not_generic_inference(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);old,new,*_=self.fixtures(root)
            result=self.invoke(old,new,root/'out',defaults=True)
            self.assertNotEqual(result.returncode,0)
            self.assertIn('expected 5840',result.stderr)

    def test_repeated_output_fails_without_overwriting_results(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);old,new,*_=self.fixtures(root)
            out=root/'out';first=self.invoke(old,new,out)
            self.assertEqual(first.returncode,0,first.stderr)
            p=out/'predictions/track_0.bw';before=digest(p)
            self.assertNotEqual(self.invoke(old,new,out).returncode,0)
            self.assertEqual(digest(p),before)

    def test_all_128_historical_tail_phases_preserve_prefix_and_fill_exact_grid(self):
        for residue in range(128):
            old=[(270208,270336,7.0),(270336+residue,270464+residue,8.0),(270464+residue,270592+residue,9.0)]
            tail=[(270336,270464,20.0),(270464,270592,30.0)]
            merged,coords=merger.merge_chromosome('chrA',311552+residue,old,tail)
            self.assertEqual(merged,[(270208,270336,7.0),(270336,270464,20.0),(270464,270592,30.0)])
            self.assertEqual(coords,[(270336,270464),(270464,270592)])

    def test_resolved_and_dangling_output_aliases_fail_without_writes(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);old,new,*_=self.fixtures(root)
            for name,target in [('alias',old.parent),('dangling',root/'missing')]:
                alias=root/name;alias.symlink_to(target,target_is_directory=True)
                before=digest(old)
                result=self.invoke(old,new,alias)
                self.assertNotEqual(result.returncode,0)
                self.assertEqual(digest(old),before)
            self.assertFalse((root/'missing').exists())

    def test_invalid_second_track_preflights_before_any_staging_or_outputs(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);old,new,rows,overlays,_=self.fixtures(root,tracks=2,nan=True,nan_track=1)
            inputs=[Path(r['file']) for r in rows+overlays]+[old,new]
            before={str(p):digest(p) for p in inputs}
            result=self.invoke(old,new,root/'out')
            self.assertNotEqual(result.returncode,0)
            self.assertFalse((root/'out').exists())
            self.assertEqual(list(root.glob('.out.incomplete-*')),[])
            self.assertEqual({str(p):digest(p) for p in inputs},before)

    def test_failed_staged_write_never_publishes_completion_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);old,new,*_=self.fixtures(root,tracks=2)
            out=root/'out';original=merger.write_track;count=0
            def fail_second(*args):
                nonlocal count
                count+=1
                if count==2:raise OSError('simulated write failure')
                return original(*args)
            args=['merge','--source-list',str(old),'--overlay-list',str(new),'--outdir',str(out),'--expected-total-bins','2','--expected-chromosomes','1']
            with patch.object(sys,'argv',args),patch.object(merger,'write_track',side_effect=fail_second):
                with self.assertRaisesRegex(OSError,'simulated'):merger.main()
            self.assertFalse(out.exists())
            stages=list(root.glob('.out.incomplete-*'));self.assertEqual(len(stages),1)
            self.assertTrue((stages[0]/'FAILED.json').is_file())
            self.assertFalse((stages[0]/'preds_list.tsv').exists())

    def test_publish_failure_retains_explicit_incomplete_marker_without_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);old,new,*_=self.fixtures(root)
            out=root/'out';link=os.link;calls=0
            def fail_link(*args):
                nonlocal calls
                calls+=1
                if calls==2:raise OSError('simulated publication failure')
                return link(*args)
            args=['merge','--source-list',str(old),'--overlay-list',str(new),'--outdir',str(out),'--expected-total-bins','2','--expected-chromosomes','1']
            with patch.object(sys,'argv',args),patch.object(merger.os,'link',side_effect=fail_link):
                with self.assertRaisesRegex(OSError,'publication'):merger.main()
            self.assertTrue((out/'INCOMPLETE.json').is_file())
            self.assertTrue((out/'FAILED.json').is_file())
            self.assertFalse((out/'preds_list.tsv').exists())

    def test_successful_real_bigwig_merge_has_verified_hashes_and_no_incomplete_marker(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);old,new,rows,overlays,_=self.fixtures(root,remainder=37)
            hashes={r['file']:digest(r['file']) for r in rows+overlays}
            out=root/'out';result=self.invoke(old,new,out)
            self.assertEqual(result.returncode,0,result.stderr)
            report=json.loads((out/'merge_report.json').read_text())
            self.assertEqual(report['coordinates_per_chromosome'],{'chrA':{'first_start':270336,'last_end':270592,'bins':2}})
            self.assertEqual(report['tracks'][0]['merged_sha256'],digest(out/'predictions/track_0.bw'))
            self.assertEqual({p:digest(p) for p in hashes},hashes)
            self.assertFalse((out/'INCOMPLETE.json').exists())
            self.assertEqual(list(root.glob('.out.incomplete-*')),[])
            with pyBigWig.open(str(out/'predictions/track_0.bw')) as h:
                self.assertEqual(h.intervals('chrA'),((269952,270080,1.0),(270080,270208,2.0),(270208,270336,3.0),(270336,270464,20.0),(270464,270592,30.0)))

    def test_overlay_rejects_unaffected_source_suffix_outside_terminal_plan(self):
        old=[(270208,270336,1.0),(270336,270464,2.0),(270464,270592,3.0),(270592,270720,4.0)]
        with self.assertRaisesRegex(ValueError,'refusing to discard'):
            merger.merge_chromosome('chrA',311552,old,[(270336,270464,20.0),(270464,270592,30.0)])

    def test_new_destination_created_during_preflight_is_preserved(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);old,new,*_=self.fixtures(root)
            out=root/'out';inspect=merger.inspect_track
            def concurrent(*args):
                result=inspect(*args)
                out.mkdir();(out/'keep').write_text('other process')
                return result
            args=['merge','--source-list',str(old),'--overlay-list',str(new),'--outdir',str(out),'--expected-total-bins','2','--expected-chromosomes','1']
            with patch.object(sys,'argv',args),patch.object(merger,'inspect_track',side_effect=concurrent):
                with self.assertRaises(FileExistsError):merger.main()
            self.assertEqual((out/'keep').read_text(),'other process')
            self.assertEqual(list(root.glob('.out.incomplete-*')),[])


    def test_input_manifest_changed_during_preflight_is_not_misbound_or_published(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);old,new,*_=self.fixtures(root)
            out=root/'out';inspect=merger.inspect_track
            def concurrent(*args):
                result=inspect(*args)
                old.write_text(old.read_text()+'\n')
                return result
            args=['merge','--source-list',str(old),'--overlay-list',str(new),'--outdir',str(out),'--expected-total-bins','2','--expected-chromosomes','1']
            with patch.object(sys,'argv',args),patch.object(merger,'inspect_track',side_effect=concurrent):
                with self.assertRaisesRegex(ValueError,'manifest changed during preflight'):
                    merger.main()
            self.assertFalse(out.exists())
            self.assertEqual(list(root.glob('.out.incomplete-*')),[])

    def test_cli_help_labels_fixed_geometry_and_manuscript_specific_expectations(self):
        result=subprocess.run([sys.executable,str(MERGER),'--help'],text=True,capture_output=True)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertIn('196608',result.stdout)
        self.assertIn('manuscript-specific',result.stdout)
        self.assertIn('5840',result.stdout)


if __name__ == "__main__":
    unittest.main()
