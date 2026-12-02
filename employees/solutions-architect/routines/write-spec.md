# Routine: write the spec

**Schedule:** weekdays 10:00 and 16:00.
**Owner:** Solutions Architect. Stage 2, Spec.

Read `employees/WORKFLOW.md` and `employees/LOGGING.md` first.

## Find your work

Run `python bridges/projects.py`, then open the `STATUS.md` of each project. Your work is a project where stage 1 is `Done` and stage 2 is `Not started`. If there is none, log `Skipped` and stop.

Stage 1 `Done` means the owner approved the brief and the quote. Never start before that.

## Steps

1. Read `00-client-request.md` and `01-brief.md`.
2. Write `02-spec.md`, using the headings already in the template:
   - **Sitemap.** The pages or sections, in order.
   - **Stack and why.** Choose the simplest thing that does the job. For a brochure site that is static HTML and CSS with no build step. Add a backend only if a feature in the brief truly needs one.
   - **Content and data.** Where each piece of text comes from, which forms exist and what they collect. Mark anything missing `[CLIENT TO CONFIRM]`. State plainly: "Backend needed: yes" or "Backend needed: no".
   - **Hosting.** A static host unless the spec needs more. The client provides the domain.
   - **Acceptance checks.** A checklist QA can test one item at a time. Each item must be something a person or a script can answer yes or no to. Always include: one H1 and working navigation, no horizontal scrolling at 390 px and 1280 px, every form field labelled, text contrast at least 4.5 to 1, placeholder content clearly marked. Add checks for anything specific to this client.
3. If the brief needs health, payment or other sensitive personal data, do not design it. Set stage 2 to `Blocked` and write in the notes what the brief asks for and why you stopped, so the owner can decide.
4. Otherwise set stage 2 to `Done`, today's date, and a note such as "Static site, no backend, 7 acceptance checks".

## Last step: log the run

```bash
python bridges/log_to_sheet.py --agent "Solutions Architect" --task "Spec written for <client>: <stack>, backend <yes|no>" --status "Done"
```

If you set the stage to `Blocked`, log `Failed` and put the reason in the task line. If no project was waiting:

```bash
python bridges/log_to_sheet.py --agent "Solutions Architect" --task "No project waiting for a spec" --status "Skipped"
```
