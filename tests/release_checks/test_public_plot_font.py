"""Configuration-only font and output guards; no figures or scientific packages."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
RSCRIPT = shutil.which("Rscript")


@unittest.skipUnless(RSCRIPT, "Rscript unavailable; font configuration probe requires base R")
class PublicPlotFontTests(unittest.TestCase):
    def probe(self, family, selected=None):
        with tempfile.TemporaryDirectory(prefix="phytoformer-font-test-") as directory:
            executable = Path(directory) / "fc-match"
            # Controlled stand-in checks family matching, not real font availability.
            executable.write_text("#!/bin/sh\nprintf '%s' '" + family + "'\n")
            executable.chmod(0o755)
            env = dict(os.environ, PATH=directory + os.pathsep + os.environ["PATH"])
            env.pop("PHYTOFORMER_PLOT_FONT", None)
            if selected is not None:
                env["PHYTOFORMER_PLOT_FONT"] = selected
            return subprocess.run(
                [RSCRIPT, "--vanilla", str(ROOT / "plots/run_public_plot.R"), "--check-font"],
                env=env, text=True, capture_output=True, check=False,
            )

    def test_default_selects_liberation_without_requesting_arial(self):
        result = self.probe("Liberation Sans")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Public plotting font: Liberation Sans", result.stdout)

    def test_external_arial_can_be_selected(self):
        result = self.probe("Arial", selected="Arial")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Public plotting font: Arial", result.stdout)

    def test_substitution_is_not_silently_accepted(self):
        for matched, requested in [("Helvetica", None), ("NotArial", "Arial")]:
            with self.subTest(matched=matched):
                result = self.probe(matched, selected=requested)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Required font not installed:", result.stderr)

    def test_existing_outputs_are_rejected_before_loading_plot_code(self):
        with tempfile.TemporaryDirectory(prefix="phytoformer-font-test-") as directory:
            root = Path(directory)
            data = root / "input.csv"
            data.write_text("fixture only; plotting must never execute")
            output = root / "existing"
            output.mkdir()
            marker = output / "preserved.txt"
            marker.write_text("unchanged")
            result = subprocess.run(
                [RSCRIPT, "--vanilla", str(ROOT / "plots/run_public_plot.R"),
                 "histogram", str(data), str(output)], text=True, capture_output=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("existing outputs are never overwritten", result.stderr)
            self.assertEqual(marker.read_text(), "unchanged")

    def test_repository_outputs_are_rejected(self):
        with tempfile.NamedTemporaryFile() as data:
            result = subprocess.run(
                [RSCRIPT, "--vanilla", str(ROOT / "plots/run_public_plot.R"),
                 "histogram", data.name, str(ROOT / "must-not-create-font-test")],
                text=True, capture_output=True,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("outside the repository", result.stderr)
            self.assertFalse((ROOT / "must-not-create-font-test").exists())

    def test_temporary_theme_applies_to_child_without_editing_sources(self):
        with tempfile.TemporaryDirectory(prefix="phytoformer-font-test-") as directory:
            root = Path(directory)
            plots = root / "checkout/plots"
            plots.mkdir(parents=True)
            for name in ["run_public_plot.R", "public_font.R"]:
                shutil.copy2(ROOT / "plots" / name, plots / name)
            theme = plots / "fig1_theme.R"
            theme.write_text('FONT_FAMILY <- "Arial"\nassert_arial_available <- function() stop("Historical guard")\n')
            # Base-R fixture emits a text receipt, never imports plotting/science packages.
            panel = plots / "fig2a_track_correlation_histogram.R"
            panel.write_text('''script <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value=TRUE)[1])
source(file.path(dirname(script), "fig1_theme.R"))
assert_arial_available()
args <- commandArgs(TRUE)
stopifnot(identical(readLines(args[1]), "fixture input"))
dir.create(args[2])
writeLines(FONT_FAMILY, file.path(args[2], "family.txt"))
''')
            originals = {p.name: p.read_bytes() for p in [theme, panel]}
            data = root / "input with spaces.txt"
            data.write_text("fixture input\n")
            output = root / "new output"
            executable = root / "fc-match"
            executable.write_text("#!/bin/sh\nprintf '%s' 'Liberation Sans'\n")
            executable.chmod(0o755)
            env = dict(os.environ, PATH=str(root) + os.pathsep + os.environ["PATH"])
            env.pop("PHYTOFORMER_PLOT_FONT", None)
            result = subprocess.run(
                [RSCRIPT, "--vanilla", str(plots / "run_public_plot.R"),
                 "histogram", str(data), str(output)], env=env, text=True, capture_output=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((output / "family.txt").read_text(), "Liberation Sans\n")
            for name, content in originals.items():
                self.assertEqual((plots / name).read_bytes(), content)


if __name__ == "__main__":
    unittest.main()
