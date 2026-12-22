# Plan: Match two policies to the Best Practices badge (issue #53)

Risk tier: High. The text is short, but it changes a public security commitment.

Domain skills: humanizer: invoke (public prose; plain language, no em dashes, no emojis). superpowers:test-driven-development: not applicable because no code or test changes. django, django-ninja-api, django-allauth, django-celery, python-fastapi, react, react-native, expo, frontend-design, dataviz, claude-api, brevo: not applicable because the change is Markdown only.

## Decisions

Posted as a plan on [issue #53](https://github.com/openpickleball/.github/issues/53#issuecomment-7933734588). Brad approved it with its exact wording on 2026-12-21 ([record](https://github.com/openpickleball/.github/issues/53#issuecomment-7934108799)), including:

- The matching sentence in `docs/security/incident-response.md`.
- OPEN's own severity rating decides when the 60 days apply, not CVSS.
- Written notes replace the generated notes decided on #23.

## Acceptance criteria

1. The `backend` and `frontend` rows of the "Releases and versioning" table in `CONTRIBUTING.md` ask for written notes, and say a generated list is not enough on its own.
2. `SECURITY.md` aims to ship a fix within 60 days once a problem rated medium or higher is publicly known, and says a sooner target in the table still applies.
3. `docs/security/incident-response.md` states the same limit.
4. The fix target table and the 90-day disclosure window don't change. Nothing else changes except this plan.

## Files that change

1. `CONTRIBUTING.md`, last cell of the `backend` and `frontend` rows. "GitHub releases with generated notes" becomes:

   > GitHub releases with written notes. A generated list of changes is not enough on its own

2. `SECURITY.md`, "What to expect". A new paragraph after "Each target counts from the day we receive the report.":

   > If a problem rated medium or higher is publicly known before we've fixed it, we aim to ship the fix within 60 days of the day it became public. If its target in the table comes sooner, that target still applies.

3. `docs/security/incident-response.md`, "Severity". A new sentence after the one that ends "if nobody reported it.":

   > If a problem rated Medium or higher is publicly known before the fix ships, aim to ship the fix within 60 days of the day it became public, or by its target if that comes sooner.

4. This plan.

## Order of work

This plan first, then the three edits in one commit, then the checks, reviews, and the pull request, which uses "Refs #53" because the badge work stays open.

## Risks

- **The limit could be read as extending the 7 and 30 day targets.** Each page says the sooner target applies.
- **The frontend doesn't meet the release notes rule yet.** It has release tags but no GitHub releases. The pull request says so. #53 covers the gap.
- **The badge rates severity with CVSS, and the policy doesn't.** The badge answer has to be checked against CVSS separately.
- **Pull request #82 also edits `CONTRIBUTING.md`,** in a different section. A trial merge must be clean.

## Proof

- Criterion 1: `grep -c 'generated notes' CONTRIBUTING.md` gives 0. On `main` (95cd8f5) it gives 2.
- Criteria 2 and 3: `grep -n '60 days' SECURITY.md docs/security/incident-response.md` finds one line in each. On `main` it finds none.
- Criterion 4: the diff shows only the edits above.
- The commands in `.github/workflows/scripts.yml` pass.
- Live drive: the three pages render through GitHub's Markdown API with the table intact.
- `git merge-tree` with the head of #82 reports no conflict.
