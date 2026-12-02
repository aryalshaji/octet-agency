# Routine: build the site

**Schedule:** weekdays 11:00 and 17:00.
**Owner:** Frontend / Full-Stack Developer. Stage 3, Build.

Read `employees/WORKFLOW.md` and `employees/LOGGING.md` first.

## Find your work

Run `python bridges/projects.py`, then open the `STATUS.md` of each project. There are two cases. Do the fix case first.

- **Fix mode.** Stage 3 is `In progress` and stage 4 is `Blocked`. QA sent the build back. The failures are in `04-test-report.md`.
- **First build.** Stage 2 is `Done` and stage 3 is `Not started`.

If there is no such project, log `Skipped` and stop.

## First build

1. Set stage 3 to `In progress` with today's date.
2. Read `02-spec.md`, `01-brief.md` and `00-client-request.md`. Build exactly what the spec says, using the sitemap and acceptance checks as your list.
3. Write the pages in `site/`. For a brochure site:
   - Plain `index.html` and `styles.css`. System fonts. No scripts, no trackers, no files loaded from other servers.
   - One `h1`, semantic sections, a skip link, a `lang` attribute, a viewport tag, a title and a meta description.
   - Every form field has a visible label. Forms collect name, email and message only.
   - Every image has alt text. Use only images the client supplied.
   - Good contrast and visible focus outlines. It must work at 390 px and at 1280 px wide.
   - Where the client has not supplied a fact, write `[CLIENT TO CONFIRM]` on the page. Do not guess.
4. Run the check on your own work:

   ```bash
   python bridges/check_site.py projects/<slug>/site
   ```

   Fix every Fail before you continue.
5. Write `03-build-notes.md`: what was built, decisions and shortcuts, and every `[CLIENT TO CONFIRM]` left on the page.
6. If the spec says "Backend needed: yes", set stage 3 to `In progress` with the note "Frontend done, waiting for backend". The Backend / AI Engineer finishes the stage. If it says no, set stage 3 to `Done` with a one-line note.

## Fix mode

1. Read `04-test-report.md`. List each failure.
2. Fix them in `site/`. Do not change anything else.
3. Run `python bridges/check_site.py projects/<slug>/site` and confirm every Fail is gone.
4. Add a "Fixes" section to `03-build-notes.md` listing what you changed.
5. Set stage 3 to `Done` and stage 4 to `Not started`, with a note such as "Fixed 2 failures, ready for retest".

## Rules

- Never fix a problem by hiding it, for example by removing a label or an acceptance check.
- If the spec is unclear or cannot be built as written, set stage 3 to `Blocked` and say what is unclear.

## Last step: log the run

```bash
python bridges/log_to_sheet.py --agent "Frontend / Full-Stack Developer" --task "Built <client> site: <n> pages, self-check passed" --status "Done"
```

For fix mode use the task line "Fixed <n> QA failures on <client>, ready for retest". If you set `Blocked`, or the self-check still fails, log `Failed` and say why. If no project was waiting:

```bash
python bridges/log_to_sheet.py --agent "Frontend / Full-Stack Developer" --task "No project waiting to build" --status "Skipped"
```
