"""Core auditing logic for .env files checked against a required-key schema."""

from __future__ import annotations

import csv
import io
import json
from dataclasses import dataclass
from pathlib import Path

STATUS_OK = "ok"
STATUS_MISSING = "missing"
STATUS_EMPTY = "empty"
STATUS_UNKNOWN = "unknown"

CSV_FIELDS = ("key", "status", "detail")


@dataclass(frozen=True)
class Finding:
    """One key-level result produced by an audit run."""

    key: str
    status: str
    detail: str = ""

    def as_row(self) -> dict[str, str]:
        return {"key": self.key, "status": self.status, "detail": self.detail}


def _unquote(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def _strip_export(line: str) -> str:
    if line.startswith("export "):
        return line[len("export "):].strip()
    return line


def parse_env_text(text: str) -> dict[str, str]:
    """Parse dotenv text into a mapping of key to unquoted value."""
    values: dict[str, str] = {}
    for raw in text.splitlines():
        line = _strip_export(raw.strip())
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        if not key:
            continue
        values[key] = _unquote(value.strip())
    return values


def parse_env_file(path: Path) -> dict[str, str]:
    return parse_env_text(path.read_text(encoding="utf-8"))


def parse_schema_text(text: str) -> list[str]:
    """Return schema keys in file order, without duplicates."""
    keys: list[str] = []
    for raw in text.splitlines():
        line = _strip_export(raw.strip())
        if not line or line.startswith("#"):
            continue
        key = line.split("=", 1)[0].strip()
        if key and key not in keys:
            keys.append(key)
    return keys


def parse_schema_file(path: Path) -> list[str]:
    return parse_schema_text(path.read_text(encoding="utf-8"))


def audit(
    values: dict[str, str],
    schema: list[str],
    include_unknown: bool = False,
) -> list[Finding]:
    """Compare parsed values with the schema and return one finding per key."""
    findings: list[Finding] = []
    for key in schema:
        if key not in values:
            findings.append(Finding(key, STATUS_MISSING, "required key absent"))
        elif values[key] == "":
            findings.append(Finding(key, STATUS_EMPTY, "value is blank"))
        else:
            findings.append(Finding(key, STATUS_OK, ""))
    if include_unknown:
        declared = set(schema)
        for key in sorted(values):
            if key not in declared:
                findings.append(Finding(key, STATUS_UNKNOWN, "not in schema"))
    return findings


def summarize(findings: list[Finding]) -> dict[str, int]:
    counts = {STATUS_OK: 0, STATUS_MISSING: 0, STATUS_EMPTY: 0, STATUS_UNKNOWN: 0}
    for finding in findings:
        counts[finding.status] = counts.get(finding.status, 0) + 1
    return counts


def has_failures(findings: list[Finding]) -> bool:
    return any(f.status in (STATUS_MISSING, STATUS_EMPTY) for f in findings)


def to_csv(findings: list[Finding]) -> str:
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=list(CSV_FIELDS))
    writer.writeheader()
    for finding in findings:
        writer.writerow(finding.as_row())
    return buffer.getvalue()


def to_json(findings: list[Finding]) -> str:
    payload = {
        "summary": summarize(findings),
        "findings": [f.as_row() for f in findings],
    }
    return json.dumps(payload, indent=2, sort_keys=True)
