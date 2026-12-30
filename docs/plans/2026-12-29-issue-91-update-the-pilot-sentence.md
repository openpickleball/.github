# Plan: Update the pilot sentence in GOVERNANCE.md to match the pilot notice (issue #91)

Risk tier: Low. One sentence of Markdown changes, no code, and no rule changes meaning.

Domain skills: humanizer: not applicable because the issue gives the exact sentence. superpowers:test-driven-development: not applicable because no code or test changes. Django, API, authentication, Celery, React, Expo, design, payments, and email skills: not applicable because the change is Markdown only.

## Acceptance criteria

1. `GOVERNANCE.md` no longer says "plans to run" or "demonstration rating".
2. Line 18 has the sentence proposed in the issue, and the sentence after it, which links to the pilot notice, stays.
3. Nothing else in `GOVERNANCE.md` changes. No rule changes meaning: the steward still can't declare a rating official, and the board must still be seated before any OPEN rating goes live.
4. The new sentence does not name the launch month.
5. The pull request changes nothing but this sentence and this plan, and says that it is a rewording that can merge without the 14 days.

After the pull request opens, and not part of the diff: a code owner who didn't write it approves it, and `GOVERNANCE.md` is ticked in the list of old terms on #63 once it merges.

## Files that change

1. `GOVERNANCE.md`, line 18. Replace the first sentence:

   > Before then, the steward plans to run a small pilot in which every rating is a demonstration rating.

   with:

   > Before then, the steward will run a small pilot in which every rating is a pilot rating, not an official OPEN rating.

   The rest of the line stays: "The [pilot notice](https://github.com/openpickleball/.github/blob/main/PILOT.md) explains it."

2. This plan.

## Order of work

This plan first, then the edit, then the checks.

## Risks

- A rewording that changes a rule would need the 14 days. The sentence describes the pilot and is not in the list of the steward's limits. "Not an official OPEN rating" repeats what those limits already say.
- Naming January 2027 here would leave a second copy to update if the launch slips. `PILOT.md` has the date.
- Left out on purpose: the announcement's old wording, which #92 covers.

## Proof

- Criteria 1, 2 and 4: search `GOVERNANCE.md` for the old and new text, and read line 18.
- Criteria 3 and 5: `git diff` shows one changed line in `GOVERNANCE.md` and no other file except this plan. Compare the sentence with "Pilot ratings are not official" in `PILOT.md`.
- The repository's script checks still pass. There is no Markdown check in CI.
- No live drive: there is no app here, and the text search covers the whole change.

Measured on `origin/main` (e8f781e) before the change:

- `git grep -n -i "plans to run\|demonstration" origin/main -- ':!docs/plans'`: one match, `GOVERNANCE.md:18`.
