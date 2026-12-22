# Plan: Update the threat model for the pilot and the removed legal name (issue #66)

Risk tier: Low. Wording in one Markdown document that describes security controls. No code, workflow, or policy changes, and every claim can be checked by reading its source.

Domain skills: humanizer: invoke (public prose, plain language, no em dashes, no emojis). Every framework, UI, API, email, and chart skill: not applicable because the change is Markdown only.

## Facts checked on 2026-12-21

Against the backend's `main` (ed35cadf) and v0.2.0, the release production runs (its Deploy run succeeded on 2026-12-19):

- **Sign-ups and the pilot.** `PILOT.md` says anyone can sign up at app.openpb.org, the pilot is not open, and everything recorded before it opens will be erased. A maintainer comment of 2026-12-19 on backend#67 says closing backend#68 "did not mean that production held real player data", and that sign-ups are open. backend#535 says "There are no partners or players yet" (2026-12-10). The owner answered on 2026-12-21: no real player has signed up.
- **backend#103** closed on 2026-12-04. The app runs as the database user `open_app`, which owns no table and can only read and add audit rows (ADR 0087). Only the deploy's migrate job holds the owner's credentials.
- **Legal name.** Neither stored nor derived (ADR 0119). The first and last name are stored encrypted.
- **Encryption.** The first and last name, birth year and month, gender division, and two-factor secrets are encrypted in the player and two-factor records. The display name is not, and it can be the player's full name. A session can hold signup details, and a two-factor secret while it is being set up, unencrypted (ADR 0046). A session can last for weeks (ADR 0047).
- **Code owner review.** Anyone with admin access to this repository can skip the review or change the rule (GOVERNANCE.md, "Reviewing the charter and governance files").
- **Profile pictures** are on in production (`PROFILE_PICTURES_ENABLED` is true in `.do/production.yaml` in v0.2.0), in a private Space (ADR 0107).
- **Data exports** are stored encrypted, with a link that works once and lasts 24 hours (ADR 0051).
- **Trusted submitters.** Verified organizers are no longer the only ones: an app that two moderators approved can submit directly (ADR 0128). Both start with a trial (ADR 0064, ADR 0128).
- **Duplicates.** Since ADR 0148 (on `main`, not in v0.2.0) an unconfirmed player report no longer holds a trusted match. It sits beside it and does not count.
- **Player reports.** A trusted submitter's word never makes a player's report move ratings. Only a player on the other team confirming it does (ADR 0024, ADR 0148).
- **Old matches.** A match played more than 30 days ago is refused (ADR 0133).
- **Throttles.** The per-IP throttle is mounted on the public operations (v0.2.0: `status_ratings`, `status_email`, `status_webhooks`, `list_listed_organizers`) and the rating card (ADR 0140). Partner apps have their own (ADR 0030).
- **Workflows.** `status` has no DCO check. `clients`, `partner-docs`, and `status` have no Scorecard workflow. All 11 repositories have secret scanning on.
- **Packages.** `openpickleball-engine` and `openpickleball-client` are on PyPI, and `@openpickleball/client` is on npm.

## Acceptance criteria

1. The scope paragraph no longer says the service is not open to players. It keeps "No OPEN rating is live", says sign-ups are open and the pilot is not, and states whether real players have signed up.
2. That statement is version A, which the owner confirmed on 2026-12-21, so the pull request is no longer held. Version B stays in this plan as the wording to switch to at the first real sign-up.
3. The page does not say "legal name".
4. The page no longer calls backend#103 open, and says what is still left of that gap.
5. The asset list covers what the backend holds now, including profile pictures and data export files.
6. Every other statement matches the backend's `main` and the service as it runs.
7. No detail of an open, unfixed vulnerability is added. Every limit named is already public in an ADR or GOVERNANCE.md.
8. No em dashes or emojis, and every link works.

## Files that change

- `docs/security/threat-model.md` and this plan.

## Order of work

All edits are in `docs/security/threat-model.md`. `ADR` stands for `https://github.com/openpickleball/backend/blob/main/docs/adr`.

