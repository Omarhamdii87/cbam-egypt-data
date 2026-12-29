"""Regression tests for the dated source checks in scripts/plant_faults.py."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import plant_faults as faults


STAMP = "2026-11-13T11:00:00+0100"
NEWER = "2026-12-16T11:00:00+0100"


class DatedChecks(unittest.TestCase):
    def test_stamps(self):
        self.assertEqual(faults.source_date_order(STAMP, STAMP), "matching")
        self.assertEqual(faults.source_date_order(NEWER, STAMP), "newer")
        for download in (None, "", "2026-12-16", "2026-12-16T11:00:00",
                         "2025-12-16T11:00:00+0100", "2026-11-13T10:00:00Z"):
            with self.subTest(download=download), self.assertRaises(ValueError):
                faults.source_date_order(download, STAMP)

    def test_explicit_source_option_requires_a_directory(self):
        for args in (["--sources"], ["--sources", ""], ["--sources", "  "]):
            with self.subTest(args=args):
                proc = subprocess.run([sys.executable, "-B", faults.__file__] + args,
                                      text=True, capture_output=True)
                self.assertEqual(proc.returncode, 1)
                self.assertIn("--sources", proc.stderr)
                self.assertEqual(proc.stdout, "")

    def test_crash_after_a_failure_is_not_a_catch(self):
        result = subprocess.CompletedProcess([], 1, "FAIL  7b. test\n", "Traceback")
        with patch.object(subprocess, "run", return_value=result), self.assertRaises(RuntimeError):
            faults.run(".")

    def _exercise(self, updated, results):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "data").mkdir()
            (root / faults.J).write_text(json.dumps({"comext_dataset_updated": STAMP}))
            (root / "comext").mkdir()
            (root / "comext/eg_2025.json").write_text(json.dumps({"updated": updated}))
            out = StringIO()
            with patch.object(faults, "ROOT", tmp), patch.object(faults, "DATA_FAULTS", []), \
                    patch.object(faults, "SOURCE_FAULTS", [("7a", "Comext", lambda d: None)]), \
                    patch.object(faults, "copy_of_sources"), patch.object(faults, "in_comext"), \
                    patch.object(faults, "run", side_effect=results) as run, redirect_stdout(out):
                status = faults.main(tmp)
                return status, out.getvalue(), run.call_count

    def test_newer_is_explicitly_incomplete(self):
        status, text, calls = self._exercise(NEWER, [([], ["NOTE  7a. newer"])])
        self.assertEqual((status, calls), (2, 1))
        for label in ("SKIPPED 7a", STAMP, NEWER, "0 faults planted", "incomplete"):
            self.assertIn(label, text)
        self.assertNotIn("MISSED", text)

    def test_bad_baseline_stops_before_mutation(self):
        for result in ((["FAIL  7a. differences"], []), ([], ["PASS  7b. unrelated"])):
            with self.subTest(result=result), self.assertRaises(RuntimeError):
                self._exercise(STAMP, [result])

    def test_same_date_must_fail_the_product_comparison(self):
        for failures, want in [([], 1), (["FAIL  7a. wrong dimensions"], 1),
                               (["FAIL  7a. the Comext extract equals the Eurostat download"], 0)]:
            with self.subTest(failures=failures):
                status, text, calls = self._exercise(STAMP, [
                    ([], ["PASS  7a. same"]), (failures, []), ([], ["NOTE  7a. newer"])])
                self.assertEqual((status, calls), (want, 3))
                self.assertIn("MISSED" if want else "caught  7a", text)
