"""envaudit: diff .env files against a required-key schema."""

from .audit import (
    Finding,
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

__all__ = [
    "Finding",
    "audit",
    "has_failures",
    "parse_env_file",
    "parse_env_text",
    "parse_schema_file",
    "parse_schema_text",
    "summarize",
    "to_csv",
    "to_json",
]

__version__ = "0.1.0"
