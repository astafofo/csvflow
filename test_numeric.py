import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class NumericTests(unittest.TestCase):
    def test_invalid_numbers_do_not_participate_in_ordering(self):
        from main import numeric_value

        for value in ("NaN", "Infinity", "-Infinity", "unknown"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                numeric_value(value)

    def test_adjacent_large_integers_sort_and_filter_distinctly(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "input.csv"
            output = Path(directory) / "out.csv"
            low, high = 2**53, 2**53 + 1
            source.write_text(f"id\n{high}\n{low}\n")
            for command, flags, expected in (
                ("sort", ["--numeric"], [low, high]),
                ("filter", ["--op", "gt", "--value", str(low)], [high]),
            ):
                with self.subTest(command=command):
                    subprocess.run(
                        [sys.executable, str(Path(__file__).with_name("main.py")), command,
                         str(source), "--column", "id", *flags, "-o", str(output)],
                        check=True, capture_output=True,
                    )
                    self.assertEqual(output.read_text().splitlines(), ["id", *map(str, expected)])
