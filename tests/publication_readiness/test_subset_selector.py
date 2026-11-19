import csv
import tempfile
import unittest
from pathlib import Path

from reproducibility.protocols.subset_targets_by_identifier import generate, make_ladders
from reproducibility.protocols.resolve_target_indices import resolve


FIELDS = ["index", "genome", "identifier", "file", "clip", "scale", "sum_stat", "description"]


def rows(n_atac=64, n_chip=64):
    output = []
    for i in range(n_atac):
        output.append({"index": str(i), "genome": "2", "identifier": f"A{i}", "file": f"a{i}.bw", "clip": "64", "scale": "1", "sum_stat": "sum", "description": "ATAC:duplicate" if i < 2 else f"ATAC:{i}"})
    for i in range(n_chip):
        output.append({"index": str(n_atac + i), "genome": "2", "identifier": f"C{i}", "file": f"c{i}.bw", "clip": "32", "scale": "2", "sum_stat": "mean", "description": f"CHIP:{i}"})
    return output


class IdentifierSubsetTest(unittest.TestCase):
    def test_duplicate_descriptions_remain_distinct(self):
        _, ladders = make_ladders(rows(), [64], 43, 1)
        chosen = ladders[0][1]["ATAC"]
        self.assertEqual(len(chosen), 64)
        self.assertEqual(len({r["identifier"] for r in chosen}), 64)

    def test_exact_64_plus_64_and_manifest_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); parent = root / "targets.txt"
            with parent.open("w", newline="") as handle:
                writer = csv.DictWriter(handle, FIELDS, delimiter="\t", lineterminator="\n"); writer.writeheader(); writer.writerows(rows())
            manifest = generate(parent, root / "out", [64], seed=7, replicates=1)
            self.assertEqual(manifest["subsets"][0]["produced_total"], 128)
            self.assertEqual(len(manifest["parent_target_table_sha256"]), 64)

    def test_seeded_output_is_deterministic_and_nested(self):
        sizes1, ladders1 = make_ladders(rows(), [1, 8, 64], 99, 2)
        sizes2, ladders2 = make_ladders(rows(), [1, 8, 64], 99, 2)
        self.assertEqual(sizes1, sizes2)
        for (_, one), (_, two) in zip(ladders1, ladders2):
            for assay in ("ATAC", "CHIP"):
                ids1 = [r["identifier"] for r in one[assay]]; ids2 = [r["identifier"] for r in two[assay]]
                self.assertEqual(ids1, ids2)
                self.assertTrue(set(ids1[:1]) <= set(ids1[:8]) <= set(ids1[:64]))

    def test_insufficient_tracks_fails(self):
        with self.assertRaisesRegex(ValueError, "Need 64 ATAC"):
            make_ladders(rows(n_atac=63), [64], 1, 1)

    def test_resolver_preserves_subset_order_as_parent_indices(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            parent = root / "parent.tsv"
            selected = root / "selected.tsv"
            source = rows(n_atac=2, n_chip=1)
            with parent.open("w", newline="") as handle:
                writer = csv.DictWriter(
                    handle, FIELDS, delimiter="\t", lineterminator="\n"
                )
                writer.writeheader()
                writer.writerows(source)
            with selected.open("w", newline="") as handle:
                writer = csv.DictWriter(
                    handle, FIELDS, delimiter="\t", lineterminator="\n"
                )
                writer.writeheader()
                writer.writerows([source[2], source[0]])
            self.assertEqual(resolve(parent, selected), [2, 0])


if __name__ == "__main__": unittest.main()
