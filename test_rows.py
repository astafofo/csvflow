import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class RowWidthTests(unittest.TestCase):
    def test_quoted_newlines_and_empty_cells_are_valid(self):
        from main import read_csv

        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.csv"
            source.write_text('id,name\n1,"one\ntwo"\n2,\n', encoding="utf-8")
            _, rows = read_csv(source)
            self.assertEqual(rows[0]["name"].splitlines(), ["one", "two"])
            self.assertEqual(rows[1]["name"], "")

    def test_ragged_input_does_not_replace_output(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.csv"
            output = Path(directory) / "out.csv"
            output.write_text("original")
            for row in ("only-one", "one,two,three"):
                with self.subTest(row=row):
                    source.write_text(f"id,name\n{row}\n")
                    result = subprocess.run(
                        [sys.executable, str(Path(__file__).with_name("main.py")), "sort",
                         str(source), "--column", "name", "-o", str(output)],
                        check=False, capture_output=True, text=True,
                    )
                    self.assertEqual(result.returncode, 2)
                    self.assertIn("input.csv:2", result.stderr)
                    self.assertNotIn("Traceback", result.stderr)
                    self.assertEqual(output.read_text(), "original")
