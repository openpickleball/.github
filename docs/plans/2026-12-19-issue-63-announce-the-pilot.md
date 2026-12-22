# Plan: Announce the pilot run by the interim steward (issue #63)

Risk tier: Medium. Markdown only, but it makes public promises about real people's data, so the owner approves the wording before it is committed.

Domain skills: humanizer: invoke (public prose; plain language, no em dashes, no emojis). django, django-ninja-api, django-allauth, django-celery, python-fastapi, react, react-native, expo, frontend-design, dataviz, claude-api, brevo: not applicable because the change is Markdown only.

## Owner's decisions (2026-12-19)

1. Matches are permanent from the day the pilot opens. Anything recorded before that may be reset, and the production database is recreated once just before the pilot opens.
2. Player sign-ups stay open during the comment period. Leagues and partner platforms start only after it ends and the outcome is recorded on issue #63.
3. The notice states now that OPEN has no legal entity, that its policies had no legal review, and that control passes to the board. A frontend issue tracks adding this to the Privacy Policy and Terms.
4. Commits, pushes, and pull requests are allowed on `issue-63-*` branches only.
5. After review, the owner approved nine wording changes to the notice: the opening date and where it is posted, a definite reset, emailed comments summarized without names, what stays after deletion, confirmed matches only, what leagues need first, the handover wording, the roadmap link, and "league or app".
6. Later review rounds told leagues and partners to wait for the opening before they set anything up, which follows from decisions 1 and 2, and made the trial period sentence match the partner docs. The owner had not seen these two changes when they were committed, so the pull request asks for a check.

## Facts checked on 2026-12-19

