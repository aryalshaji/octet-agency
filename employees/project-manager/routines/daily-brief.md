# Routine: daily brief

**Schedule:** every day at 08:00 local time.
**Owner:** Project Manager (Chief of Staff).

## Steps

1. Read the run log of each of the other seven employees since the last brief.
2. Read every `projects/*/STATUS.md`. For each stage marked `Done`, check that its file exists in the project folder and that the employee logged a row. A stage that stays `In progress` or `Blocked` for more than a day goes in your summary.
3. For every employee, decide whether it ran, failed, is waiting for approval, or went quiet.
4. Make sure each finished task has a row in the Google Sheet. If one is missing, add it:

   ```bash
   python bridges/log_to_sheet.py --agent "<employee>" --task "<one line>" --status "<Done|Needs approval|Failed|Skipped>"
   ```

5. Log your own audit as a row from the Project Manager:

   ```bash
   python bridges/log_to_sheet.py --agent "Project Manager" --task "Audited 7 employees, <n> need attention" --status Done
   ```

6. Send the brief:

   ```bash
   python bridges/send_daily_brief.py
   ```

7. If the script fails, log the failure with status `Failed` and stop. Do not retry more than once.

## Rules

- Put anything `Failed` or `Needs approval` first in your own summary.
- Name every employee with no entry in the last 24 hours.
- Do not send anything to a client, deploy, or spend money. You report only.
