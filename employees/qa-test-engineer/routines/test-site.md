# Routine: test the site

**Schedule:** weekdays 12:00 and 18:00.
**Owner:** QA & Test Engineer. Stage 4, Test.

Read `employees/WORKFLOW.md` and `employees/LOGGING.md` first.

## Find your work

Run `python bridges/projects.py`, then open the `STATUS.md` of each project. Your work is a project where stage 3 is `Done` and stage 4 is `Not started`. That also covers a retest after the Frontend fixed failures.

If there is none, log `Skipped` and stop.

## Steps

1. Set stage 4 to `In progress` with today's date.
2. Run the automatic check:

   ```bash
   python bridges/check_site.py projects/<slug>/site
   ```

   It prints a table of Pass, Fail, Warn and Skipped results and exits with an error if anything failed. If Chrome is installed somewhere unusual, add `--chrome /path/to/chrome`. If the layout checks show `Skipped`, say so in the report.
3. Read `02-spec.md`. Go through each acceptance check. For each one, use the script's result as evidence where it covers the check. Test the rest yourself by opening the page and looking, or by reading the files. A check you could not run goes under "Not tested", never under Pass.
4. Write `04-test-report.md` in the same shape as the template: a table of checks with Result and Evidence, a "Not tested" list, "Bugs" (one line each, with where to find it), and a "Verdict".
   - Evidence is something you saw or measured, such as "3 fields, 3 labels", not "looks fine".
   - The script's Warn lines go in the report. A Warn does not fail the build, but the Frontend should read it.
5. Verdict:
   - **Pass:** every check passed or is honestly listed as not tested, and the script reported no Fail. Set stage 4 to `Done` with a note such as "Pass, 0 bugs".
   - **Fail:** any Fail remains. Set stage 4 to `Blocked`, and set stage 3 back to `In progress`. In the notes of both rows, write the number of failures and "see 04-test-report.md".

## Rules

- You never edit `site/`. Report; the Frontend fixes.
- Never turn a Fail into a Pass because the fix looks small. Retest after the fix.
- Say what you did not test. A report that hides its gaps is worse than a short one.

## Last step: log the run

A build that passes:

```bash
python bridges/log_to_sheet.py --agent "QA & Test Engineer" --task "Tested <client>: pass, <n> checks, 0 bugs" --status "Done"
```

A build that fails is logged as `Failed`, on purpose, so the daily brief shows it first:

```bash
python bridges/log_to_sheet.py --agent "QA & Test Engineer" --task "Build failed QA for <client>: <n> failures sent back to Frontend" --status "Failed"
```

If no project was waiting:

```bash
python bridges/log_to_sheet.py --agent "QA & Test Engineer" --task "No build waiting for testing" --status "Skipped"
```
