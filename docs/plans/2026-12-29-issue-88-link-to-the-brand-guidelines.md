# Plan: Link to the brand guidelines from the organization's documents (issue #88)

Risk tier: Low. Three small Markdown edits and no code. Each one can be checked against the published guidelines.

Domain skills: humanizer: invoke, for the new sentences in `LICENSING.md`. superpowers:test-driven-development: not applicable because no code or test changes. Django, API, authentication, Celery, React, Expo, design, payments, and email skills: not applicable because the change is Markdown only.

openpickleball/brand-assets#13 merged on 2026-12-27, so the issue is no longer blocked.

## Acceptance criteria

1. The `brand-assets` row in `README.md` no longer says the guidelines are unpublished, and links to them.
2. "The OPEN name" in `LICENSING.md` links to the guidelines and says that a public service run from OPEN's code, changed or not, needs its own name and logo.
3. The `ROADMAP.md` item no longer lists a policy for using the OPEN name. It still lists the conformance requirements.
4. Nothing in the three files contradicts the published guidelines, and nothing else in them changes.

## Files that change

1. `README.md`, the `brand-assets` row becomes:

   > | [brand-assets](https://github.com/openpickleball/brand-assets) | Logos, colors, typography, and the [brand guidelines](https://github.com/openpickleball/brand-assets/blob/main/GUIDELINES.md) |

2. `LICENSING.md`, "The OPEN name". Add one sentence to the end of the first paragraph:

   > The [brand guidelines](https://github.com/openpickleball/brand-assets/blob/main/GUIDELINES.md) say which uses are allowed, which need permission, and how to ask.

   Leave the second paragraph as it is, and add a third after it:

   > If you publish a modified version, or run a public service from OPEN's code, changed or not, give it its own name and logo. You can still say that it is based on OPEN's code. The guidelines list the exceptions, such as private copies and public forks kept for contributing back.

3. `ROADMAP.md`, "Required before ratings go live", the last bullet becomes:

   > - Define the conformance requirements for showing an OPEN rating

4. This plan.

## Order of work

This plan first, then the three edits, then the checks.

## Risks

- `LICENSING.md` could promise more or less than the guidelines do. It summarizes one rule and links to the guidelines for the rest.
- Links must be absolute, like the others in these files.
- Left out on purpose: `profile/README.md` has the same outdated `brand-assets` row. The issue does not list that file, and it needs a code owner's approval.
- Out of scope in the issue: the guidelines, `CHARTER.md`, `GOVERNANCE.md`, and defining the conformance requirements.

## Proof

- Criteria 1 to 3: search the files for the new text and for the old text, and check that the guidelines link returns 200.
- Criterion 4: compare the new text with "Forks and modified versions" in the guidelines, and read `git diff`. `README.md` and `ROADMAP.md` have one changed line each. `LICENSING.md` has one changed line and one new paragraph.
- The repository's script checks still pass. There is no Markdown check in CI.
- No live drive: there is no app here, and the text search covers the whole change.

Measured on `origin/main` (f3d08d7) before the change:

- `git grep -c "brand guidelines are not yet published" origin/main -- README.md`: 1.
- `git grep -c "policy for using the OPEN name" origin/main -- ROADMAP.md`: 1.
- `git grep -c -i "guidelines" origin/main -- LICENSING.md`: no match.
