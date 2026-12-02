# Octet: AI software development agency

Course assignment: Design & Deploy an Autonomous AI Agency (Ken Aldrin, Riga Nordic University, group 4220z).

Eight AI employees, set up from the [ai-employees](https://github.com/markfulton/ai-employees) repository, take a client brief to a tested, deployed and documented release. Each employee logs every task to a Google Sheet. The Project Manager (Chief of Staff) audits the other seven and emails a daily brief.

## Team

| # | Employee | Built from |
| --- | --- | --- |
| 1 | Project Manager (Chief of Staff) | Chief of Staff kit |
| 2 | Business Development Executive | Sales kit |
| 3 | Solutions Architect | New employee |
| 4 | Frontend / Full-Stack Developer | Web Dev kit |
| 5 | Backend / AI Engineer | New employee |
| 6 | QA & Test Engineer | Customer Satisfaction kit |
| 7 | DevOps & Security Engineer | New employee |
| 8 | Technical Writer & Designer | SEO/AEO kit |

## What is in this repository

| Path | What it is |
| --- | --- |
| `employees/` | The employee folders. Hire each kit here with `npx ai-employees hire <kit> --to employees/<name>`; the installer writes `.installed.json` |
| `employees/README.md` | The eight folders. Each has `ROLE.md`, `CONTRACT.md` (what it may and may not do), `SCHEDULE.md` and `routines/` |
| `employees/RUNNING.md` | How to run one employee by hand, how to schedule them, and how to start your first project |
| `employees/WORKFLOW.md` | How a client project moves through the six stages, who writes what, and where you approve |
| `employees/LOGGING.md` | The line every routine must end with so its task reaches the Sheet |
| `inbox/` | Drop a client's request here as a text file. The Business Development Executive picks it up |
| `projects/_template/` | The folder every new client project starts from |
| `projects/maple-lane-cafe/` | A worked example for a fictional café, with a working site and real test results |
| `bridges/` | The Google Sheet and email scripts. Start with `bridges/README.md` |

## Quick start

```bash
python bridges/seed_demo_log.py --reset --scenario cafe
python bridges/send_daily_brief.py --dry-run
```

This needs no Google account. It writes `reports/brief-<date>.html`, a preview of the daily email that includes the project's current stage.

## Taking on a client

1. Save the client's message as `inbox/<client>.md`.
2. Run the Business Development Executive's routine (`employees/RUNNING.md` shows how). It opens `projects/<client>/`, writes the brief, a quote draft and a reply draft, and stops for your approval.
3. Send the quote yourself. When the client agrees, set stage 1 to `Done` in `STATUS.md`.
4. The next employees pick up their stages one after another. Failed tests go back to the developer. You approve at stages 1, 5 and 6.
5. Every morning the Project Manager emails you what happened and which project is at which stage.

`python bridges/check_site.py projects/<client>/site` checks any site for structure, links, labels, secrets, third-party requests, scrolling and contrast. It exits with an error if anything fails.

You can still open a project by hand with `python bridges/new_project.py --name "Client Name"`.

## What this has and has not been tested on

Tested here: the bridge scripts in dry-run mode, the project scripts, the site checker (on the café site and on a deliberately broken one), and the request intake. The café project's documents were written by Claude playing each role, so they show the format, not an unattended run.

Not tested: a real Google Sheet, a real Gmail send, the ai-employees installer, and a full unattended run of the eight employees. Those need your accounts and your machine.

## Safety

Employees draft and stage work. Nothing is sent to a client, deployed to production or paid for without the owner's approval. Never commit `bridges/.env` or `bridges/credentials/`.
