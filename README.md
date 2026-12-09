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
| `docs/` | Client project pages and their demos, published with GitHub Pages |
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

1. The Business Development Executive looks for small local businesses on public pages and drafts a proposal for each (`leads-review.md`). You send the proposals yourself.
2. A business that likes a proposal writes to you through the Contact us page. Save the message as `inbox/<client>.md`.
3. Run the Business Development Executive's routine (`employees/RUNNING.md` shows how). It opens `projects/<client>/`, writes the brief and a reply draft, and creates the client's project page. Send the reply, with the page link, yourself.
4. The next employees pick up their stages one after another. The client opens their project page, sees a demo with a DEMO banner, and sends feedback by email. Save it as `projects/<client>/feedback/01.md`. The Frontend developer applies it and QA tests again.
5. When the client is happy, they pay you directly. **This is your one approval:** when the money has arrived, set stage 6 to `Done` and send the final website and the handover message.
6. Every morning the Project Manager emails you what happened and which project is at which stage. A project at stage 6 `Needs approval` is waiting for payment.

Client pages are written to `docs/clients/<project-code>/` and published with GitHub Pages (Settings, Pages, branch `main`, folder `/docs`). The repository is public, so use it for fictional or demo clients only. For a real client, use a private repository.

`python bridges/check_site.py projects/<client>/site` checks any site for structure, links, labels, secrets, third-party requests, scrolling and contrast. It exits with an error if anything fails.

You can still open a project by hand with `python bridges/new_project.py --name "Client Name"`.

## What this has and has not been tested on

Tested here: the bridge scripts in dry-run mode, the project scripts, the site checker (on the café site and on a deliberately broken one), and the request intake. The café project's documents were written by Claude playing each role, so they show the format, not an unattended run.

Not tested: a real Google Sheet, a real Gmail send, the ai-employees installer, and a full unattended run of the eight employees. Those need your accounts and your machine.

## Safety

Employees draft and stage work. Nothing is sent to a client, deployed to production or paid for without the owner's approval. Never commit `bridges/.env` or `bridges/credentials/`.
