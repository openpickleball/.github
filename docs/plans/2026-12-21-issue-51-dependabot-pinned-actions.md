# Plan: Add Dependabot for the pinned actions in this repository (issue #51)

Risk tier: Medium. One new configuration file that adds behavior and changes nothing that runs today. Raised from Low because a unit test cannot exercise Dependabot. The weekly schedule belongs to Dependabot, which can only propose pull requests, so this is not treated as a scheduled job of ours. The issue itself fixes the design (ecosystem, schedule, grouping, directories, no Python), so this plan adds only the exact text.

Domain skills: humanizer: invoke (comments in a public file; plain language, no em dashes, no emojis). django, django-ninja-api, django-allauth, django-celery, python-fastapi, react, react-native, expo, frontend-design, dataviz, claude-api, brevo: not applicable because the change is one Dependabot configuration file.

## Facts checked on 2026-12-21

- Nine other repositories have a `dependabot.yml`. All are weekly. backend, rating-spec, brand-assets, and evaluation group actions as `actions-minor-and-patch` with `update-types: [minor, patch]`, so a major update comes in its own pull request. The issue asks for that form.
- GitHub's options reference: for `github-actions`, `/` covers `.github/workflows` and a root `action.yml`, and nothing else. `directories` accepts `*`; `directory` does not. So `/actions/*` covers `actions/pull-request-check/action.yml` and any composite action added later.
- `actions/pull-request-check/action.yml` uses no third-party action today, so that entry finds nothing to update yet.
- Outdated now: `actions/create-github-app-token` v3.4.0 (latest v3.5.0), `astral-sh/setup-uv` v10.4.1 (v10.4.2), and `ossf/scorecard-action` v2.5.0 (v2.6.0).
- Dependabot's pull requests can pass the required checks. `sign-off`: its commits end with `Signed-off-by: dependabot[bot] <support@github.com>`, which passed the same check in rating-spec#11 and brand-assets#7. `check`: `scripts/check_pull_request.py` exempts pull requests opened by `dependabot[bot]`, and a test covers it.
- `main` needs a code owner's approval for `.github/workflows/` and `actions/`, so Dependabot's pull requests wait for a person.

## Acceptance criteria

1. `.github/dependabot.yml` has one `github-actions` entry, weekly, with minor and patch updates grouped.
2. The entry covers `.github/workflows/` and every composite action under `actions/`.
3. No Python ecosystem is configured.
4. Dependabot reads the file's settings and proposes an update for an outdated pinned action, both in a workflow and in a composite action.
5. After merge: Dependabot opens its first update pull request, and the next Scorecard run shows Dependency-Update-Tool 10. Neither can be shown before the merge.

## Files that change

- `.github/dependabot.yml` (new)
- This plan.

## Order of work

1. Create `.github/dependabot.yml`:

   ```yaml
   # SPDX-License-Identifier: Apache-2.0
   # Weekly update pull requests for the actions this repository uses, which
   # are pinned to commit SHAs. Minor and patch updates come grouped. Major
   # updates come one per pull request.
   version: 2
   updates:
     - package-ecosystem: github-actions
       # "/" covers .github/workflows. It does not cover the composite actions.
       directories: ["/", "/actions/*"]
       schedule:
         interval: weekly
       groups:
         actions-minor-and-patch:
           update-types: [minor, patch]
   ```

2. Run the proof below.

## Risks

- A schema mistake makes Dependabot ignore the file silently. The schema check covers this.
- A bad update could reach every repository through the shared workflow. Dependabot only proposes: a code owner approves, and other repositories stay on the release commit they pin.

## Not doing

- Updating the outdated pins by hand. Leaving them lets Dependabot's first pull request prove the setup.
- A `uv` entry for `stale_prs/`, which has third-party dependencies and was added after the issue was written. The issue says to skip Python, so the pull request reports this instead.
- Any change to repository settings or the changelog (which lists only changes to the shared checks).

## Proof

No test file is added: nothing in this repository runs the configuration.

- Criteria 1 and 3: read the file, and `uvx check-jsonschema --builtin-schema vendor.dependabot .github/dependabot.yml`.
- Criteria 2 and 4, live drive: run the official Dependabot CLI (github.com/dependabot/cli) in Docker with these directories and this group against a scratch copy of the repository. The copy also gets an outdated pin in `actions/pull-request-check/action.yml`. The output must propose updates in both places. Also run it with `/` alone, which must miss the composite action.
- Gate: the commands in `.github/workflows/scripts.yml`.
