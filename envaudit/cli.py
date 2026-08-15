"""Command line entry point for envaudit."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .audit import (
    audit,
    has_failures,
    parse_env_file,
    parse_schema_file,
    summarize,
    to_csv,
    to_json,
)

EXIT_OK = 0
EXIT_FINDINGS = 1
EXIT_USAGE = 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="envaudit",
        description="Compare a .env file against a required-key schema.",
    )
    parser.add_argument("env", type=Path, help="path to the .env file under audit")
    parser.add_argument("schema", type=Path, help="path to the schema file, e.g. .env.example")
    parser.add_argument("--json", action="store_true", help="emit JSON instead of text")
    parser.add_argument("--csv", type=Path, default=None, help="write findings as CSV to this path")
    parser.add_argument(
        "--include-unknown",
        action="store_true",
        help="also report keys the schema does not declare",
    )
    parser.add_argument("--strict", action="store_true", help="treat unknown keys as failures")
    parser.add_argument("--quiet", action="store_true", help="suppress the text report")
    return parser


def render_text(findings) -> str:
    lines = []
    for finding in findings:
        if finding.status == "ok":
            continue
        suffix = f" ({finding.detail})" if finding.detail else ""
        lines.append(f"{finding.status:>7}  {finding.key}{suffix}")
    return "\n".join(lines)


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    for path in (args.env, args.schema):
        if not path.exists():
            parser.error(f"file not found: {path}")
    values = parse_env_file(args.env)
    schema = parse_schema_file(args.schema)
    findings = audit(values, schema, include_unknown=args.include_unknown or args.strict)
    if args.json:
        print(to_json(findings))
    elif not args.quiet:
        report = render_text(findings)
        if report:
            print(report)
    if args.csv is not None:
        args.csv.write_text(to_csv(findings), encoding="utf-8")
    counts = summarize(findings)
    if not args.quiet and not args.json:
        print(f"{counts['ok']} ok, {counts['missing']} missing, {counts['empty']} empty")
    if has_failures(findings):
        return EXIT_FINDINGS
    if args.strict and counts.get("unknown"):
        return EXIT_FINDINGS
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
