# Threat model

This page lists what OPEN protects, who might attack it and how, and what stops them today. It helps researchers decide what to test and helps maintainers see where the gaps are. To report a problem, follow the [security policy](../../SECURITY.md).

## Scope

The hosted service: the [backend](https://github.com/openpickleball/backend) API, the public app, the developer site at [dev.openpb.org](https://dev.openpb.org), and the [openpickleball](https://github.com/openpickleball) GitHub organization that holds their code.

No OPEN rating is live: any rating you see is a pilot rating, which is for testing and can change. The [pilot](../../PILOT.md) isn't open yet, but anyone can already sign up at [app.openpb.org](https://app.openpb.org). As of December 21, 2026, no real player has signed up, so the service holds no real player data. That can change any day, so treat every account you didn't create as a real person's, and follow the rules for [good-faith research](../../SECURITY.md#good-faith-research).

## What we protect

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

## Threats and current controls

Backend controls link to the decision record (ADR) that describes them.

### Rating manipulation

Fake or colluding matches, forged confirmations, getting around organizer verification, and sandbagging (losing on purpose to lower a rating).

- A match a player reports moves ratings only once a player on the other team confirms it ([ADR 0013](https://github.com/openpickleball/backend/blob/main/docs/adr/0013-match-confirmation-and-changes.md), [ADR 0024](https://github.com/openpickleball/backend/blob/main/docs/adr/0024-engine-match-type-confirmers-and-rating-format.md)). Any participant can dispute a match, which stops it counting until the dispute is settled ([ADR 0013](https://github.com/openpickleball/backend/blob/main/docs/adr/0013-match-confirmation-and-changes.md)).
- Two kinds of trusted submitter can record matches that count at once: organizers that a moderator has verified ([ADR 0021](https://github.com/openpickleball/backend/blob/main/docs/adr/0021-organizers-are-the-trusted-submitters.md)) and apps that two moderators have approved to submit directly ([ADR 0128](https://github.com/openpickleball/backend/blob/main/docs/adr/0128-approved-apps-submit-matches-directly.md)). Each starts with a trial, when a match counts only after a player on each team confirms it or a moderator releases it ([ADR 0064](https://github.com/openpickleball/backend/blob/main/docs/adr/0064-organizer-and-application-vetting.md)). An organizer's members must use two-factor authentication to act for it ([ADR 0043](https://github.com/openpickleball/backend/blob/main/docs/adr/0043-mfa-totp-and-recovery-codes.md)).
- Likely duplicate matches are refused, held, or kept from counting ([ADR 0011](https://github.com/openpickleball/backend/blob/main/docs/adr/0011-duplicate-match-detection.md), [ADR 0148](https://github.com/openpickleball/backend/blob/main/docs/adr/0148-repeat-matches-on-one-day.md)). Unusual volumes from trusted submitters are flagged ([ADR 0049](https://github.com/openpickleball/backend/blob/main/docs/adr/0049-flag-unusual-submissions.md)). A match dated outside its event, or played more than 30 days ago, is refused ([ADR 0052](https://github.com/openpickleball/backend/blob/main/docs/adr/0052-plausibility-checks-event-dates-and-player-daily-matches.md), [ADR 0133](https://github.com/openpickleball/backend/blob/main/docs/adr/0133-matches-older-than-30-days-are-refused.md)), and an implausible number of matches for one player in a day is flagged ([ADR 0052](https://github.com/openpickleball/backend/blob/main/docs/adr/0052-plausibility-checks-event-dates-and-player-daily-matches.md)).
- Changes to matches and ratings are recorded in an append-only audit log. The app's code can't edit or delete its rows, and a database trigger refuses edits and deletes ([ADR 0007](https://github.com/openpickleball/backend/blob/main/docs/adr/0007-append-only-audit-log.md)). The app runs as a database user that doesn't own the table and can only read and add rows ([ADR 0087](https://github.com/openpickleball/backend/blob/main/docs/adr/0087-database-users-and-data-store-tls.md)).
- Nothing targets sandbagging yet. No OPEN rating is live, so there is no rating to sandbag.

### Account takeover

Credential stuffing, phishing, session theft, and takeover of a maintainer's or owner's account.

- Two-factor authentication with TOTP and recovery codes ([ADR 0043](https://github.com/openpickleball/backend/blob/main/docs/adr/0043-mfa-totp-and-recovery-codes.md)), and passkeys, which resist phishing ([ADR 0056](https://github.com/openpickleball/backend/blob/main/docs/adr/0056-passkeys.md)). Staff, superusers, moderators, and owners of a partner application with production access must use it.
- Login rate limits, a check that refuses passwords found in known breaches, session time limits, and an email for each sign-in from a new device ([ADR 0047](https://github.com/openpickleball/backend/blob/main/docs/adr/0047-account-security-limits-and-sessions.md)).
- Security headers, and session cookies that the browser keeps to one host ([ADR 0040](https://github.com/openpickleball/backend/blob/main/docs/adr/0040-security-headers-and-cookies.md)).
- GOVERNANCE.md requires two-factor authentication on every account that controls an OPEN asset, and that each asset be recoverable by two people ([Account recovery](../../GOVERNANCE.md#account-recovery)).

### Data leaks

An API that returns more than it should, an exposed backup or export, or personal data in logs.

- The first and last name, birth year and month, gender division, and two-factor secrets are encrypted in the player and two-factor records. The staff admin hides those player fields until someone uses a deliberate reveal, which is recorded in the audit log. The display name, which can be the player's full name, is not encrypted ([ADR 0046](https://github.com/openpickleball/backend/blob/main/docs/adr/0046-encrypt-personal-data-fields.md)).
- A data export is stored encrypted. Its download link works once, only for the signed-in player it belongs to, and expires after 24 hours ([ADR 0051](https://github.com/openpickleball/backend/blob/main/docs/adr/0051-player-data-export.md)).
- Profile pictures are kept in private storage, and OPEN checks who may see a picture each time it is requested. Location and camera details are removed on upload ([ADR 0107](https://github.com/openpickleball/backend/blob/main/docs/adr/0107-profile-pictures-behind-a-setting.md)).
- API throttling limits how many requests one signed-in account or one partner app can make. Public operations, such as service status and the rating card, are limited per IP address ([ADR 0030](https://github.com/openpickleball/backend/blob/main/docs/adr/0030-api-throttling.md), [ADR 0140](https://github.com/openpickleball/backend/blob/main/docs/adr/0140-public-rating-card.md)).
- The audit log never holds passwords, tokens, secrets, or recovery codes ([ADR 0007](https://github.com/openpickleball/backend/blob/main/docs/adr/0007-append-only-audit-log.md)).

### Supply chain

A compromised dependency, GitHub Action, or workflow.

- Changes to the charter, GOVERNANCE.md, CODEOWNERS, FUNDING.yml, SECURITY.md, `.pre-commit-hooks.yaml`, the organization profile, and this repository's workflows, actions, and scripts need a code owner's review ([Reviewing the charter and governance files](../../GOVERNANCE.md#reviewing-the-charter-and-governance-files)).
- Pull requests check each commit for a DCO sign-off in every repository except [status](https://github.com/openpickleball/status), and OpenSSF Scorecard reviews the security practices of every repository except [clients](https://github.com/openpickleball/clients), [partner-docs](https://github.com/openpickleball/partner-docs), and [status](https://github.com/openpickleball/status).
- GitHub secret scanning for known provider patterns is on for every repository.
- This repository scans its full git history for secrets with gitleaks on every pull request and every push to `main`.
- This repository's workflows pin each GitHub Action to a commit SHA. Dependabot proposes updates to those actions, and to the Python packages in `stale_prs/`, every week.
- In backend, Dependabot proposes updates to Python dependencies, Actions, and base images every week, and an audit workflow checks the locked dependencies for known vulnerabilities on every pull request and every week.

## Known gaps

- Secret scanning for non-provider patterns and validity checks is off. OPEN's organization is on GitHub's Free plan, and both need a paid add-on.
- Several assets, including the domain registrar, DNS, hosting, and email, have no second person who can recover them yet ([Account recovery](../../GOVERNANCE.md#account-recovery)).
- A database trigger can't stop the audit log table's owner or a database superuser, who can turn it off ([ADR 0007](https://github.com/openpickleball/backend/blob/main/docs/adr/0007-append-only-audit-log.md)). The app no longer runs as either ([ADR 0087](https://github.com/openpickleball/backend/blob/main/docs/adr/0087-database-users-and-data-store-tls.md)), but the deploy job that runs migrations still uses the owner's credentials, so someone who controls OPEN's hosting could change the log.
- The session can hold signup details, and a two-factor secret while it is being set up, unencrypted ([ADR 0046](https://github.com/openpickleball/backend/blob/main/docs/adr/0046-encrypt-personal-data-fields.md)). A session can last for weeks ([ADR 0047](https://github.com/openpickleball/backend/blob/main/docs/adr/0047-account-security-limits-and-sessions.md)).
- Anyone with admin access to this repository can skip the code owner review or change the rule. GOVERNANCE.md limits when they may skip it, and requires every rule change to be recorded in a public issue ([Reviewing the charter and governance files](../../GOVERNANCE.md#reviewing-the-charter-and-governance-files)).
- A repository with one maintainer has no required second review ([Required review in each repository](../../GOVERNANCE.md#required-review-in-each-repository)).

## Keeping this current

Update this page when a new asset, kind of attacker, or control appears, and review it at least once before any OPEN rating goes live. Changes go through a normal pull request.
