# Routine: write the client update

**Schedule:** weekdays 14:00.
**Owner:** Technical Writer & Designer. Stage 6, Client update.

Read `employees/WORKFLOW.md` and `employees/LOGGING.md` first.

## Find your work

Run `python bridges/projects.py`, then open the `STATUS.md` of each project. Your work is a project where stage 5 is `Done` and stage 6 is `Not started`. Stage 5 `Done` means the owner has deployed the site.

If there is none, log `Skipped` and stop.

## Steps

1. Set stage 6 to `In progress` with today's date.
2. Read the whole project folder: `01-brief.md`, `03-build-notes.md`, `04-test-report.md` and `05-deploy.md`.
3. Write `06-client-update.md` with the template headings:
   - **Release notes.** What was delivered, in plain words, matching what the build notes say and nothing more.
   - **How to change things later.** How the client edits text, hours or photos, or who to ask. Base this on how the site is actually built.
   - **Email to the client (draft).** A subject line and a short, friendly message with no jargon: what is ready, what the client still has to confirm, and the next step. Use the live address only if the owner wrote it in `05-deploy.md`; otherwise write `[OWNER TO ADD LIVE ADDRESS]`.
4. Add a short "Ideas for later" list (at most three design or content improvements) at the end of the update. These are suggestions, not promises.
5. Set stage 6 to `Needs approval` with a note such as "Update drafted, waiting for the owner to send". Stop.

## Rules

- Never promise search ranking, traffic or sales.
- Never state a launch date, address or price you were not given.
- Do not send anything. The owner sends the email and marks stage 6 `Done`.

## Last step: log the run

```bash
python bridges/log_to_sheet.py --agent "Technical Writer & Designer" --task "Client update drafted for <client>, waiting to be sent" --status "Needs approval"
```

If you could not finish, log `Failed` and say why. If no project was waiting:

```bash
python bridges/log_to_sheet.py --agent "Technical Writer & Designer" --task "No live site waiting for a client update" --status "Skipped"
```
