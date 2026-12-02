# Logging rule for every employee

Every routine ends by logging what it did. Add this as the last step of each routine file, in every employee folder:

```markdown
## Last step: log the run

Run exactly one command, with the real result:

python bridges/log_to_sheet.py --agent "<this employee's name>" --task "<one line: what you did>" --status "<Done | Needs approval | Failed | Skipped>"

- Done: the task finished and needs nothing further.
- Needs approval: you staged work and a person must review it.
- Failed: the task stopped with an error. Say what failed in the task line.
- Skipped: the routine ran but there was nothing to do.

Log Failed even when you cannot fix the problem. Never log Done for work you did not finish.
```

Use the employee names exactly as in the table in the main README, for example `"QA & Test Engineer"`. The script also accepts short forms such as `qa` or `devops`.
