# Routine: intake and brief

**Schedule:** weekdays 09:00 and 15:00.
**Owner:** Business Development Executive. Stage 1, Brief.

Read `employees/WORKFLOW.md` and `employees/LOGGING.md` first.

## Find your work

Do the first case that applies.

1. **New requests.** List the files in `inbox/`, ignoring `README.md`, `.gitkeep` and the `processed/` folder. Each file is one client request.
2. **Opened by hand.** Run `python bridges/projects.py`. A project whose stage 1 is `Not started` and that has a `00-client-request.md` is yours too.
3. **Nothing.** If neither case has anything, log `Skipped` and stop.

## Steps

For each request:

1. If it is a file in `inbox/`, open the project with `python bridges/new_project.py --request inbox/<file> --name "<client name>"`. The client name is in the request. If you cannot tell it, use the sender's business name or the file name, and say so in the brief. This copies the request to `00-client-request.md` and moves the original to `inbox/processed/`.
2. Read `00-client-request.md` and `employees/business-development-executive/pricing.md`.
3. Write `01-brief.md` in the project folder, using the template headings already there: the client, what they want, what they supplied, scope (included and not included), timeline, quote.
   - Take every fact from the request. If something is missing (opening hours, address, prices, photos, contact email), write `[CLIENT TO CONFIRM]` and list it under "Still missing".
   - If the request asks for something not offered (online ordering, payments, user accounts, health data), put it under "Not included" and say in the reply draft that it is not part of this package.
   - Take the price from `pricing.md`. If the line is empty, write `[owner sets]`. Never make up a price.
4. Write `00-reply-draft.md`: a short, friendly email to the client that says what we will build, the price, what we still need from them, and the next step. Plain words, no jargon. Do not send it.
5. In `STATUS.md`, set stage 1 to `Needs approval`, today's date, and a note such as "Brief and quote ready, 4 items missing".

## Rules

- The owner sends the quote and marks stage 1 `Done` once the client agrees. You never do either.
- One request is one project. Do not merge two clients into one folder.

## Last step: log the run

Run one command per request, with the real result. For example:

```bash
python bridges/log_to_sheet.py --agent "Business Development Executive" --task "Brief and quote drafted for <client>, <n> items missing" --status "Needs approval"
```

If `inbox/` was empty and no project was waiting:

```bash
python bridges/log_to_sheet.py --agent "Business Development Executive" --task "No new client requests" --status "Skipped"
```

If a step failed, log `Failed` and say what failed in the task line.
