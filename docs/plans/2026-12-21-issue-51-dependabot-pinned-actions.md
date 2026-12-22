# Plan: Add Dependabot for the pinned actions in this repository (issue #51)

Risk tier: Medium. One new configuration file that adds behavior and changes nothing that runs today. Raised from Low because a unit test cannot exercise Dependabot. The weekly schedule belongs to Dependabot, which can only propose pull requests, so this is not treated as a scheduled job of ours.

Approval: Brad approved this plan on 2026-12-21, as option 2 of the [question on the issue](https://github.com/openpickleball/.github/issues/51#issuecomment-7932831823): the actions entry as posted, plus a weekly `uv` entry for `/stale_prs` grouped the same way. The approval includes a dry run with the Dependabot CLI in Docker on a scratch copy, without his GitHub token.

Domain skills: humanizer: invoke (comments in a public file; plain language, no em dashes, no emojis). django, django-ninja-api, django-allauth, django-celery, python-fastapi, react, react-native, expo, frontend-design, dataviz, claude-api, brevo: not applicable because the change is one Dependabot configuration file.

## Facts checked on 2026-12-21

- Nine other repositories have a `dependabot.yml`. All are weekly. backend, rating-spec, brand-assets, and evaluation group actions as `actions-minor-and-patch` with `update-types: [minor, patch]`, so a major update comes in its own pull request. The issue asks for that form.
- GitHub's options reference: for `github-actions`, `/` covers `.github/workflows` and a root `action.yml`, and nothing else. `directories` accepts `*`; `directory` does not. So `/actions/*` covers `actions/pull-request-check/action.yml` and any composite action added later.
- `actions/pull-request-check/action.yml` uses no third-party action today, so that entry finds nothing to update yet.
- Outdated now: `actions/create-github-app-token` v3.4.0 (latest v3.5.0), `astral-sh/setup-uv` v10.4.1 (v10.4.2), `ossf/scorecard-action` v2.5.0 (v2.6.0), and `github/codeql-action` v4.39.3 (v4.39.7).
- Dependabot's pull requests can pass the required checks. `sign-off`: its commits end with `Signed-off-by: dependabot[bot] <support@github.com>`, which passed the same check in rating-spec#11 and brand-assets#7. `check`: `scripts/check_pull_request.py` exempts pull requests opened by `dependabot[bot]`, and a test covers it.
- `stale_prs/` was added on 2026-12-02, after the issue was written. It has third-party Python packages and a `uv.lock`. The issue's reason for skipping Python covers only `scripts/`, which still uses the standard library alone.
- Grouped `uv` pull requests pass the same checks: backend#681 and partner-docs#40 each passed `sign-off` and `pull-request / check`. Here, the `stale-prs` job in `.github/workflows/scripts.yml` also lints and tests `stale_prs/` with the updated `uv.lock`.
- `main` needs a code owner's approval for `.github/workflows/` and `actions/`, so Dependabot's action updates wait for a person.

## Acceptance criteria

1. `.github/dependabot.yml` has one `github-actions` entry, weekly, with minor and patch updates grouped.
2. The entry covers `.github/workflows/` and every composite action under `actions/`.
3. One `uv` entry covers `/stale_prs`, weekly, with minor and patch updates grouped. No Python entry covers `scripts/`.
4. With these settings, Dependabot proposes updates for an outdated pinned action, both in a workflow and in a composite action, and for an outdated package in `stale_prs/`.
5. After merge: Dependabot opens its first update pull request, and the next Scorecard run shows Dependency-Update-Tool 10. Neither can be shown before the merge.

## Files that change

- `.github/dependabot.yml` (new)
- `docs/security/threat-model.md`: one sentence in "Supply chain", because that page asks to be updated when a control is added. Added after review.
- This plan.

## Order of work

1. Create `.github/dependabot.yml`:

   ```yaml
   # SPDX-License-Identifier: Apache-2.0
   # Weekly update pull requests, with minor and patch updates grouped.
   # Major updates come one per pull request.
   version: 2
   updates:
     # The actions this repository uses, pinned to commit SHAs.
     - package-ecosystem: github-actions
       # "/" covers .github/workflows. It does not cover the composite actions.
       directories: ["/", "/actions/*"]
       schedule:
         interval: weekly
       groups:
         actions-minor-and-patch:
           update-types: [minor, patch]

     # The stale pull request tool. scripts/ uses only the standard library.
     - package-ecosystem: uv
       directory: /stale_prs
       schedule:
         interval: weekly
       groups:
         python-minor-and-patch:
           update-types: [minor, patch]
   ```

2. Run the proof below.

## Risks

- A schema mistake makes Dependabot ignore the file silently. The schema check covers this.
- A bad update could reach every repository through the shared workflow. Dependabot only proposes: a code owner approves, and other repositories stay on the release commit they pin.

## Not doing

- Updating the outdated pins by hand. Leaving them lets Dependabot's first pull request prove the setup.
- Any change to repository settings or the changelog (which lists only changes to the shared checks).

## Proof

No test file is added: nothing in this repository runs the configuration.

- Criteria 1 and 3: read the file, and `uvx check-jsonschema --builtin-schema vendor.dependabot .github/dependabot.yml`.
- Criteria 2 and 4, live drive: run the official Dependabot CLI (github.com/dependabot/cli) in Docker with these directories and this group against a scratch copy of the repository. The copy also gets an outdated pin in `actions/pull-request-check/action.yml`. The output must propose updates in both places. Also run it with `/` alone, which must miss the composite action. Then run it for `uv` with `/stale_prs` and its group, which must propose any minor or patch update that is out and change nothing outside `stale_prs/`. In the scratch copy, run the `stale_prs` lint and tests with the proposed files.
- Result on 2026-12-21: one grouped pull request updated three workflow files and the composite action; `/` alone missed the composite action. `uv` proposed a grouped `pyyaml` and `ruff` update in `stale_prs/uv.lock`, and a separate one that widens the `uv_build` range in `stale_prs/pyproject.toml`. `stale_prs` lint and tests passed with each.
- Gate: the commands in `.github/workflows/scripts.yml`.
