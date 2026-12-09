# Bridges: Google Sheet log and daily email

Two small Python scripts connect the eight employees to a Google Sheet and your inbox.

| Script | Who runs it | What it does |
| --- | --- | --- |
| `log_to_sheet.py` | Every employee, at the end of each routine | Appends one row: Timestamp, Agent Name, Task Performed, Output Status |
| `send_daily_brief.py` | The Project Manager, once a day | Reads the last 24 hours of the log and emails a scannable brief |
| `seed_demo_log.py` | You, for testing | Writes sample rows to a local CSV so you can preview the brief offline. Use `--scenario cafe` to match the sample project |
| `new_project.py` | The Business Development Executive | Copies `projects/_template` to a new client folder and logs it. With `--request inbox/<file>` it also saves the client's message into the project and moves the original to `inbox/processed/` |
| `build_client_page.py` | Every employee, after it updates `STATUS.md` | Makes or refreshes the client's project page in `docs/clients/`: progress in plain words, a DEMO copy of `site/`, "what we still need", and a feedback box. Needs `PUBLIC_CONTACT_EMAIL` in `bridges/.env` |
| `projects.py` | Every employee, and the brief script | Reads each `projects/*/STATUS.md` and prints each project's current stage |
| `check_site.py` | The Frontend developer and QA | Checks a site folder: page structure, links, labels, sensitive fields, secrets, third-party requests, and (with Chrome) scrolling, console errors and text contrast at 390 and 1280 px. Exits 1 on any Fail. Needs `pip install playwright` and a Chrome or Chromium for the browser checks; without them those checks show Skipped |

## 1. Try it without any Google account (dry run)

```bash
cd software-agency
python bridges/seed_demo_log.py --reset
python bridges/send_daily_brief.py --dry-run
```

This writes `logs/sheet_dry_run.csv`, `reports/brief-<date>.txt` and `reports/brief-<date>.html`. Open the HTML file in a browser to see the email.

## 2. Connect the Google Sheet

1. Create a Google Cloud project, enable the **Google Sheets API** and the **Google Drive API**.
2. Create a **service account**, add a JSON key, and save it as `bridges/credentials/service_account.json`.
3. Create a Google Sheet. Rename the first tab to `Log` and put these headers in row 1: `Timestamp`, `Agent Name`, `Task Performed`, `Output Status`.
4. Click **Share** on the Sheet and give the service account's email address (it ends in `iam.gserviceaccount.com`) **Editor** access.
5. Copy the Sheet ID from the URL (the long text between `/d/` and `/edit`).
6. `cp bridges/.env.example bridges/.env` and set `GOOGLE_SHEET_ID`.
7. `pip install -r bridges/requirements.txt`
8. Test: `python bridges/log_to_sheet.py --agent "QA & Test Engineer" --task "Test row" --status Done`

## 3. Connect the email

The script sends through SMTP. For Gmail:

1. Turn on 2-Step Verification for the Google account.
2. Create an **App Password** (Google Account, Security, App passwords).
3. In `bridges/.env` set `SMTP_USER` (your Gmail address), `SMTP_PASSWORD` (the app password), and `BRIEF_TO` (where the brief should arrive).
4. Test: `python bridges/send_daily_brief.py`

Take a screenshot of the received email for the submission.

## 4. Schedule the daily brief

Linux or macOS (cron), every day at 08:00:

```cron
0 8 * * * cd /path/to/software-agency && python bridges/send_daily_brief.py
```

Windows: create a Task Scheduler task that runs `python bridges\send_daily_brief.py` with the repo folder as the start-in directory.

No computer of your own (or you work in a Codespace, which sleeps): use GitHub Actions. The workflow `.github/workflows/daily-brief.yml` runs the script every day at 06:00 UTC.

1. In your repository, open Settings, then Secrets and variables, then Actions, then New repository secret.
2. Add these five secrets:

   | Name | Value |
   | --- | --- |
   | `GOOGLE_SHEET_ID` | The Sheet ID from the URL |
   | `GOOGLE_SERVICE_ACCOUNT_JSON` | The whole contents of `service_account.json`, pasted in |
   | `SMTP_USER` | Your Gmail address |
   | `SMTP_PASSWORD` | The Gmail app password |
   | `BRIEF_TO` | The address that should receive the brief |

3. Open the Actions tab, choose Daily brief, then Run workflow, to test it. The email should arrive within a minute.

The brief reads the project stages from the files in the repository, so push your changes (`git push`) for it to see them. Scheduled runs can start a few minutes late, and GitHub pauses scheduled workflows in a repository with no activity for 60 days.

## Output Status values

| Status | Meaning |
| --- | --- |
| Done | The task finished and needs nothing further |
| Needs approval | Work is staged and waiting for the owner to review it |
| Failed | The task stopped with an error |
| Skipped | The routine ran but had nothing to do |

## Notes

- Never commit `bridges/.env` or `bridges/credentials/`. The `.gitignore` already excludes them.
- Rows are written as plain text (`RAW`), so a task description that starts with `=` is not run as a formula.
- An employee with no row in the last 24 hours appears as **Quiet** in the brief.
