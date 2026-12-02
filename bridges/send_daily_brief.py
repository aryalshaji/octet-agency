#!/usr/bin/env python3
"""Build and send the Project Manager's daily brief from the agency log.

    python bridges/send_daily_brief.py            # read the Google Sheet, send the email
    python bridges/send_daily_brief.py --dry-run  # read logs/sheet_dry_run.csv, write reports/brief-<date>.html and .txt

The brief lists what needs attention first (Failed, then Needs approval), then a status count,
then one line per employee, and names any employee with no entry in the period.
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import os
import smtplib
from email.message import EmailMessage

from common import (
    AGENTS,
    REPORTS,
    STATUSES,
    dry_run_enabled,
    load_env,
    open_worksheet,
    parse_timestamp,
    read_dry_log,
)
from projects import current_stage, scan_projects

STATUS_COLORS = {
    "Failed": "#c0392b",
    "Blocked": "#c0392b",
    "Needs approval": "#b9770e",
    "Done": "#1e8449",
    "Skipped": "#7f8c8d",
    "In progress": "#1f5f99",
    "Not started": "#7f8c8d",
}


def collect_rows(dry_run: bool) -> list[list[str]]:
    if dry_run:
        return read_dry_log()
    return open_worksheet().get_all_values()[1:]


def recent_entries(rows: list[list[str]], hours: int) -> list[tuple[dt.datetime, str, str, str]]:
    cutoff = dt.datetime.now().astimezone() - dt.timedelta(hours=hours)
    entries = []
    for row in rows:
        if len(row) < 4:
            continue
        stamp = parse_timestamp(row[0])
        if stamp and stamp >= cutoff:
            entries.append((stamp, row[1], row[2], row[3]))
    entries.sort(key=lambda entry: entry[0], reverse=True)
    return entries


def when(stamp: dt.datetime, today: dt.date) -> str:
    local = stamp.astimezone()
    return local.strftime("%H:%M") if local.date() == today else local.strftime("%d %b %H:%M")


def build_brief(entries, hours: int, sheet_url: str, projects=None):
    projects = projects or []
    today = dt.datetime.now().astimezone().date()
    attention = [e for e in entries if e[3] in ("Failed", "Needs approval")]
    attention.sort(key=lambda e: (0 if e[3] == "Failed" else 1, -e[0].timestamp()))
    counts = {status: sum(1 for e in entries if e[3] == status) for status in STATUSES}

    by_agent: dict[str, list] = {}
    for entry in entries:
        by_agent.setdefault(entry[1], []).append(entry)
    names = AGENTS + [name for name in by_agent if name not in AGENTS]
    quiet = [name for name in AGENTS if name not in by_agent]

    subject = (
        f"Daily brief {today.isoformat()}: {len(attention)} need attention, "
        f"{len(quiet)} quiet employee{'s' if len(quiet) != 1 else ''}"
    )

    # plain text
    lines = [f"DAILY BRIEF {today.isoformat()} (last {hours} hours)", ""]
    lines.append(f"NEEDS YOUR ATTENTION ({len(attention)})")
    if attention:
        for stamp, agent, task, status in attention:
            lines.append(f"  [{status}] {when(stamp, today)}  {agent}: {task}")
    else:
        lines.append("  Nothing is failed or waiting for approval.")
    lines += ["", "AT A GLANCE", "  " + " | ".join(f"{s} {counts[s]}" for s in STATUSES)]
    if projects:
        lines += ["", "PROJECTS"]
        for project in projects:
            stage = current_stage(project)
            if stage is None:
                lines.append(f"  {project['title']}: all {len(project['stages'])} stages Done")
            else:
                lines.append(f"  {project['title']}: {stage['stage']} ({stage['owner']}), {stage['state']}")
    lines += ["", "BY EMPLOYEE"]
    for name in names:
        items = by_agent.get(name, [])
        if items:
            stamp, _, task, status = items[0]
            lines.append(f"  {name}: {len(items)} task{'s' if len(items) != 1 else ''}, last {when(stamp, today)} \"{task}\" ({status})")
        else:
            lines.append(f"  {name}: no entries in the last {hours} hours  <-- QUIET")
    if sheet_url:
        lines += ["", f"Full log: {sheet_url}"]
    text = "\n".join(lines) + "\n"

    # html (inline styles, because email clients ignore most stylesheets)
    esc = html.escape

    def badge(status: str) -> str:
        color = STATUS_COLORS.get(status, "#555")
        return f'<span style="color:{color};font-weight:600">{esc(status)}</span>'

    parts = [
        '<div style="font-family:Arial,Helvetica,sans-serif;max-width:640px;color:#1b2a26">',
        f'<h2 style="margin:0 0 4px">Daily brief</h2><div style="color:#5c6b66;margin-bottom:16px">{today.isoformat()} &middot; last {hours} hours</div>',
        f'<h3 style="margin:16px 0 6px">Needs your attention ({len(attention)})</h3>',
    ]
    if attention:
        parts.append('<table style="border-collapse:collapse;width:100%;font-size:14px">')
        for stamp, agent, task, status in attention:
            parts.append(
                f'<tr><td style="padding:6px 8px;border-top:1px solid #dde3df;white-space:nowrap">{badge(status)}</td>'
                f'<td style="padding:6px 8px;border-top:1px solid #dde3df"><b>{esc(agent)}</b><br>{esc(task)}'
                f'<br><span style="color:#5c6b66">{esc(when(stamp, today))}</span></td></tr>'
            )
        parts.append("</table>")
    else:
        parts.append('<p style="margin:0;color:#5c6b66">Nothing is failed or waiting for approval.</p>')
    parts.append('<h3 style="margin:20px 0 6px">At a glance</h3><p style="margin:0">' + " &nbsp;|&nbsp; ".join(f"{badge(s)} {counts[s]}" for s in STATUSES) + "</p>")
    if projects:
        parts.append('<h3 style="margin:20px 0 6px">Projects</h3><table style="border-collapse:collapse;width:100%;font-size:14px">')
        for project in projects:
            stage = current_stage(project)
            if stage is None:
                detail = f'All {len(project["stages"])} stages {badge("Done")}'
            else:
                detail = f'{esc(stage["stage"])} ({esc(stage["owner"])}): {badge(stage["state"])}'
            parts.append(
                f'<tr><td style="padding:6px 8px;border-top:1px solid #dde3df;width:38%"><b>{esc(project["title"])}</b></td>'
                f'<td style="padding:6px 8px;border-top:1px solid #dde3df">{detail}</td></tr>'
            )
        parts.append("</table>")
    parts.append('<h3 style="margin:20px 0 6px">By employee</h3><table style="border-collapse:collapse;width:100%;font-size:14px">')
    for name in names:
        items = by_agent.get(name, [])
        if items:
            stamp, _, task, status = items[0]
            detail = f'{len(items)} task{"s" if len(items) != 1 else ""}. Last at {esc(when(stamp, today))}: {esc(task)} ({badge(status)})'
        else:
            detail = f'<span style="color:#c0392b;font-weight:600">Quiet</span> &middot; no entries in the last {hours} hours'
        parts.append(f'<tr><td style="padding:6px 8px;border-top:1px solid #dde3df;width:38%"><b>{esc(name)}</b></td><td style="padding:6px 8px;border-top:1px solid #dde3df">{detail}</td></tr>')
    parts.append("</table>")
    if sheet_url:
        parts.append(f'<p style="margin-top:20px"><a href="{esc(sheet_url, quote=True)}">Open the full log in Google Sheets</a></p>')
    parts.append("</div>")
    return subject, text, "".join(parts)


def send_email(subject: str, text: str, body_html: str) -> None:
    host = os.environ.get("SMTP_HOST", "smtp.gmail.com")
    port = int(os.environ.get("SMTP_PORT", "465"))
    user = os.environ.get("SMTP_USER")
    password = os.environ.get("SMTP_PASSWORD")
    recipient = os.environ.get("BRIEF_TO")
    sender = os.environ.get("BRIEF_FROM") or user
    if not (user and password and recipient):
        raise SystemExit("Set SMTP_USER, SMTP_PASSWORD and BRIEF_TO in bridges/.env, or use --dry-run.")

    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = sender
    message["To"] = recipient
    message.set_content(text)
    message.add_alternative(body_html, subtype="html")

    if port == 465:
        with smtplib.SMTP_SSL(host, port, timeout=30) as server:
            server.login(user, password)
            server.send_message(message)
    else:
        with smtplib.SMTP(host, port, timeout=30) as server:
            server.starttls()
            server.login(user, password)
            server.send_message(message)
    print(f"Sent: {subject} -> {recipient}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Send the Project Manager's daily brief.")
    parser.add_argument("--hours", type=int, default=24, help="How far back to read the log (default 24)")
    parser.add_argument("--dry-run", action="store_true", help="Read the local CSV and write the email to reports/ instead of sending")
    args = parser.parse_args()

    load_env()
    dry_run = dry_run_enabled(args.dry_run)
    sheet_id = os.environ.get("GOOGLE_SHEET_ID", "")
    sheet_url = f"https://docs.google.com/spreadsheets/d/{sheet_id}" if sheet_id else ""

    entries = recent_entries(collect_rows(dry_run), args.hours)
    subject, text, body_html = build_brief(entries, args.hours, sheet_url, scan_projects())

    if dry_run:
        REPORTS.mkdir(parents=True, exist_ok=True)
        stem = f"brief-{dt.date.today().isoformat()}"
        (REPORTS / f"{stem}.txt").write_text(f"Subject: {subject}\n\n{text}", encoding="utf-8")
        (REPORTS / f"{stem}.html").write_text(body_html, encoding="utf-8")
        print(f"Dry run: wrote reports/{stem}.txt and reports/{stem}.html")
        print(f"Subject: {subject}\n")
        print(text)
    else:
        send_email(subject, text, body_html)


if __name__ == "__main__":
    main()
