# Plan: Credit the new contributors found by the December review (issue #57)

Risk tier: Low. Three table rows in one Markdown file. No code, workflow, or policy changes, and every claim can be checked against a public pull request.

Domain skills: humanizer: invoke (public prose; plain language, no em dashes, no emojis). django, django-ninja-api, django-allauth, django-celery, python-fastapi, react, react-native, expo, frontend-design, dataviz, claude-api, brevo: not applicable because the change is Markdown only.

## Scope

Issue #57 is a review that an organization owner runs. Only one of its tasks changes a file in this repository: "Add new contributors to CONTRIBUTORS.md". The rest is the owner's, and its results stay out of this repository, because membership can be private. This plan and its pull request therefore name no member and give no result of the membership or access review. The pull request says `Refs #57` and leaves the issue open.

## Facts checked on 2026-12-21

- `python3 scripts/response_report.py 2026-11` lists two first-time contributors, `Mugunth007` and `sahil-kumar11`. The same command for `2026-12` lists none so far.
- openpickleball/backend#329 by `Mugunth007` merged on 2026-11-29. It imports the email tasks in a test before checking that they are registered, so the test no longer depends on test order.
- openpickleball/frontend#374 by `sahil-kumar11` merged on 2026-11-29. It replaces the pipe with a middle dot in error page titles.
- openpickleball/backend#361 by `Tushar-Thakur01` closed without merging. openpickleball/backend#510, merged on 2026-12-06, replaced it, and says its approach follows #361. CONTRIBUTORS.md credits someone whose pull request a maintainer "replaces ... with a new one". The report can't list this case, because it counts merged pull requests only.
- openpickleball/backend#200, the only other pull request from someone not yet a contributor at the time, is already credited.

## Acceptance criteria

1. CONTRIBUTORS.md has one new row each for `Mugunth007`, `sahil-kumar11`, and `Tushar-Thakur01`, after the existing rows, in the existing format: a linked login, then what they did with a link to the pull request.
2. The row for `Tushar-Thakur01` links both #361 and the pull request that replaced it, #510.
3. Every row is true of the pull request it links, and every link works.
4. Existing rows and the rest of the file are unchanged. No em dashes or emojis are added.
5. Nothing in the branch names an organization member as such, or gives a result of the membership or access review.

## Files that change

- `CONTRIBUTORS.md`
- This plan.

## Order of work

1. Add these rows at the end of the table in `CONTRIBUTORS.md`:

   ```markdown
   | [@Mugunth007](https://github.com/Mugunth007) | Backend: making an email task test pass in any order ([backend #329](https://github.com/openpickleball/backend/pull/329)). |
   | [@sahil-kumar11](https://github.com/sahil-kumar11) | Frontend: making error page titles match the rest of the app ([frontend #374](https://github.com/openpickleball/frontend/pull/374)). |
   | [@Tushar-Thakur01](https://github.com/Tushar-Thakur01) | Backend: caching rating lookups ([backend #361](https://github.com/openpickleball/backend/pull/361), reworked in [#510](https://github.com/openpickleball/backend/pull/510)). |
   ```

2. Run the gate below, then commit.

## Risks

- Crediting someone who would rather not be listed. The file already says how to be removed.
- A login in a Markdown table doesn't notify anyone: GitHub sends no notification for mentions in files. The pull request description must not repeat the logins with an `@`.

## Proof

No automated test covers prose. The gate is the commands CI runs: the three script tests, and ruff and pytest in `stale_prs`. Criteria 1 to 4 are checked by reading the diff and requesting each added link. Criterion 5 is checked by reading the whole branch diff.
