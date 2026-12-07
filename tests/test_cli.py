import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from envaudit.cli import main


class CliExitCodeTest(unittest.TestCase):
    def setUp(self):
        self._tmp = TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, name, text):
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_complete_env_exits_zero(self):
        env = self.write(".env", "A=1\nB=2\n")
        schema = self.write(".env.example", "A=\nB=\n")
        self.assertEqual(main([str(env), str(schema), "--quiet"]), 0)

    def test_blank_value_exits_one(self):
        env = self.write(".env", "A=1\nB=\n")
        schema = self.write(".env.example", "A=\nB=\n")
        self.assertEqual(main([str(env), str(schema), "--quiet"]), 1)

    def test_strict_counts_unknown_keys(self):
        env = self.write(".env", "A=1\nZ=9\n")
        schema = self.write(".env.example", "A=\n")
        self.assertEqual(main([str(env), str(schema), "--strict", "--quiet"]), 1)
        self.assertEqual(main([str(env), str(schema), "--quiet"]), 0)

    def test_csv_file_is_written(self):
        env = self.write(".env", "A=\n")
        schema = self.write(".env.example", "A=\n")
        out = self.root / "report.csv"
        main([str(env), str(schema), "--csv", str(out), "--quiet"])
        self.assertIn("A,empty", out.read_text(encoding="utf-8"))
