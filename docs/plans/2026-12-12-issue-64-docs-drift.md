# Plan: Fix the docs drift found on 2026-12-12 (issue #64)

Risk tier: Low. Wording in four Markdown documents. No code, workflow, or policy changes, and every claim can be checked by reading its source.

Domain skills: humanizer: invoke (public prose; plain language, no em dashes, no emojis). django, django-ninja-api, django-allauth, django-celery, python-fastapi, react, react-native, expo, frontend-design, dataviz, claude-api, brevo: not applicable because the change is Markdown only.

## Facts checked on 2026-12-12

- `openpickleball-engine` 1.0.0 is on PyPI, and the engine changelog says its stability promise is in effect. The backend pins `openpickleball-engine==1.0.0`.
- rating-spec's README: "No official version of the spec exists yet, and no OPEN rating is live."
- The backend's `openapi/openapi.json` has `submit_partner_match`, `submit_partner_matches_bulk`, `get_partner_player_ratings`, `list_partner_player_rating_history`, and `lookup_partner_ratings`. Only approved partner applications can use them. Stats are served to signed-in players, not to partners.
- Organizers can run events, upload results files, correct or void matches, and settle disputes. Confirming starting ratings is not built (backend#50 is open). Match flags are shown to moderators, not organizers.
- app.openpb.org answers 200. It has player profiles, rankings, match history, rating history, and data export. It is a web app that installs on phones: there are no native Android or iOS apps. It has no club pages and no explanation of how each rating was calculated. openpb.org describes it as "built and in testing", and the pilot notice (#63) is still open, so the roadmap must not say it is open to everyone.
- The Privacy Policy (version 14) and Terms of Service (version 4) are at openpb.org/privacy and openpb.org/terms. No data policy for publishing datasets exists: LICENSING.md still says OPEN will not publish player data until one is in place. So the roadmap keeps the data policy as work to do.
- The evaluation README: "not pre-registered ... no result here is confirmatory."
- brand-assets#2 (publish brand guidelines) is open.

## Acceptance criteria

1. ROADMAP.md no longer lists the Results API, ratings API, organizer tools, or the web app as wholly future work. A section near the top lists what is built and says every rating shown is a demonstration rating and no OPEN rating is live.
2. What is not built stays on the roadmap: stats for partner apps, confirming starting ratings, organizers reviewing flagged matches, Android and iOS apps, club pages, and the explanation of each rating.
3. ROADMAP.md lists engine 1.0.0 as published and the first version of the rating spec as still to come.
4. ROADMAP.md says the Privacy Policy and Terms are published, and keeps the data policy as required work.
5. ROADMAP.md says an initial evaluation is published, that none of its results are confirmatory, and that validation results are still required.
6. SECURITY.md no longer says there are no stable releases. It names the engine's stable 1.0.x line and adds no new support commitment.
7. README.md and profile/README.md say the brand guidelines are not published yet.
8. Both repository tables list `partner-docs` and `status`.
9. Nothing else changes. The headings `Now`, `Required before ratings go live`, `Next`, `Later`, `Not planned`, and `Suggest a change` stay. No em dashes or emojis are added. Every added link works.

## Files that change

- `ROADMAP.md`, `SECURITY.md`, `README.md`, `profile/README.md`, and this plan.

## Order of work

1. ROADMAP.md. Insert before `## Now`:

   ```markdown
   ## Built so far

   No OPEN rating is live. Any rating you see in the tools below is a demonstration rating.

   - Reference engine: [version 1.0.0](https://pypi.org/project/openpickleball-engine/) is published
   - Results API for approved platforms, clubs, and tournaments to submit matches
   - Ratings API for approved apps to read demonstration ratings and rating history
   - Organizer tools to run events, upload results, and settle disputes
   - [Web app](https://app.openpb.org), in testing, with player profiles, rankings, match history, and data export
   - [Privacy Policy](https://openpb.org/privacy/) and [Terms of Service](https://openpb.org/terms/)
   ```

   Then change these bullets and leave every other line alone:
   - Now, first bullet: `Publish the first version of the [rating spec](https://github.com/openpickleball/rating-spec)`
   - Required, validation: `Publish validation results: predictive accuracy, calibration, stability, and breakdowns by player group. An [initial evaluation](https://github.com/openpickleball/evaluation) is published, but none of its results are confirmatory`
   - Required, policy: `Publish a data policy covering consent, export, deletion, and de-identification, before any dataset with player data is released`
   - Next, three bullets: `Stats in the partner API, so any app can show OPEN ratings, history, and stats for free`; `Organizer tools to confirm starting ratings and review flagged matches`. The Results API bullet goes, since it is built.
   - Later: `Android and iOS apps`; `Club pages, and a clear explanation of how each rating was calculated`
2. SECURITY.md, Supported versions: `OPEN is in early development. The [rating engine](https://github.com/openpickleball/engine) has a stable release line, 1.0.x. Security fixes are made on each repository's default branch.`
3. README.md and profile/README.md, brand-assets row: `Logos, colors, and typography (brand guidelines are not yet published)`. Add after the `developers` row in both:
   - `| [partner-docs](https://github.com/openpickleball/partner-docs) | The partner docs site at [partner.openpb.org](https://partner.openpb.org) |`
   - `| [status](https://github.com/openpickleball/status) | The public status page at [status.openpb.org](https://status.openpb.org) |`
4. Check the prose with humanizer, then run the gate and the link check.

## Risks

- Riskiest step: the "Built so far" section reading as a launch announcement. The demonstration line comes first, the app is "in testing", and API access is "approved" only.
- Dropping unbuilt work along with the built items. Criterion 2 lists what must stay.
- SECURITY.md promising backports nobody agreed to. The existing default branch sentence stays.

Left out on purpose and reported to the user instead, because issue #64 does not list them: the "pre-registered test" in the evaluation row (withdrawn 2026-12-05), SUPPORT.md saying there are no player accounts, the version table in CONTRIBUTING.md omitting the two repositories, and openpb.org listing built items under Next.

## Proof

- Criteria 1 to 8: read the diff against each criterion and its source above.
- Criterion 9: `git diff --stat origin/main` lists only the five files, a search of the added lines finds no em dash or emoji, and every added URL answers 200.
- No automated test fits a wording change. The gate (the repository's CI commands) shows nothing else broke.
