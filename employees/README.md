# The eight employees

Each employee has a folder of plain files:

- `ROLE.md`: who it is and what it is for
- `CONTRACT.md`: what it may and may not do, and where it stops for your approval
- `SCHEDULE.md`: when its routines run
- `routines/`: the step-by-step jobs it performs

Before any routine, every employee reads `employees/WORKFLOW.md` (how client projects move) and `employees/LOGGING.md` (how to log a run).

| Folder | Employee | Stage | Built from |
| --- | --- | --- | --- |
| `project-manager/` | Project Manager (Chief of Staff) | Audits all | Chief of Staff kit |
| `business-development-executive/` | Business Development Executive | 1 Brief | Sales kit |
| `solutions-architect/` | Solutions Architect | 2 Spec | New employee |
| `frontend-developer/` | Frontend / Full-Stack Developer | 3 Build | Web Dev kit |
| `backend-ai-engineer/` | Backend / AI Engineer | 3 Build, when needed | New employee |
| `qa-test-engineer/` | QA & Test Engineer | 4 Test | Customer Satisfaction kit |
| `devops-security-engineer/` | DevOps & Security Engineer | 5 Deploy | New employee |
| `technical-writer-designer/` | Technical Writer & Designer | 6 Client update | SEO/AEO kit |

## Using these files with the ai-employees kits

The three new employees (Solutions Architect, Backend / AI Engineer, DevOps & Security Engineer) are complete as written.

For the five kit-based employees, hire the kit with `npx ai-employees hire <kit> --to <empty folder>`. I could not check the installer's exact file layout. Read what it produced, then keep its files and copy this folder's `CONTRACT.md`, `SCHEDULE.md` and `routines/` in alongside them. Do not overwrite one set with the other without reading both. Where a kit routine and an agency routine overlap, the agency's `CONTRACT.md` wins.

## Running them

See `employees/RUNNING.md`.
