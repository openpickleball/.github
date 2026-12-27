# Plan: Say in PILOT.md that the pilot launches in January 2027 (issue #89)

Risk tier: Medium. Markdown only, but it changes a notice that is out for public comment and makes a public promise about a date, so the owner approves the wording before it is committed.

Domain skills: humanizer: invoke (public prose; plain language, no em dashes, no emojis). superpowers:test-driven-development: not applicable because no code or test changes. django, django-ninja-api, django-allauth, django-celery, python-fastapi, react, react-native, expo, frontend-design, dataviz, claude-api, brevo: not applicable because the change is Markdown only.

## Owner's decisions (2026-12-27)

1. The wording below is approved, including the term change in `ROADMAP.md` and the threat model. `GOVERNANCE.md` gets its own pull request.
2. Commits, pushes, and a pull request are allowed on the `issue-89-pilot-launches-january-2027` branch only. The owner merges.

## Acceptance criteria

1. `PILOT.md` says near the top and under "When it starts" that the pilot is launching in January 2027, and gives January 19, 2027 as the closing date for comments.
2. "When it starts" still says that comments are open for 30 days, that the pilot opens only after the outcome is recorded on #63, and that the exact opening date will be posted in Announcements and on #63.
3. `PILOT.md` still says that everything recorded before the pilot opens will be erased, and nothing in it suggests that official ratings launch in January.
4. `PILOT.md`, `ROADMAP.md`, and `docs/security/threat-model.md` say "pilot rating", never "demonstration rating". Where each page introduces the term, it says that these ratings are for testing and can change. None calls them official.
5. `PILOT.md` agrees with the announcement (discussion #72) on every date and promise, and with openpb.org.
6. The change is noted on #63 once it is merged.

## Files that change

1. `PILOT.md`, first paragraph:

   > The OPEN pilot is launching in January 2027. It will be small: a few real leagues and partner platforms will send in real match results before OPEN's governing board is seated. This notice explains what that means for your data, so that you can comment before it starts.

2. `PILOT.md`, first bullet of the short version:

   > - Every rating in the pilot is a pilot rating, not an official OPEN rating. It is for testing and can change.

3. `PILOT.md`, "When it starts", first three paragraphs. The fourth, about the erasure, doesn't change:

   > The OPEN pilot is launching in January 2027. Comments on this notice are open for 30 days, until January 19, 2027. Reply to the [announcement](https://github.com/orgs/openpickleball/discussions/72), or email info@openpb.org if you would rather not comment in public. Please keep real player names, contact details, and match histories out of public posts.
   >
   > After comments close, the steward records what people said and what changed on [issue #63](https://github.com/openpickleball/.github/issues/63). Comments sent by email are summarized without names. The pilot opens only after that, and no league or partner platform sends in real matches before it does.
   >
   > We will post the exact opening date in [Announcements](https://github.com/openpickleball/.github/discussions/categories/announcements) and on issue #63. Until the pilot opens, nothing you record is permanent.

4. `PILOT.md`, the "Ratings are demonstrations" section:

   > ## Pilot ratings are not official
   >
   > Every rating you see in the pilot is a pilot rating. It is for testing. It may be wrong, and it may change a lot. Please don't use one to decide who can enter an event.
   >
   > Ratings stay pilot ratings at least until the rating engine has been tuned on enough real matches and the governing board has approved official ratings.

   The rest of the second paragraph doesn't change.

5. `PILOT.md`, "How matches are used": "the demonstration ratings" becomes "the pilot ratings".
6. `PILOT.md`, sign-up note, first bullet:

   > - Ratings in the pilot are pilot ratings. They are for testing and can change. They are not official OPEN ratings and shouldn't decide who can enter an event.

7. `ROADMAP.md`, "Built so far": "is a demonstration rating." becomes "is a pilot rating, which is for testing and can change.", and "read demonstration ratings" becomes "read pilot ratings".
8. `docs/security/threat-model.md`, "Scope": "any rating you see is a demonstration rating." becomes "any rating you see is a pilot rating, which is for testing and can change."
9. This plan.

## Order of work

This plan first, then the edits above in one commit, then the checks, the reviews, and the pull request. After the merge, a comment on #63 records both changes (the date and the term).

The pull request uses "Closes #89", so the note on #63 has to follow the merge promptly.

## Risks

- **Riskiest: the date.** Comments close on January 19 and the database reset (openpickleball/backend#711) comes after that, which leaves January 20 to 31. If January slips, this notice and openpb.org change together.
- **Naming the month could look as if comments don't matter.** The notice still says the pilot opens only after the outcome is recorded.
- **The heading's link changes** to `#pilot-ratings-are-not-official`. A code search of the organization found no link to the old one.
- **The published Privacy Policy (version 31) still says "demonstration ratings"** until openpickleball/frontend#986 ships. openpb.org's home page and the app already say "pilot rating".

Left out on purpose:

- `GOVERNANCE.md` line 18 also uses the old term. It needs the backup owner's approval, which would hold up this change, so it gets its own pull request. #63 tracks it.
- The announcement (discussion #72) keeps its old term. It is a dated post, and editing it is the owner's call.
- Older files in `docs/plans` are records and don't change.

## Proof

No automated test fits a wording change. The gate is the commands in `.github/workflows/scripts.yml`.

- Criteria 1 to 3: read the rendered page against the criteria. `grep -c 'January 2027' PILOT.md` gives 2, and `grep -c 'January 19, 2027' PILOT.md` gives 1.
- Criterion 4: `grep -ciE demonstration` gives 0 in the three files.
- Criterion 5: compare with discussion #72 and the live home page.
- Every link in a changed line answers, no em dash or emoji is added, and the three pages render through GitHub's Markdown API.

Measured on the default branch (79bda2b): `git show origin/main:<file> | grep -ciE demonstration` gives 6 for `PILOT.md`, 2 for `ROADMAP.md`, and 1 for the threat model. `grep -c January` gives 0 for `PILOT.md`.
