# Routine: qualify leads

**Schedule:** Mondays 10:00.
**Owner:** Business Development Executive.

Read `employees/WORKFLOW.md` and `employees/LOGGING.md` first.

## Find your work

Open `leads.md` in the repository root. The owner keeps it: one line per prospect, such as a business name, what they do, and how the owner found them. If the file does not exist or has no lines, log `Skipped` and stop.

You do not search the web for strangers and you do not contact anyone.

## Steps

1. For each lead, decide if it fits what the agency builds now: a small website for a local business or startup, with no payments, accounts or health data.
2. Write `leads-review.md` (replace it each week) with one block per lead:
   - **Fit:** Good, Maybe or No, with one reason.
   - **What they probably need:** one line, taken only from what is in `leads.md`.
   - **First message:** a short draft the owner can send. Mention only facts from `leads.md`.
3. Sort Good first.

## Rules

- Never claim you looked at a lead's website unless you did, and never invent details about their business.
- Drafts only. The owner decides who to contact.

## Last step: log the run

```bash
python bridges/log_to_sheet.py --agent "Business Development Executive" --task "Reviewed <n> leads, <n> good fit, drafts ready" --status "Needs approval"
```

If `leads.md` was missing or empty:

```bash
python bridges/log_to_sheet.py --agent "Business Development Executive" --task "No leads to review" --status "Skipped"
```
