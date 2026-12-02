#!/usr/bin/env python3
"""Open a client project: copy projects/_template to projects/<slug> and log it.

    python bridges/new_project.py --name "Maple Lane Café"
    python bridges/new_project.py --name "Maple Lane Café" --dry-run   # log to the local CSV instead of the Sheet
    python bridges/new_project.py --name "Maple Lane Café" --no-log    # do not log at all
    python bridges/new_project.py --name "Maple Lane Café" --request inbox/maple-lane.md
        # also saves the client's message as 00-client-request.md and moves
        # the original into inbox/processed/ (only when it is inside inbox/)
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import shutil
import unicodedata
from pathlib import Path

from common import (
    ROOT,
    append_dry_log,
    dry_run_enabled,
    load_env,
    now_iso,
    open_worksheet,
)

TEMPLATE = ROOT / "projects" / "_template"
PROJECTS = ROOT / "projects"
INBOX = ROOT / "inbox"


def slugify(name: str) -> str:
    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_name.lower()).strip("-")


def main() -> None:
    parser = argparse.ArgumentParser(description="Open a new client project from the template.")
    parser.add_argument("--name", required=True, help="Client or business name, for example 'Maple Lane Café'")
    parser.add_argument("--slug", help="Folder name (default: made from the name)")
    parser.add_argument("--request", help="File with the client's message, for example inbox/maple-lane.md")
    parser.add_argument("--dry-run", action="store_true", help="Log to the local CSV instead of Google Sheets")
    parser.add_argument("--no-log", action="store_true", help="Do not log the new project")
    args = parser.parse_args()

    load_env()
    name = " ".join(args.name.split())
    slug = args.slug or slugify(name)
    if not slug or slug.startswith("_"):
        parser.error("Could not make a folder name from that name. Pass --slug.")
    if not TEMPLATE.exists():
        raise SystemExit(f"Template not found: {TEMPLATE}")

    destination = PROJECTS / slug
    if destination.exists():
        raise SystemExit(f"projects/{slug} already exists. Choose another name or --slug.")

    request = None
    if args.request:
        request = Path(args.request)
        if not request.is_absolute():
            request = Path.cwd() / request
        if not request.is_file():
            raise SystemExit(f"Request file not found: {args.request}")

    shutil.copytree(TEMPLATE, destination)
    today = dt.date.today().isoformat()
    for path in destination.rglob("*.md"):
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace("{{CLIENT}}", name).replace("{{DATE}}", today), encoding="utf-8")
    print(f"Created projects/{slug}/ from the template.")

    if request is not None:
        shutil.copyfile(request, destination / "00-client-request.md")
        print(f"Saved the client's message as projects/{slug}/00-client-request.md")
        if INBOX.resolve() in request.resolve().parents:
            processed = INBOX / "processed"
            processed.mkdir(exist_ok=True)
            target = processed / request.name
            if target.exists():
                target = processed / f"{request.stem}-{dt.datetime.now():%Y%m%d%H%M%S}{request.suffix}"
            shutil.move(str(request), str(target))
            print(f"Moved the original to inbox/processed/{target.name}")
    else:
        print(f"Next: save the client's message as projects/{slug}/00-client-request.md")

    if args.no_log:
        return
    row = [now_iso(), "Business Development Executive", f"Opened project {name}", "Done"]
    if dry_run_enabled(args.dry_run):
        append_dry_log(row)
        print("Dry run: logged to logs/sheet_dry_run.csv ->", " | ".join(row))
    else:
        open_worksheet().append_row(row, value_input_option="RAW")
        print("Logged to Google Sheet ->", " | ".join(row))


if __name__ == "__main__":
    main()