- Privacy Policy version 22 and Terms version 6 are live on openpb.org. Both say the interim steward runs OPEN until the board is seated. They cover export, deletion, what stays in the Ledger, and using de-identified matches to improve the engine.
- Export: Settings, then Copy of your data. Deletion: Settings, then Delete your account, or email info@openpb.org. After deletion the matches stay, under "Private player" to other players.
- The de-identified copies include matches of players aged 13 to 17 and of deleted accounts. There is no opt-out yet. No copy has been made yet.
- Sign-ups at app.openpb.org are open. There are no real players and no partner apps yet (openpickleball/backend#67, 2026-12-19). Production holds made-up test data.
- openpb.org says matches "may be reset before launch". That agrees with decision 1. It does not say that accounts would be reset too.
- Organizers are verified by a moderator. Partner applications are approved as partner.openpb.org/getting-approved/ describes.
- `GOVERNANCE.md` already says control of services and accounts passes to the board, and that the steward can't declare a rating official.

## Acceptance criteria

1. `PILOT.md` is in this repository, linked from `README.md`, and says in plain language each thing issue #63 lists: who runs the pilot and who holds the data; every rating is a demonstration rating, until when; de-identified matches tune the engine; no money, legal entity, or lawyer, and no legal review; matches are permanent and the first official replay counts them; how a player leaves; how leagues and partners join, and that the pilot stays small; what changes when the board is seated.
2. It says when the pilot opens, what may be reset before then, and that comments stay open for 30 days from the announcement.
3. It contains a short sign-up note for leagues and partners that repeats the demonstration label and the permanence of matches.
4. Every statement agrees with the Privacy Policy, the Terms, `GOVERNANCE.md`, and decisions 1 to 3.
5. `GOVERNANCE.md`, "Current status: founding phase", links to the notice and changes no rule. This is a separate pull request.
6. No em dashes or emojis, and every added link works once the notice is merged.

## Files that change

Branch `issue-63-announce-the-pilot`: `PILOT.md` (new), `README.md`, this plan.

Branch `issue-63-governance-link`: `GOVERNANCE.md` only.

## Order of work

1. Create `PILOT.md` with exactly this text:

   ```markdown
   # The OPEN pilot

   OPEN plans to run a small pilot: a few real leagues and partner platforms will send in real match results before OPEN's governing board is seated. This notice explains what that means for your data, so that you can comment before it starts.

   **The short version:**

   - Every rating in the pilot is a demonstration rating, not an official OPEN rating.
   - Matches recorded in the pilot are permanent. They stay even if you delete your account.
   - OPEN is run by volunteers. It has no money, no legal entity, and no lawyer.

   ## When it starts

   Comments are open for 30 days from the day this notice is announced in [GitHub Discussions](https://github.com/openpickleball/.github/discussions/categories/announcements). The announcement gives the closing date. Reply there, or email info@openpb.org if you would rather not comment in public. Please keep real player names, contact details, and match histories out of public posts.

   After that, the steward records what people said and what changed on [issue #63](https://github.com/openpickleball/.github/issues/63). Comments sent by email are summarized without names. The pilot opens only after that, and no league or partner platform sends in real matches before it does.

   We will post the opening date in the same Announcements category and on issue #63. Until then, nothing you record is permanent.

   You can already sign up at [app.openpb.org](https://app.openpb.org). OPEN will erase everything recorded before the pilot opens, accounts included, so you will need to sign up again.

   ## Who runs it and who holds the data

   The founder runs the pilot as OPEN's [interim steward](https://github.com/openpickleball/.github/blob/main/GOVERNANCE.md#current-status-founding-phase). OPEN is not a company or a registered nonprofit, so no organization stands behind it yet. The steward controls the accounts where the data is kept. Other companies, such as the one that hosts the servers, handle data for OPEN. The [Privacy Policy](https://openpb.org/privacy/) names them and says who can see what.

   Volunteers wrote the Privacy Policy and the [Terms of Service](https://openpb.org/terms/). No lawyer has reviewed them.

   ## Ratings are demonstrations

   Every rating you see in the pilot is a demonstration rating. It may be wrong, and it may change a lot. Please don't use one to decide who can enter an event.

   Ratings stay demonstrations at least until the rating engine has been tuned on enough real matches and the governing board has approved official ratings. The [roadmap](https://github.com/openpickleball/.github/blob/main/ROADMAP.md#required-before-ratings-go-live) lists what else has to be finished first. The steward can't declare a rating official.

   ## How matches are used

   Pilot matches are used to calculate the demonstration ratings and to test and improve the rating engine. Volunteers approved by OPEN do that work on copies with names, OPEN Codes, places, events, and clubs taken out, and with the dates moved. Someone who knows a match well might still recognize it, so OPEN treats each copy as personal data and never publishes it.

   These copies include matches of players aged 13 to 17 and of players who have deleted their accounts. You can't opt out yet. The Privacy Policy has the details under "Improving the rating engine".

   ## Matches are permanent

   Once the pilot opens, matches stay in OPEN's record for good. A wrong match can be disputed, corrected, or voided, but the record of it stays. When the board approves official ratings, OPEN will calculate them from the whole record, so your confirmed pilot matches will count.

   ## If you want to leave

   You can do both of these in the app at any time, under Settings:

   - **Copy of your data** gives you a file with your profile, matches, and ratings.
   - **Delete your account** removes your name, email address, and other personal details. Your matches, your ratings and their history, and your OPEN Code stay, because other players' ratings depend on them. Other players see "Private player" in place of your name. The Privacy Policy lists everything that goes and stays, under "Deleting your account".

   You can also email info@openpb.org and ask us to delete your account.

   ## How leagues and partners join

   The pilot stays small on purpose. We will start with a few leagues and partner platforms, and OPEN's moderators approve each one.

   If you are interested, email info@openpb.org now, but wait until the pilot opens to create an organizer, register an app, or ask players to sign up. Anything set up earlier will be erased.

   - **Leagues, clubs, and tournaments:** email info@openpb.org. You create an organizer in the app, turn on two-factor sign-in, and ask for the organizer to be verified. Then you can upload results. Every player in them needs their own OPEN account first. A new organizer starts with a trial period, when a match counts only after a player on each team confirms it or a moderator releases it.
   - **Apps and league platforms:** follow [Getting approved](https://partner.openpb.org/getting-approved/) in the partner docs.

   Joining is free.

   ### Sign-up note for leagues and partners

   Read this before you join, and share it with your players:

   > Our league or app is part of the OPEN pilot. OPEN is a free, open-source pickleball rating project run by volunteers.
   >
   > - Ratings in the pilot are demonstration ratings. They are not official OPEN ratings and shouldn't decide who can enter an event.
   > - Match results sent to OPEN are permanent. They stay in OPEN's record even if you delete your account, and confirmed matches will count when official ratings start.
   > - OPEN also uses match results, with names taken out, to improve its rating engine.
   > - You need your own OPEN account for your matches to be recorded, and you must be 13 or older to have one. You can get a copy of your data or delete your account at any time.
   >
   > Read the full notice: https://github.com/openpickleball/.github/blob/main/PILOT.md

   ## When the board is seated

   The steward must seat the first board before any OPEN rating goes live, and no later than December 31, 2027. Control of OPEN's services and accounts, and the data in them, then passes to the board or a legal entity it controls. [GOVERNANCE.md](https://github.com/openpickleball/.github/blob/main/GOVERNANCE.md#current-status-founding-phase) has the full list. The board decides when ratings become official.
   ```

2. `README.md`, "Shared community files" table, after the Governance row: `| [Pilot notice](PILOT.md) | What the pilot means for players, leagues, and partners before the board is seated |`
3. Check the prose with humanizer, then run the gate and the link check.
4. On `issue-63-governance-link`, cut from `origin/main`: in `GOVERNANCE.md`, after the paragraph "The steward must seat the first board before any OPEN rating goes live, ...", add: `Before then, the steward plans to run a small pilot in which every rating is a demonstration rating. The [pilot notice](https://github.com/openpickleball/.github/blob/main/PILOT.md) explains it.`

## After merge, each with the owner's approval

- Post the notice in Announcements with the closing date. That starts the 30 days.
- Before the announcement, correct the status page, which says "OPEN is in a pilot".
- Open the frontend issue: policy wording (decision 3), and openpb.org saying that accounts are reset too and that organizers can upload results today.
- Open a backend issue to recreate the production database just before the pilot opens.
- Comment on #63 with the policy check, saying there was no legal review.
- When the pilot opens, post the opening date in Announcements and on #63.
- #63 stays open until the outcome is recorded and the opening date is posted.

## Risks

- Riskiest step: a promise OPEN can't keep. "Permanent" starts only when the pilot opens, and the database must really be recreated before that. backend#68, which held that task, is closed, so a backend issue must track it.
- The notice going stale against the Privacy Policy. It states only the main points and links for the rest.
- The GOVERNANCE.md wording reading as a new power. It describes a plan and repeats the existing limit. That pull request follows the 14-day rule and needs the backup owner's approval.

Left out on purpose: `SUPPORT.md` still says there are no player accounts, the threat model is #66, and the notice sets no number of leagues.

## Proof

- Criteria 1 to 5: read each statement against its source above.
- Criterion 6: search the added lines for em dashes and emojis, and request every added URL. The PILOT.md links answer only after the merge.
- No automated test fits a wording change. The gate (the commands in `.github/workflows/scripts.yml`) shows nothing else broke. There is no app to drive, so the live check is rendering the files with GitHub's Markdown API.