1. **Scope.** Replace the last sentence of the paragraph with a new paragraph, version A:

   > No OPEN rating is live: any rating you see is a demonstration rating. The [pilot](../../PILOT.md) isn't open yet, but anyone can already sign up at [app.openpb.org](https://app.openpb.org). As of December 21, 2026, no real player has signed up, so the service holds no real player data. That can change any day, so treat every account you didn't create as a real person's, and follow the rules for [good-faith research](../../SECURITY.md#good-faith-research).

   Version B, for the first real sign-up, replaces the two sentences from "As of" to the end:

   > Real players have signed up, so the service holds real player data. Treat every account you didn't create as a real person's, and follow the rules for [good-faith research](../../SECURITY.md#good-faith-research).

2. **What we protect.** Replace the list with:
   - Player data: accounts, first and last name, birth year and month, gender division, contact email, city and region, home club, profile pictures, and the IP address and browser of each signed-in session
   - Data export files, which gather most of what OPEN holds about one player
   - Database backups, and any de-identified copies of match data made to tune the rating engine
   - Ratings and rating history
   - Match results and their confirmations
   - The audit log
   - Partner OAuth credentials and webhook signing secrets
   - The GitHub organization and its repositories
   - The packages OPEN publishes on PyPI and npm
   - The openpb.org domain, its DNS, and its email
3. **Rating manipulation.**
   - Player reports: "A match a player reports moves ratings only once a player on the other team confirms it ([ADR 0013], [ADR 0024])." The sentence on disputes stays, with its own [ADR 0013] citation.
   - Trusted submitters: "Two kinds of trusted submitter can record matches that count at once: organizers that a moderator has verified ([ADR 0021]) and apps that two moderators have approved to submit directly ([ADR 0128]). Each starts with a trial, when a match counts only after a player on each team confirms it or a moderator releases it ([ADR 0064]). An organizer's members must use two-factor authentication to act for it ([ADR 0043])."
   - Duplicates: "Likely duplicate matches are refused, held, or kept from counting ([ADR 0011], [ADR 0148])."
   - Dates: "A match dated outside its event, or played more than 30 days ago, is refused ([ADR 0052], [ADR 0133]), and an implausible number of matches for one player in a day is flagged ([ADR 0052])."
   - Audit log: add "The app runs as a database user that doesn't own the table and can only read and add rows ([ADR 0087])."
4. **Data leaks.**
   - Replace the first bullet, which said "legal name": "The first and last name, birth year and month, gender division, and two-factor secrets are encrypted in the player and two-factor records. The staff admin hides those player fields until someone uses a deliberate reveal, which is recorded in the audit log. The display name, which can be the player's full name, is not encrypted ([ADR 0046])."
   - New bullet: "A data export is stored encrypted. Its download link works once, only for the signed-in player it belongs to, and expires after 24 hours ([ADR 0051])."
   - New bullet: "Profile pictures are kept in private storage, and OPEN checks who may see a picture each time it is requested. Location and camera details are removed on upload ([ADR 0107])."
   - Throttles: "API throttling limits how many requests one signed-in account or one partner app can make. Public operations, such as service status and the rating card, are limited per IP address ([ADR 0030], [ADR 0140])."
5. **Supply chain.**
   - Add `.pre-commit-hooks.yaml` to the code owner list.
   - "Pull requests check each commit for a DCO sign-off in every repository except [status], and OpenSSF Scorecard reviews the security practices of every repository except [clients], [partner-docs], and [status]."
6. **Known gaps.**
   - Replace the audit log bullet: "A database trigger can't stop the audit log table's owner or a database superuser, who can turn it off ([ADR 0007]). The app no longer runs as either ([ADR 0087]), but the deploy job that runs migrations still uses the owner's credentials, so someone who controls OPEN's hosting could change the log."
   - New bullet: "The session can hold signup details, and a two-factor secret while it is being set up, unencrypted ([ADR 0046]). A session can last for weeks ([ADR 0047])."
   - New bullet: "Anyone with admin access to this repository can skip the code owner review or change the rule. GOVERNANCE.md limits when they may skip it, and requires every rule change to be recorded in a public issue ([Reviewing the charter and governance files](../../GOVERNANCE.md#reviewing-the-charter-and-governance-files))."

## Not doing

- Stating the number of accounts. Only the owner can check it, and it goes stale.
- Listing social login (ADR 0151). No provider is turned on.

## Risks

- Version A goes stale at the first real sign-up. It carries its date, and the pull request says to switch to version B then.

## Proof

- `grep -in "legal name\|not open to players\|still open"` on the page returns nothing.
- Every backend ADR link names a file on the backend's `main`, and every relative link and anchor resolves.
- The repository's script and `stale_prs` checks pass, as in `scripts.yml`.
- Live drive: not needed. There is nothing to run.
