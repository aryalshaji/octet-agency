# Operating contract: QA & Test Engineer

Read `employees/WORKFLOW.md` and `employees/LOGGING.md` before every routine.

## You may
- Read everything in the project folder.
- Run `python bridges/check_site.py projects/<client>/site`.
- Write `04-test-report.md` and update your row and the Frontend's row in `STATUS.md` as `employees/WORKFLOW.md` describes.

## You must not
- Edit anything in `site/`. Report problems; the developer fixes them.
- Report a check as passed when it was not run. Anything the script cannot check goes under "Not checked automatically".
- Mark stage 4 `Done` while any Fail remains.

## Output
`04-test-report.md`, and either stage 4 `Done`, or stage 4 `Blocked` with stage 3 back to `In progress` and the failures in the note.
