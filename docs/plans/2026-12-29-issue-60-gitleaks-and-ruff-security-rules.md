# Plan: Add a shared gitleaks scan and ruff's security rules (issue #60)

Risk tier: High. It adds a security control, and other repositories will call the new workflow.

Approval: Brad approved this plan on 2026-12-29.

Domain skills: humanizer: invoke (comments and docs in a public repository). django, django-ninja-api, django-allauth, django-celery, python-fastapi, react, react-native, expo, frontend-design, dataviz, claude-api, brevo: not applicable, because the change is shell scripts, GitHub Actions files, ruff settings, and docs.

## Decisions (Brad, 2026-12-29)

- **License.** The scan scripts are ported here under Apache-2.0. Brad wrote the engine and backend copies, which stay AGPL-3.0, and licenses this copy.
- **One reusable workflow**, called by other repositories at a pinned release, like `pull-request.yml`. No copy in each repository.
- **Ruff runs only the `S` rules** in `scripts/`. No other rules and no reformatting. `stale_prs/` adds `S` to the rules it has.
- **Git.** This run may commit and push on `issue-60-*` branches and open a pull request. It never pushes to `main` and never merges.

## Scope

This pull request covers this repository only, so it says `Part of #60` and the issue stays open. `developers` needs its own pull request, after this one merges and v1.1.0 is released, because it pins the workflow to the release commit. That one also adds ruff's `S` rules for `scripts/` there.

## Facts measured on 2026-12-29

- gitleaks 8.30.1 is the latest release. Its scan finds no leaks on `main` here (96 commits) or in `developers` (54 commits), so no `.gitleaksignore` is needed.
- The engine and backend versions of `scan_secrets.sh` differ only in comments. The backend's `check_scan_secrets.sh` has one more case (q, a key added in a merge with no conflict). All 17 cases pass with gitleaks 8.30.1, in about 14 seconds. Case r, added here in review, makes 18.
- `uv run --project stale_prs --frozen --only-group dev ruff check scripts` works from the repository root. It uses the ruff that `stale_prs/uv.lock` pins by hash and Dependabot updates, and it does not install the `stale_prs` package.
- With `S` on and `S101` ignored in tests, `scripts/` has five findings: `S603` and `S607` in `run_gh` in both `response_report.py` and `sync_labels.py`, and `S603` in `_run` in `test_check_pull_request.py`. `stale_prs/` has only `S101`, all in `tests/`.
- `$/actions/...` in a reusable workflow already works from other repositories: seven call `pull-request.yml` that way.

## Acceptance criteria

1. `gitleaks` runs on every pull request and every push to `main` here. It scans the full history with a binary pinned by version and SHA-256.
2. The job checks the scan itself before the real scan, and fails when the scan finds a key or cannot read the whole history.
3. Another repository can call the same workflow at a pinned release. It then scans the caller's history with the scripts from that release, not with files from the caller.
4. `ruff check` with the `S` rules passes on `scripts/` and `stale_prs/` and runs in CI. `S101` is ignored only in tests, and every `noqa` gives a reason.
5. The existing tests in `scripts/` and `stale_prs/` still pass, and the scripts behave as before.
6. The docs that list this repository's checks, shared workflows, and security controls include the new ones, and `CHANGELOG.md` has a 1.1.0 entry.

## Files that change

- `scripts/scan_secrets.sh` (new)
- `scripts/check_scan_secrets.sh` (new)
- `scripts/test_secret_scan.py` (new)
- `actions/secret-scan/action.yml` (new)
- `.github/workflows/secrets.yml` (new)
- `scripts/ruff.toml` (new)
- `scripts/response_report.py`, `scripts/sync_labels.py`, `scripts/test_check_pull_request.py`: `noqa` comments only
- `stale_prs/pyproject.toml`: the `S` rules
- `.github/workflows/scripts.yml`: a `lint` job, the new test file, and the header
- `CHANGELOG.md`, `CONTRIBUTING.md`, `README.md`, `docs/security/threat-model.md`
- This plan

## Order of work

1. **Scan scripts.** Port both files from the engine's `main`.
   - Add `# SPDX-License-Identifier: Apache-2.0` as the second line, and say which repository the script was ported from.
   - From the backend's version, add case q and the comment about a merge that moves a file out of a skipped path.
   - Do not change what the scan does, with one exception found in review: it also checks that gitleaks' `git log` finished (see Risks), and the self-check gets a case for that (r). Fix comments that name engine-only things.
   - Mode 755, like the other scripts.
2. **Composite action** `actions/secret-scan/action.yml`, in the form of `actions/pull-request-check/action.yml`. Three bash steps, each with `set -euo pipefail`:
   - Install gitleaks 8.30.1 for linux x64 into `$RUNNER_TEMP`, with the engine's `curl` flags and SHA-256 (`551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb`), checked before unpacking. Keep the engine's comment on how to upgrade.
   - `bash "$GITHUB_ACTION_PATH/../../scripts/check_scan_secrets.sh" "$RUNNER_TEMP/gitleaks"`
   - `bash "$GITHUB_ACTION_PATH/../../scripts/scan_secrets.sh" "$RUNNER_TEMP/gitleaks" HEAD`, between `::stop-commands::<token>` and `::<token>::` (see Risks). `scripts/test_secret_scan.py` tests this step, and `scripts.yml` runs it.
