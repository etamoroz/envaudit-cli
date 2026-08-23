import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from envaudit.audit import (
    STATUS_EMPTY,
    STATUS_MISSING,
    STATUS_OK,
    STATUS_UNKNOWN,
    audit,
    has_failures,
    parse_env_file,
    parse_env_text,
    parse_schema_file,
    parse_schema_text,
    summarize,
    to_csv,
    to_json,
)


class ParseEnvTest(unittest.TestCase):
    def test_skips_comments_and_blank_lines(self):
        self.assertEqual(parse_env_text("# note\n\nALPHA=1\n"), {"ALPHA": "1"})

    def test_strips_export_and_quotes(self):
        text = 'export ALPHA="one"\nBETA=two\n'
        self.assertEqual(parse_env_text(text), {"ALPHA": "one", "BETA": "two"})

    def test_last_assignment_wins(self):
        self.assertEqual(parse_env_text("K=1\nK=2\n"), {"K": "2"})

    def test_value_may_contain_equals(self):
        self.assertEqual(parse_env_text("URL=a=b\n"), {"URL": "a=b"})

    def test_line_without_equals_is_skipped(self):
        self.assertEqual(parse_env_text("JUSTAWORD\nK=1\n"), {"K": "1"})


class ParseSchemaTest(unittest.TestCase):
    def test_keys_are_deduplicated_in_order(self):
        self.assertEqual(parse_schema_text("B=1\nA=\nB=2\n"), ["B", "A"])

    def test_empty_schema(self):
        self.assertEqual(parse_schema_text(""), [])


class AuditTest(unittest.TestCase):
    def test_flags_missing_and_empty(self):
        findings = audit({"B": "x", "C": ""}, ["A", "B", "C"])
        statuses = {f.key: f.status for f in findings}
        self.assertEqual(statuses["A"], STATUS_MISSING)
        self.assertEqual(statuses["B"], STATUS_OK)
        self.assertEqual(statuses["C"], STATUS_EMPTY)

    def test_unknown_keys_are_opt_in(self):
        plain = [f.status for f in audit({"Z": "1"}, ["A"])]
        self.assertNotIn(STATUS_UNKNOWN, plain)
        verbose = [f.status for f in audit({"Z": "1"}, ["A"], include_unknown=True)]
        self.assertIn(STATUS_UNKNOWN, verbose)

    def test_summary_counts_each_status(self):
        counts = summarize(audit({"B": ""}, ["A", "B"]))
        self.assertEqual(counts[STATUS_MISSING], 1)
        self.assertEqual(counts[STATUS_EMPTY], 1)
        self.assertEqual(counts[STATUS_OK], 0)

    def test_has_failures(self):
        self.assertFalse(has_failures(audit({"A": "1"}, ["A"])))
        self.assertTrue(has_failures(audit({"A": ""}, ["A"])))


class ExportTest(unittest.TestCase):
    def test_csv_header_and_row(self):
        rows = to_csv(audit({"A": ""}, ["A"])).splitlines()
        self.assertEqual(rows[0], "key,status,detail")
        self.assertTrue(rows[1].startswith("A,empty"))

    def test_json_contains_summary_and_findings(self):
        payload = to_json(audit({"A": "1"}, ["A"]))
        self.assertIn('"summary"', payload)
        self.assertIn('"findings"', payload)


class FileReadTest(unittest.TestCase):
    def test_reads_env_and_schema_from_disk(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".env").write_text("A=1\n", encoding="utf-8")
            (root / ".env.example").write_text("A=\nB=\n", encoding="utf-8")
            self.assertEqual(parse_env_file(root / ".env"), {"A": "1"})
            self.assertEqual(parse_schema_file(root / ".env.example"), ["A", "B"])
