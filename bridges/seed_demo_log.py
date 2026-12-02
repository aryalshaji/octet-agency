#!/usr/bin/env python3
"""Fill logs/sheet_dry_run.csv with sample rows so the daily brief can be previewed offline.

    python bridges/seed_demo_log.py --reset
    python bridges/send_daily_brief.py --dry-run

Sample data only. It never touches Google Sheets.
"""
from __future__ import annotations

import argparse
import datetime as dt

from common import DRY_LOG, append_dry_log

# (hours ago, agent, task, status). The Technical Writer has no rows, so it shows up as quiet.
SAMPLE = [
    (21, "Business Development Executive", "Swept inbound leads and qualified 3 prospects", "Done"),
    (19, "Solutions Architect", "Drafted architecture and API spec for the bakery ordering app", "Done"),
    (14, "Frontend / Full-Stack Developer", "Built menu and cart screens from the spec", "Done"),
    (12, "Backend / AI Engineer", "Implemented order API and database migrations", "Done"),
    (9, "DevOps & Security Engineer", "Dependency scan found 1 high severity package", "Failed"),
    (7, "QA & Test Engineer", "Ran regression suite on staging build", "Done"),
    (6, "Business Development Executive", "Drafted quote for the clinic booking portal", "Needs approval"),
    (4, "Backend / AI Engineer", "Prompt evaluation set run for the support assistant", "Skipped"),
    (2, "QA & Test Engineer", "Logged bug: cart total wrong after discount", "Done"),
    (1, "Project Manager", "Reconciled run logs with the Sheet", "Done"),
]


# Matches projects/maple-lane-cafe/STATUS.md. The Technical Writer has no rows because stage 6 has not started.
CAFE_SAMPLE = [
    (22, "Business Development Executive", "Wrote brief and quote for the Maple Lane Café website", "Done"),
    (20, "Solutions Architect", "Wrote spec: one-page static site with 5 sections", "Done"),
    (16, "Frontend / Full-Stack Developer", "Built the site in HTML and CSS, no dependencies", "Done"),
    (15, "Backend / AI Engineer", "No backend needed for a static site", "Skipped"),
    (9, "QA & Test Engineer", "Tested at 390px and 1280px: no layout bugs, all links work", "Done"),
    (5, "DevOps & Security Engineer", "Deployment checklist ready, go-live needs owner approval", "Needs approval"),
    (1, "Project Manager", "Audited 7 employees: 1 waiting for approval, 1 not started", "Done"),
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Write sample log rows for offline testing.")
    parser.add_argument("--reset", action="store_true", help="Delete the existing dry-run log first")
    parser.add_argument("--scenario", choices=["generic", "cafe"], default="generic", help="cafe matches projects/maple-lane-cafe")
    args = parser.parse_args()

    if args.reset and DRY_LOG.exists():
        DRY_LOG.unlink()
    now = dt.datetime.now().astimezone()
    sample = CAFE_SAMPLE if args.scenario == "cafe" else SAMPLE
    for hours_ago, agent, task, status in sample:
        stamp = (now - dt.timedelta(hours=hours_ago)).isoformat(timespec="seconds")
        append_dry_log([stamp, agent, task, status])
    print(f"Wrote {len(sample)} sample rows to {DRY_LOG}")


if __name__ == "__main__":
    main()
