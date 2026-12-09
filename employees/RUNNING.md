# Running the employees

## Start a project
Save the client's message as a text file in `inbox/`, for example `inbox/maple-lane-cafe.md`. The Business Development Executive picks it up. You can also open a project yourself with `python bridges/new_project.py --name "Client Name"`.

To keep a list of prospects, create `leads.md` in the repository folder with one line per business. The Business Development Executive reviews it on Mondays and writes `leads-review.md`. It never contacts anyone and never searches for strangers.

## Run one employee by hand
Open Claude Code in the repository folder and say:

> Follow employees/qa-test-engineer/routines/test-site.md

Replace the path with any routine. Run interactively first so you can see and approve what the employee does.

## Run one employee without watching
Claude Code can run a single prompt without a chat. The exact flags depend on your version, so check `claude --help`. The idea is:

```bash
claude -p "Follow employees/qa-test-engineer/routines/test-site.md"
```

A run with nobody watching needs the tool permissions it uses to be allowed in advance. Set that up after you have watched a few interactive runs.

## Schedule
Each employee's `SCHEDULE.md` lists its times. To schedule them yourself, add one cron line per routine, for example:

```cron
0 8 * * * cd /path/to/software-agency && claude -p "Follow employees/project-manager/routines/daily-brief.md"
```

The kit-based employees may bring their own scheduled routines. Use whichever you set up, but keep one scheduler per routine so nothing runs twice.

## Your first project
1. Run the employees one at a time, in stage order, and read each file they write.
2. Fix or reject anything wrong by editing the file or setting the stage to `Blocked` with a note.
3. The only approval is the handover. When the client's payment has arrived, set stage 6 to `Done` in `STATUS.md` and send the final website. You also send the proposals the Business Development Executive drafts, and save each client's emails in `inbox/` or `projects/<slug>/feedback/`.
4. When you trust an employee's output, let its schedule run it without you.
