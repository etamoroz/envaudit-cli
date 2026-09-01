# envaudit-cli

`envaudit` compares a `.env` file against a required-key schema - usually a
checked-in `.env.example` - and reports keys that are missing, blank, or not
declared anywhere. Findings print as text, as JSON, or as CSV for a
spreadsheet.

## Quick start

```
python -m envaudit .env .env.example
```

Schema file `.env.example`:

```
DATABASE_URL=
REDIS_URL=redis://localhost:6379
SMTP_HOST=mail.internal
```

Audited file `.env`:

```
REDIS_URL=redis://localhost:6379
SMTP_HOST=
```

Output:

```
missing  DATABASE_URL (required key absent)
  empty  SMTP_HOST (value is blank)
1 ok, 1 missing, 1 empty
```

## Flags

| Flag | Default | Meaning |
| --- | --- | --- |
| `env` | - | path to the `.env` file under audit |
| `schema` | - | path to the schema file, e.g. `.env.example` |
| `--json` | off | emit the JSON report instead of text |
| `--csv PATH` | off | write findings to `PATH` as CSV |
| `--include-unknown` | off | also report keys the schema does not declare |
| `--strict` | off | treat unknown keys as failures |
| `--quiet` | off | suppress the text report and summary line |

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | every required key is present and non-empty |
| `1` | at least one key is missing or empty, or unknown under `--strict` |
| `2` | usage error, such as an unreadable path |

## Parsing notes

Blank lines and lines starting with `#` are skipped. A leading `export ` is
stripped, values may be wrapped in single or double quotes, and the first `=`
splits key from value. Duplicate keys keep the last assignment. The schema file
is read the same way, but only its keys are used.

## Tests

```
python -m unittest discover -s tests -v
```
