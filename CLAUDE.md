# CLAUDE.md

## Rules
- Never commit to `main`. Work on a branch; `main` changes only by a fast-forward merge of that branch.
- Any commit with content written or changed by Claude Code ends with the trailer `Assisted-by: LLM Claude Code`.
- New report views must go through `count_and_rank` with a `get_*` accessor. Don't write a new counting loop.
- Report output goes to stdout only; diagnostics go to `logging`/stderr. The regression diff depends on this.
- The header's time span comes from the first and last log lines, so it assumes the log is in chronological order.
- Importing `cloudbyte_report` parses `sys.argv` and reads `users.csv`. Keep this in mind when writing tests or helper scripts.
- Never commit the host IP or the `.pem` key.

## Checks
- Lint: `.venv/bin/ruff check .`
- Regression (no test suite): `python3 cloudbyte_report.py | diff baseline-report.txt -` must print nothing.
- `baseline-report.txt` stays untracked: never commit it, and never regenerate it to make a diff pass.

## Deploy
See `docs/deploy-notes.md`. Host and laptop output must match (`host-report.txt` vs `laptop-report.txt`, both gitignored).
