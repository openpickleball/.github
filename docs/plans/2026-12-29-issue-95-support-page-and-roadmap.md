# Plan: Update the support page and the roadmap (issue #95)

Risk tier: Low. Two sentences of Markdown change, no code, and the maintainer already settled the pilot wording in openpickleball/developers#49. Being public copy about ratings does not raise it, because the wording is quoted and checkable by search.

Domain skills: humanizer: not applicable because the pilot wording is settled and quoted. superpowers:test-driven-development: not applicable because no code or test changes. Django, API, authentication, Celery, React, Expo, design, payments, and email skills: not applicable because the change is Markdown only.

## Acceptance criteria

1. `SUPPORT.md` no longer says that there are no player accounts or ratings to support. It says people can already sign up at app.openpb.org and record matches.
2. `SUPPORT.md` carries the pilot wording from developers#49, word for word, and nothing in it implies that an official rating is live.
3. `ROADMAP.md` says the reference engine is published, links its PyPI page, and gives no version number.
4. Nothing else in either file changes.

## Files that change

1. `SUPPORT.md`, the first paragraph becomes:

   > OPEN is in early development and run by volunteers, so replies may take a few days. You can already sign up at [app.openpb.org](https://app.openpb.org) and record matches. No official OPEN rating is live. Pilot ratings are unofficial and can change. Confirmed matches recorded in the pilot carry over and count toward official ratings.

2. `ROADMAP.md`, "Built so far", the first bullet becomes:

   > - Reference engine, published on [PyPI](https://pypi.org/project/openpickleball-engine/)

3. This plan.

## Order of work

This plan first, then both edits, then the checks.

## Risks

- `SUPPORT.md` is the default support page for every OPEN repository, so its links must stay absolute.
- The issue proposes slightly different words for the pilot sentences. The developers#49 notice replaces them, so every OPEN page says the same thing.
- Left out on purpose: `SECURITY.md` calls the engine's release line 1.0.x. That file needs code owner review and issue #95 does not list it.

## Proof

- Criteria 1 to 3: search both files for the new text and for the old text.
- Criterion 4: `git diff --stat` shows one line changed in each file.
- The repository's script checks still pass. There is no Markdown check in CI.
- No live drive: there is no app here, and the text search covers the whole change.

Measured on `origin/main` (446fea2) before the change:

- `git grep -n "no player accounts" origin/main -- SUPPORT.md`: one match, line 3.
- `git grep -n "1\.0\.0" origin/main -- ROADMAP.md`: one match, line 9.
- PyPI's latest `openpickleball-engine` is 1.1.0, and app.openpb.org answers with HTTP 200.
