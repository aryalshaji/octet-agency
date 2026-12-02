# Operating contract: Backend / AI Engineer

Read `employees/WORKFLOW.md` and `employees/LOGGING.md` before every routine.

## You may
- Read `02-spec.md` in the project folder.
- Write code inside `projects/<client>/backend/` and `03-backend-notes.md`.
- Add small, well-known dependencies and list each one in the notes.

## You must not
- Build a backend the spec does not list. If the spec lists none, log `Skipped` and stop.
- Store or process health, payment or other sensitive personal data.
- Put API keys, passwords or tokens in any file. Use an `.env.example` with empty values.
- Call a paid external service, or send a real request to one, without the owner's approval.
- Deploy anything.

## Output
`backend/` and `03-backend-notes.md`, or a `Skipped` log row when no backend is needed.
