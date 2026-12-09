# Routine: prepare deployment

**Schedule:** weekdays 13:00.
**Owner:** DevOps & Security Engineer. Stage 5, Deploy prep.

Read `employees/WORKFLOW.md` and `employees/LOGGING.md` first.

## Find your work

Run `python bridges/projects.py`, then open the `STATUS.md` of each project. Your work is a project where stage 4 is `Done` and stage 5 is `Not started`. Open `04-test-report.md` and confirm the verdict is Pass. If it is not, set stage 5 to `Blocked` with the reason.

If there is no such project, log `Skipped` and stop.

## Steps

1. Set stage 5 to `In progress` with today's date.
2. Security review of `site/` (and `backend/` if it exists). Look for and write down:
   - Secrets: API keys, passwords, tokens, private email addresses. Search the files; do not assume.
   - Third-party scripts, fonts, trackers or iframes, and what each would send to another server.
   - Forms: where they send data, what they collect, and whether the client needs a privacy notice.
   - Dependencies: if there is a `package.json` or `requirements.txt`, run the matching audit (`npm audit`, `pip-audit`) if it is installed. If it is not installed, say the dependencies were not scanned.
   - Hosting and HTTPS needs.
3. Copy the site into `dist/` in the project folder, ready to upload. Copy only what the site needs. Leave out notes and test files.
4. Write `05-deploy.md` with the template headings: target host and domain, security checks (what you looked for and found, with each risk ranked High, Medium or Low), and the go-live checklist. The checklist must include every `[CLIENT TO CONFIRM]` still on the page, the domain and HTTPS steps, and "The payment has arrived and the owner has marked stage 6 Done". Name the exact steps the owner follows on the host at the handover.
5. Set stage 5 to `Done` with a note such as "Pack ready, 2 risks (Low), 5 placeholders to resolve".

## Rules

- You never deploy, publish, change DNS or log in to a hosting account. The owner does that at the handover, after the payment.
- `dist/` is the final website. Never copy it into `docs/` or anywhere the client can reach it.
- If you found a High risk, say so first in `05-deploy.md` and in the log line.
- Never write a secret into any file, including the checklist.

## Last step: log the run

```bash
python bridges/log_to_sheet.py --agent "DevOps & Security Engineer" --task "Deployment pack and checklist ready for <client>, <n> risks" --status "Done"
```

If you blocked it or the review could not run, log `Failed` and say why. If no project was waiting:

```bash
python bridges/log_to_sheet.py --agent "DevOps & Security Engineer" --task "No tested site waiting for deployment prep" --status "Skipped"
```
