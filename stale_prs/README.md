# Stale pull requests

Once a day, a workflow in this repository checks the open pull requests in every OPEN repository. When a pull request has had no activity for 30 days, it gets the `stale` label and a friendly comment. If nothing happens in the next 14 days, it gets a closing comment and is closed. The branch is never deleted, and the author can reopen the pull request at any time. Any comment, review, push, or label change keeps a pull request open. If the label is already on, that activity also takes it off.

**It starts in dry-run mode**: it reports what it would do and changes nothing until an owner turns dry run off.

- Workflow: [`.github/workflows/stale-prs.yml`](../.github/workflows/stale-prs.yml)
- Settings: [`stale-config.yml`](../stale-config.yml)
- Code: this folder. The decision rules are in [`src/stale_prs/decide.py`](src/stale_prs/decide.py).

## How it decides

For each open pull request in each repository (skipping archived repositories, forks, and `exclude_repos`):

1. **Leave it alone** if it is a draft, has an exempt label (`pinned`, `security`, `work-in-progress`, `status:blocked`), was opened by Dependabot or Renovate, or is in a milestone. Each of these can be changed in the config.
2. **Find the last activity**: the latest commit, force push, comment, review, label change, reopen, or "ready for review", or the date it was opened if nothing has happened since. Activity by this App doesn't count, and neither does activity by other bots, such as CI or coverage comments. Adding the `stale` label doesn't count either.
3. **Warn** if there's been no activity for `days_until_stale` days. It posts the warning comment, then adds the label.
4. **Close** if the warning was posted at least `days_until_close` days ago and nothing has happened since. It posts the closing comment, then closes the pull request.
5. **Remove the label** if anything has happened since the warning.

Running it twice in a row is safe. Each comment carries a hidden marker (`<!-- stale-prs:warn -->` or `<!-- stale-prs:close -->`), and the comment goes out before the label or the close. If a run stops partway, the next run sees the marker and finishes the job without commenting again. If someone adds `stale` by hand, the next run posts the warning, and the 14 days count from that comment.

Commit dates come from git, so pushing commits that were made weeks ago doesn't count as new activity. A force push does.

## Set up the GitHub App

An organization owner does this once.

1. Go to **Organization settings → Developer settings → GitHub Apps → New GitHub App**.
2. Fill in:
   - **GitHub App name**: for example `open-stale-prs`. Its comments will appear as `open-stale-prs[bot]`.
   - **Homepage URL**: `https://github.com/openpickleball/.github`
   - **Webhook**: clear **Active**. The App doesn't receive events.
   - **Repository permissions**, the minimum it needs:

     | Permission | Access | Why |
     | --- | --- | --- |
     | Pull requests | Read and write | Read pull requests and close them |
     | Issues | Read and write | Comments and labels on pull requests go through the issues API |
     | Metadata | Read-only | Required by GitHub. It lists the repositories |

     Leave every other permission, including all organization and account permissions, at **No access**.
   - **Where can this GitHub App be installed?**: **Only on this account**.
3. Click **Create GitHub App**. Note the **App ID** at the top of the page.
4. Under **Private keys**, click **Generate a private key**. A `.pem` file downloads.
5. Click **Install App** in the sidebar, then **Install** next to `openpickleball`. Choose **All repositories** so new repositories are covered automatically. You can also pick repositories one by one: the App only sees the repositories it is installed on.

## Add the secrets

In this repository, go to **Settings → Secrets and variables → Actions → New repository secret** and add:

| Secret | Value |
| --- | --- |
| `STALE_APP_ID` | The App ID from step 3 |
| `STALE_APP_PRIVATE_KEY` | The whole contents of the `.pem` file, including the `BEGIN` and `END` lines |

Then delete the downloaded `.pem` file. If the key is ever exposed, generate a new one on the App's page and delete the old one.

The workflow uses `actions/create-github-app-token` to turn these into a short-lived token, limited to the three permissions above. The workflow's own `GITHUB_TOKEN` is read-only.

## Configuration

Everything is in [`stale-config.yml`](../stale-config.yml) at the root of this repository. An unknown key or a bad value stops the run with an error that names it.

### Run settings

These apply to the whole run and can't be set per repository.

| Option | Default | What it does |
| --- | --- | --- |
| `org` | (required) | The organization to scan |
| `dry_run` | `true` | Log every action it would take and change nothing |
| `max_actions_per_run` | `25` | Safety limit: at most this many pull requests are warned, closed, or un-staled in one run. The rest are listed as deferred and handled on later runs. Dry runs count the same way, so a dry run shows what a live run would do |
| `exclude_repos` | `[]` | Repository names never scanned |

### Pull request settings

Set these at the top level for every repository, or under `repos.<name>` to override them for one repository.

| Option | Default | What it does |
| --- | --- | --- |
| `days_until_stale` | `30` | Days without activity before the warning |
| `days_until_close` | `14` | Days after the warning before closing |
| `stale_label` | `stale` | The label to add and remove |
| `exempt_labels` | `pinned`, `security`, `work-in-progress`, `status:blocked` | A pull request with any of these is never touched. Matching ignores case |
| `skip_drafts` | `true` | Never touch draft pull requests |
| `skip_milestones` | `true` | Never touch pull requests in a milestone |
| `exempt_authors` | `dependabot`, `renovate` | Never touch pull requests opened by these accounts. Set to `[]` to include them |
| `ignore_bot_activity` | `true` | Activity by bot accounts doesn't keep a pull request open. This App's own activity never does |
| `ignored_actors` | `[]` | More accounts whose activity doesn't count |
| `warning_comment` | (see file) | The warning comment |
| `close_comment` | (see file) | The closing comment |

Comments can use these placeholders: `{author}` (login, without `@`), `{days_until_stale}`, `{days_until_close}`, `{close_date}` (the earliest close date, `YYYY-MM-DD`), `{stale_label}`, `{org}`, `{repo}`, `{number}`. Write `{{` and `}}` for literal braces. An unknown placeholder is an error.

A per-repository override:

```yaml
repos:
  backend:
    days_until_stale: 60
    exempt_labels: [pinned, security, work-in-progress, status:blocked, needs-decision]
```

An override replaces a list rather than adding to it, so repeat the default labels you want to keep.

## Test with a dry run

**In Actions.** Go to **Actions → Stale pull requests → Run workflow**, leave **Dry run** at `true`, and optionally name one repository. The run's summary page shows a table, grouped by repository, of each pull request it would warn, close, or un-stale, and why.

**Locally.** With [uv](https://docs.astral.sh/uv/) and your own `gh` login, which only needs read access for a dry run:

```sh
cd stale_prs && GITHUB_TOKEN=$(gh auth token) uv run python -m stale_prs --config ../stale-config.yml --repo backend --dry-run -v
```

`-v` also prints the decision for each pull request that needs no action. Don't run `--live` with a personal token: the comments would come from your account, and the App's activity filter wouldn't recognize them.

**Tests.** No test calls GitHub:

```sh
cd stale_prs && uv run pytest && uv run ruff check . && uv run ruff format --check .
```

## Switch to live mode

1. Run a dry run across all repositories, as above, and read the summary. Make sure every pull request it would warn or close should be warned or closed.
2. Optional: run once for real on one repository: **Run workflow**, set **Dry run** to `false`, and name the repository.
3. In a pull request, set `dry_run: false` in `stale-config.yml`. Once it merges, the daily run (14:23 UTC) makes changes.

To pause it, set `dry_run: true` again, or disable the workflow under **Actions → Stale pull requests → ⋯ → Disable workflow**. Choosing `true` or `false` when you start a run by hand overrides the config for that run only.
