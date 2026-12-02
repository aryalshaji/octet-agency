"""Shared settings and helpers for the Google Sheet and email bridges."""
from __future__ import annotations

import csv
import datetime as dt
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HEADER = ["Timestamp", "Agent Name", "Task Performed", "Output Status"]
STATUSES = ["Done", "Needs approval", "Failed", "Skipped"]
AGENTS = [
    "Project Manager",
    "Business Development Executive",
    "Solutions Architect",
    "Frontend / Full-Stack Developer",
    "Backend / AI Engineer",
    "QA & Test Engineer",
    "DevOps & Security Engineer",
    "Technical Writer & Designer",
]
ALIASES = {
    "pm": "Project Manager",
    "chief of staff": "Project Manager",
    "project manager (chief of staff)": "Project Manager",
    "bde": "Business Development Executive",
    "architect": "Solutions Architect",
    "frontend": "Frontend / Full-Stack Developer",
    "full-stack developer": "Frontend / Full-Stack Developer",
    "backend": "Backend / AI Engineer",
    "qa": "QA & Test Engineer",
    "devops": "DevOps & Security Engineer",
    "technical writer": "Technical Writer & Designer",
    "writer": "Technical Writer & Designer",
}
DRY_LOG = ROOT / "logs" / "sheet_dry_run.csv"
REPORTS = ROOT / "reports"


def load_env(path: Path | None = None) -> None:
    """Read KEY=VALUE lines from bridges/.env into os.environ. Existing variables win."""
    path = path or Path(__file__).resolve().parent / ".env"
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def now_iso() -> str:
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def normalize_status(value: str) -> str:
    key = value.strip().lower()
    for status in STATUSES:
        if status.lower() == key:
            return status
    raise ValueError(f"Unknown status {value!r}. Use one of: {', '.join(STATUSES)}")


def normalize_agent(value: str) -> str:
    key = value.strip().lower()
    for agent in AGENTS:
        if agent.lower() == key:
            return agent
    return ALIASES.get(key, value.strip())


def parse_timestamp(value: str) -> dt.datetime | None:
    try:
        parsed = dt.datetime.fromisoformat(value.strip())
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.astimezone()  # a timestamp with no zone is read as local time
    return parsed


def dry_run_enabled(flag: bool) -> bool:
    return flag or os.environ.get("BRIDGE_DRY_RUN") == "1"


def read_dry_log() -> list[list[str]]:
    if not DRY_LOG.exists():
        return []
    with DRY_LOG.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.reader(handle))
    return rows[1:] if rows and rows[0] == HEADER else rows


def append_dry_log(row: list[str]) -> None:
    DRY_LOG.parent.mkdir(parents=True, exist_ok=True)
    is_new = not DRY_LOG.exists()
    with DRY_LOG.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        if is_new:
            writer.writerow(HEADER)
        writer.writerow(row)


def open_worksheet():
    """Open the Google Sheet tab named in the environment (needs gspread and a service account key)."""
    try:
        import gspread
    except ImportError:
        raise SystemExit("gspread is not installed. Run: pip install -r bridges/requirements.txt")

    sheet_id = os.environ.get("GOOGLE_SHEET_ID")
    key_file = os.environ.get("GOOGLE_SERVICE_ACCOUNT_FILE")
    tab = os.environ.get("GOOGLE_SHEET_TAB", "Log")
    if not sheet_id or not key_file:
        raise SystemExit("Set GOOGLE_SHEET_ID and GOOGLE_SERVICE_ACCOUNT_FILE in bridges/.env, or use --dry-run.")

    key_path = Path(key_file)
    if not key_path.is_absolute():
        key_path = ROOT / key_path
    if not key_path.exists():
        raise SystemExit(f"Service account key not found: {key_path}")

    client = gspread.service_account(filename=str(key_path))
    spreadsheet = client.open_by_key(sheet_id)
    try:
        worksheet = spreadsheet.worksheet(tab)
    except gspread.WorksheetNotFound:
        worksheet = spreadsheet.add_worksheet(title=tab, rows=1000, cols=len(HEADER))

    if worksheet.row_values(1) != HEADER:
        if worksheet.get_all_values():
            raise SystemExit(f"Row 1 of the '{tab}' tab must be exactly: {' | '.join(HEADER)}")
        worksheet.append_row(HEADER, value_input_option="RAW")
    return worksheet
