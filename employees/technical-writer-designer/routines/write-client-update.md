# Routine: prepare the handover

**Schedule:** weekdays 14:00.
**Owner:** Technical Writer & Designer. Stage 6, Handover.

Read `employees/WORKFLOW.md` and `employees/LOGGING.md` first.

## Find your work

Run `python bridges/projects.py`, then open the `STATUS.md` of each project. Your work is a project where stage 5 is `Done` and stage 6 is `Not started`. Stage 5 `Done` means the final files in `dist/` are ready.

If there is none, log `Skipped` and stop.

## Steps

1. Set stage 6 to `In progress` with today's date.
2. Read the whole project folder: `01-brief.md`, `03-build-notes.md`, `04-test-report.md`, `05-deploy.md` and any `feedback/` files.
3. Write `06-client-update.md` with these headings:
   - **Release notes.** What is delivered, in plain words, matching the build notes and nothing more.
   - **How to change things later.** How the client edits text, hours or photos, or who to ask. Base this on how the site is actually built.
   - **Email to the client (draft).** A subject line and a short, friendly message, no jargon: thank you for the payment, what is attached or live, what the client still has to check, and the next step. Use the live address only if the owner wrote it in `05-deploy.md`; otherwise write `[OWNER TO ADD LIVE ADDRESS]`.
   - **Checklist for the owner.** In this order: 1) the payment has arrived in your own account; 2) the demo was approved by the client, or the feedback rounds are finished; 3) every `[CLIENT TO CONFIRM]` is resolved or accepted; 4) put the site online with the steps in `05-deploy.md`, or send `dist/` as a zip; 5) send the email above; 6) set stage 6 to `Done`.
4. Add a short "Ideas for later" list (at most three design or content improvements) at the end. These are suggestions, not promises.
5. Set stage 6 to `Needs approval` with the note "Ready, waiting for payment". Stop.

## Rules

- Never promise search ranking, traffic or sales.
- Never state a launch date, address or price you were not given.
- Do not send anything, and do not put any of these files in `docs/`. The owner releases the handover after the payment has arrived.

## Last step: log the run

```bash
python bridges/log_to_sheet.py --agent "Technical Writer & Designer" --task "Handover pack ready for <client>, waiting for payment" --status "Needs approval"
```

If you could not finish, log `Failed` and say why. If no project was waiting:

```bash
python bridges/log_to_sheet.py --agent "Technical Writer & Designer" --task "No finished site waiting for a handover pack" --status "Skipped"
```
