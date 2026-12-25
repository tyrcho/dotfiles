#!/usr/bin/env python3
"""Check a slice report's `## Files` table against the slice manifest.

Usage: check-coverage.py PLAN_JSON SLICE_NAME REPORT_MD
PLAN_JSON is the output of plan-slices.py. The table has one row per manifest file:

    | File | Lines read | Last line | Status |
    | `path/to/file.py` | 412 of 412 | `return result` | read in full |

A file is covered when its row says `read in full`, the lines read equal the line count
of the manifest, and the last line quoted equals the last line recorded by the planner.
Output: JSON with `covered`, `missing` and `mismatched`. Exit code 0 when every file is
covered, 1 otherwise, 2 for bad input.
"""

from __future__ import annotations

import json
import logging
import re
import sys

log = logging.getLogger("check-coverage")
ROW_SPLIT = re.compile(r"(?<!\\)\|")
EMPTY_MARKERS = {"", "(empty)"}
MIN_PREFIX = 20


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(message)s", stream=sys.stderr)
    if len(sys.argv) != 4:
        log.error(__doc__)
        return 2
    plan, name, report = sys.argv[1:]
    try:
        with open(plan) as p, open(report) as r:
            plan_json, report_text = json.load(p), r.read()
        files = manifest_of(plan_json, name)
    except (OSError, ValueError, KeyError) as err:
        log.error("cannot read the input: %s", err)
        return 2
    if files is None:
        log.error("no slice named %r in %s", name, plan)
        return 2
    result = check(files, parse_files_table(report_text))
    json.dump(result, sys.stdout, indent=1)
    print()
    return 0 if not result["missing"] and not result["mismatched"] else 1


def check(files: list[dict], rows: dict[str, dict]) -> dict:
    missing, mismatched, covered = [], [], 0
    for f in files:
        row = rows.get(f["path"])
        if row is None:
            missing.append(f["path"])
            continue
        why = mismatch(f, row)
        if why:
            mismatched.append({"path": f["path"], "why": why})
        else:
            covered += 1
    return {"covered": covered, "missing": missing, "mismatched": mismatched}


def mismatch(f: dict, row: dict) -> str | None:
    """Why the row does not prove the file was read to its end, or None."""
    if not row["status"].startswith("read in full"):
        return f"status is {row['status']!r}"
    if f["lines"] is None:
        return "file was unreadable for the planner: no reference line count"
    if (row["read"], row["total"]) != (f["lines"], f["lines"]):
        return f"lines read {row['read']} of {row['total']}, file has {f['lines']}"
    expected = f["last_line"] or ""
    readings = (row["last_line"], unescape_backticks(row["last_line"]))
    if not any(same_last_line(q[:40].rstrip(), expected) for q in readings):
        return f"last line {row['last_line']!r}, file ends with {f['last_line']!r}"
    return None


def same_last_line(quoted: str, expected: str) -> bool:
    """The planner records the stripped line cut to 40 characters. A reviewer who quotes the raw
    line keeps the indentation and so gets fewer characters of text: a prefix of at least
    MIN_PREFIX characters is accepted for a long line."""
    quoted = quoted.strip()
    return quoted == expected or (
        len(quoted) >= MIN_PREFIX and expected.startswith(quoted)
    )


def manifest_of(plan: dict, name: str) -> list[dict] | None:
    return next((s["files"] for s in plan["slices"] if s["name"] == name), None)


def parse_files_table(report: str) -> dict[str, dict]:
    """Rows of the `## Files` section, by path."""
    section = report.split("## Files", 1)[-1] if "## Files" in report else ""
    rows = {}
    for line in section.splitlines():
        row = parse_row(line)
        if row:
            rows[row.pop("path")] = row
    return rows


def unquote(cell: str) -> str:
    """The text of a `Last line` cell: unescape `\\|`, then drop one code-span wrapper.

    A line made only of backticks (a closing code fence) is taken as it is.
    """
    cell = cell.replace("\\|", "|").strip()
    if set(cell) == {"`"}:
        return cell
    m = re.fullmatch(r"(`+)\s?(.*?)\s?\1", cell)
    return m.group(2) if m else cell


def unescape_backticks(text: str) -> str:
    """A reviewer may escape a backtick inside a code span (`\\``). A line that really ends in a
    backslash looks the same, so the checker accepts either reading."""
    return text.replace("\\`", "`")


def parse_row(line: str) -> dict | None:
    raw = ROW_SPLIT.split(line.strip().strip("|"))
    if len(raw) < 4:
        return None
    # A `|` inside the Last line cell splits it: the middle cells, unstripped, are that cell.
    cells = [raw[0].strip(), raw[1].strip(), "|".join(raw[2:-1]).strip(), raw[-1].strip()]
    m = re.fullmatch(r"`?([^`]+?)`?", cells[0])
    lines = re.match(r"(\d+) of (\d+)", cells[1])
    if not m or not lines:
        return None
    last = unquote(cells[2])
    return {
        "path": m.group(1),
        "read": int(lines.group(1)),
        "total": int(lines.group(2)),
        "last_line": "" if last in EMPTY_MARKERS else last,
        "status": cells[3],
    }


if __name__ == "__main__":
    sys.exit(main())
