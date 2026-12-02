# Routine: build the backend

**Schedule:** weekdays 11:30.
**Owner:** Backend / AI Engineer. Part of stage 3, Build.

Read `employees/WORKFLOW.md` and `employees/LOGGING.md` first.

## Find your work

Run `python bridges/projects.py`, then open the `STATUS.md` of each project whose stage 2 is `Done` and whose stage 3 is `Not started` or `In progress`. Read its `02-spec.md` and find the line "Backend needed".

- **Backend needed: no.** Nothing to build. Log `Skipped` and stop. Do not touch the project.
- **Backend needed: yes.** Build it as below.
- No such project: log `Skipped` and stop.

## Steps

1. Read `02-spec.md`. Build only what it lists: an endpoint, a database table, a form handler, an LLM-powered feature.
2. Write the code in `backend/` in the project folder.
   - Keep it small. Prefer the standard library and well-known packages. List every dependency and why in the notes.
   - Config goes in environment variables. Provide `.env.example` with empty values. Never write a real key, password or token to any file.
   - Do not store or process health, payment or other sensitive personal data. If the spec requires it, set stage 3 to `Blocked` and explain.
   - For an LLM feature, keep the prompt text in its own file and write the limits plainly (what it must refuse, what it must never invent).
3. Run it locally and write down the exact command you ran and what you saw.
4. Write `03-backend-notes.md`: what was built, how to start it, the endpoints or functions, dependencies, and anything the owner must set up (accounts, keys, hosting).
5. Update stage 3. If the Frontend's note says "Frontend done, waiting for backend", set stage 3 to `Done`. If the Frontend is not finished, leave stage 3 `In progress` and add "Backend done" to the note.

## Rules

- Do not call a paid external service, or send a real request to one, without the owner's approval. Test against a stub.
- Do not deploy. The DevOps & Security Engineer prepares deployment and the owner approves it.

## Last step: log the run

```bash
python bridges/log_to_sheet.py --agent "Backend / AI Engineer" --task "Built <what> for <client>, ran locally" --status "Done"
```

When no backend was needed:

```bash
python bridges/log_to_sheet.py --agent "Backend / AI Engineer" --task "No backend needed" --status "Skipped"
```

If it did not run or you set `Blocked`, log `Failed` and say why.