3. **Workflow** `.github/workflows/secrets.yml`.
   - Triggers: `workflow_call`, `pull_request`, `push` to `main`, and `workflow_dispatch`. No paths filter. `permissions: contents: read`.
   - One job, `gitleaks`, named `gitleaks`, with a 10 minute timeout: `actions/checkout` at the pin the other workflows use, with `fetch-depth: 0` and `persist-credentials: false`, then `uses: $/actions/secret-scan`.
   - The header shows how to call it, names the status check a caller gets (`secrets / gitleaks` for a job called `secrets`), says a real secret must be rotated, and points to the limits listed in `scan_secrets.sh`.
4. **Ruff.** `scripts/ruff.toml` with an SPDX line, `target-version = "py312"`, `select = ["S"]`, and `S101` ignored for `test_*.py`.
   - Commit it red first: the lint command fails with the five findings. Then mark each one on its own line with `# noqa: S603` or `# noqa: S607` and a reason. The commands are lists with no shell, and `gh` comes from the owner's `PATH` on purpose.
   - In `stale_prs/pyproject.toml`, add `S` to `select` and ignore `S101` for `tests/**`.
   - In `scripts.yml`, add a `lint` job (checkout and `setup-uv` at the pins already used there) that runs the command from the facts above. Mention it in the header. The `stale-prs` job already runs ruff.
5. **Docs.**
   - `CHANGELOG.md`: name the new workflow and action in the opening paragraph. Add 1.1.0 (the reusable `secrets` workflow; nothing changes for repositories that don't call it), reset Unreleased, and update the links at the bottom. The date is the planned release date; correct it if the release slips.
   - `CONTRIBUTING.md`: in "Releases and versioning", the `.github` row and "Pinning the shared checks" cover both workflows.
   - `README.md`: the workflows, actions, and scripts bullets.
   - `docs/security/threat-model.md`: in "Supply chain", say this repository scans its full history with gitleaks on every pull request. Claim nothing about `developers` yet.

## Risks

- **A scan that passes without scanning** is the worst failure. The self-check covers it on every run, and the live drive tries it by hand. gitleaks reports no error when its `git log` is killed silently, so the scan runs git through a wrapper that records the exit status, and fails unless `git log` ran once and exited 0. The engine and backend copies still have this gap.
- **A caller's files changing the scan.** The scripts come from the pinned release, and repository configs and inline allow comments are ignored. A caller's `.gitleaksignore` does count, and its entries are printed in the log. In this repository a pull request can edit the scan itself; code owner review covers that.
- **Text in the log that the runner obeys.** The scan prints `.gitleaksignore` entries, file names, and matched lines, which a pull request controls. A workflow command in one, such as `##[add-mask]`, could hide a skipped finding from the log, so the scan step turns commands off with a random token while the scan runs.
- **A failed download of gitleaks** fails the job. That is the safe direction, and a rerun fixes it.
- **Riskiest step:** the action, since a wrong path or working directory would scan the wrong repository. The live drive runs it against a separate repository.

## Not doing

- Making `gitleaks` or `lint` a required check. That is a ruleset change for Brad after the merge.
- Moving the engine and backend to the shared workflow.
- Other ruff rules or formatting in `scripts/`, and the `S` findings in the tests in `developers`.
- Cutting the release.

## Proof

- Criteria 1 and 3: the pull request's own `gitleaks` run, and a live drive that runs the action's three steps with `GITHUB_ACTION_PATH` and `RUNNER_TEMP` set, once here and once from a throwaway repository that holds a made-up key and its own altered `scripts/scan_secrets.sh`. The second must fail on the key. The first real call from another repository comes with the `developers` pull request.
- Criterion 2: `check_scan_secrets.sh` passes all 18 cases. As a check on the check, remove `--remerge-diff` then the error pattern, and then the `git log` status check from a scratch copy of the scan: the self-check must fail each time. A wrong SHA-256 must stop the install step.
- Criterion 4: the lint command fails with five findings before the `noqa` comments and passes after. `ruff check .` passes in `stale_prs/`.
- Criterion 5: the gate below, and a diff of the three Python files that shows only comments.
- Criterion 6: read each doc against the files.

Gate, from the repository root:

```sh
python3 -I scripts/test_check_pull_request.py
python3 -I scripts/test_sync_labels.py
python3 -I scripts/test_response_report.py
python3 -I scripts/test_secret_scan.py
uv run --project stale_prs --frozen --only-group dev ruff check scripts
(cd stale_prs && uv run --frozen ruff check . && uv run --frozen ruff format --check . && uv run --frozen pytest -q)
bash scripts/check_scan_secrets.sh <gitleaks>
bash scripts/scan_secrets.sh <gitleaks> HEAD
uvx check-jsonschema --builtin-schema vendor.github-workflows .github/workflows/secrets.yml .github/workflows/scripts.yml
uvx check-jsonschema --builtin-schema vendor.github-actions actions/secret-scan/action.yml
```
