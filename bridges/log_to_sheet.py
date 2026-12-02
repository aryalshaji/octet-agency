#!/usr/bin/env python3
"""Append one row to the agency log: Timestamp | Agent Name | Task Performed | Output Status.

Every employee calls this at the end of each routine run:

    python bridges/log_to_sheet.py --agent "QA & Test Engineer" \
        --task "Ran regression suite on release 0.4" --status Done

Use --dry-run (or BRIDGE_DRY_RUN=1) to write to logs/sheet_dry_run.csv instead of Google Sheets.
"""
from __future__ import annotations

import argparse

from common import (
    STATUSES,
    append_dry_log,
    dry_run_enabled,
    load_env,
    normalize_agent,
    normalize_status,
    now_iso,
    open_worksheet,
    parse_timestamp,
)

MAX_TASK_LENGTH = 500


def main() -> None:
    parser = argparse.ArgumentParser(description="Log one task to the agency Google Sheet.")
    parser.add_argument("--agent", required=True, help="Employee name, for example 'Backend / AI Engineer'")
    parser.add_argument("--task", required=True, help="One line describing the task performed")
    parser.add_argument("--status", required=True, help="One of: " + ", ".join(STATUSES))
    parser.add_argument("--timestamp", help="ISO 8601 time the task finished (default: now)")
    parser.add_argument("--dry-run", action="store_true", help="Write to a local CSV instead of Google Sheets")
    args = parser.parse_args()

    load_env()
    try:
        status = normalize_status(args.status)
    except ValueError as error:
        parser.error(str(error))

    if args.timestamp and parse_timestamp(args.timestamp) is None:
        parser.error("--timestamp must be ISO 8601, for example 2026-12-02T14:05:00+02:00")

    task = " ".join(args.task.split())[:MAX_TASK_LENGTH]
    if not task:
        parser.error("--task must not be empty")

    row = [args.timestamp or now_iso(), normalize_agent(args.agent), task, status]

    if dry_run_enabled(args.dry_run):
        append_dry_log(row)
        print("Dry run: logged to logs/sheet_dry_run.csv ->", " | ".join(row))
    else:
        worksheet = open_worksheet()
        worksheet.append_row(row, value_input_option="RAW")  # RAW keeps text as text, never as a formula
        print("Logged to Google Sheet ->", " | ".join(row))


if __name__ == "__main__":
    main()
