# How a client project moves through the agency

Every client gets one folder: `projects/<client-slug>/`. Employees never message each other. They hand work on by writing a file and updating the stage table in `STATUS.md`. The Project Manager reads every `STATUS.md` each morning.

Create a folder with: `python bridges/new_project.py --name "Client Name"`

## The six stages

| # | Stage | Owner | Reads | Writes | Gate |
| --- | --- | --- | --- | --- | --- |
| 1 | Brief | Business Development Executive | `00-client-request.md` (the client's own message) | `01-brief.md` (goals, pages, content received, scope, quote) and `00-reply-draft.md` | You send the quote and mark it `Done` when the client agrees |
| 2 | Spec | Solutions Architect | `01-brief.md` | `02-spec.md` (sitemap, stack, forms, hosting, acceptance checks) | |
| 3 | Build | Frontend / Full-Stack Developer, with the Backend / AI Engineer when the spec needs one | `02-spec.md` | `site/`, `03-build-notes.md`, and `backend/` with `03-backend-notes.md` when needed | |
| 4 | Test | QA & Test Engineer | `site/`, `02-spec.md` | `04-test-report.md` | Failed checks go back to stage 3 |
| 5 | Deploy | DevOps & Security Engineer | `site/`, `04-test-report.md` | `05-deploy.md` and `dist/` | You deploy, then mark it `Done` |
| 6 | Client update | Technical Writer & Designer | Everything above | `06-client-update.md` (release notes, how to edit, email draft) | You send it, then mark it `Done` |

## How an employee finds its work

Run `python bridges/projects.py` for one line per project, then open the `STATUS.md` of the ones that matter. Your work is a project where the stage before yours is `Done` and your own stage is `Not started`. Stages 1, 5 and 6 end at a gate, so the stage after them starts only after you, the owner, mark them `Done`. If nothing is waiting, log `Skipped` and stop. Do not do another employee's stage, even if you could.

## How an employee hands off

1. Do the work and write your file.
2. In `STATUS.md`, set your row's State and Updated date, and add one line of notes.
3. End your routine with the logging step from `employees/LOGGING.md`.

States: `Not started`, `In progress`, `Done`, `Needs approval`, `Blocked`.

At a gate, set `Needs approval` and stop. Only the owner changes `Needs approval` to `Done`, by editing `STATUS.md`. If you cannot continue, set `Blocked` and say why in the notes.

The gates are real actions in the world: sending a quote (stage 1), putting the site online (stage 5), and sending the client update (stage 6). The employees prepare them. DevOps never deploys. Nobody sends anything to a client.

## When a test fails

1. QA sets stage 4 to `Blocked` and stage 3 back to `In progress`. Both notes say how many checks failed and "see 04-test-report.md". QA logs `Failed`.
2. The Frontend developer reads the report, fixes only what failed, runs `python bridges/check_site.py`, and adds a "Fixes" section to `03-build-notes.md`.
3. The Frontend developer sets stage 3 to `Done` and stage 4 to `Not started`. QA then retests from the start.

When the spec calls for a backend, stage 3 is finished by whichever of the Frontend and Backend developers works second. The first leaves stage 3 `In progress` with a note saying their half is done.

## Rules for every employee

- Never invent facts about the client: prices, opening hours, addresses, reviews, awards, staff names. If the client has not supplied it, write `[CLIENT TO CONFIRM]` and flag it in your notes.
- Use only text and images the client supplied or that the owner confirmed you may use.
- Do not collect health, payment or other sensitive personal data on a client site. A contact form that asks for name, email and a message is the limit for the first projects.
- Do not send anything outside the agency. Drafts stay in the project folder until the owner sends them.
- Log honestly. `Failed` is better than a `Done` the next stage will have to undo.

## What the Project Manager does each morning

1. Read every `projects/*/STATUS.md` and note each project's current stage.
2. Check that every stage marked `Done` has its file and a log row. Add the row if it is missing.
3. Send the daily brief. It lists what failed or needs approval first, then each project's current stage, then one line per employee.
