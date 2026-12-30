# openpickleball/.github

[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/openpickleball/.github/badge)](https://scorecard.dev/viewer/?uri=github.com/openpickleball/.github)

This repository holds the organization profile and shared community files for OPEN, the Open Pickleball Evaluation Network. To learn about the project itself, see the [organization page](https://github.com/openpickleball).

## Where the work lives

| Repository | What it holds |
| --- | --- |
| [rating-spec](https://github.com/openpickleball/rating-spec) | The official, versioned rating spec and its RFC process |
| [engine](https://github.com/openpickleball/engine) | The reference rating engine |
| [backend](https://github.com/openpickleball/backend) | Backend services and APIs |
| [frontend](https://github.com/openpickleball/frontend) | The public app |
| [developers](https://github.com/openpickleball/developers) | The developer site at [dev.openpb.org](https://dev.openpb.org) |
| [partner-docs](https://github.com/openpickleball/partner-docs) | The partner docs site at [partner.openpb.org](https://partner.openpb.org) |
| [status](https://github.com/openpickleball/status) | The public status page at [status.openpb.org](https://status.openpb.org) |
| [evaluation](https://github.com/openpickleball/evaluation) | The published evaluation of the reference engine: methodology, results, and the pre-registered test |
| [brand-assets](https://github.com/openpickleball/brand-assets) | Logos, colors, typography, and the [brand guidelines](https://github.com/openpickleball/brand-assets/blob/main/GUIDELINES.md) |

## Shared community files

GitHub uses the community files here as defaults for any repository in the organization that doesn't have its own copy. A repository's `LICENSE` is not inherited, so each repository needs its own.

| Document | Purpose |
| --- | --- |
| [Organization profile](profile/README.md) | What OPEN is and how it works |
| [Mission charter](CHARTER.md) | The terms OPEN is built on |
| [Governance](GOVERNANCE.md) | How decisions are made |
| [Pilot notice](PILOT.md) | What the pilot means for players, leagues, and partners before the board is seated |
| [Roadmap](ROADMAP.md) | Priorities across the project |
| [Contributing guide](CONTRIBUTING.md) | How to take part |
| [Code of Conduct](CODE_OF_CONDUCT.md) | How we treat each other |
| [Security policy](SECURITY.md) | How to report a security problem |
| [Support](SUPPORT.md) | Where to get help |
| [Licensing](LICENSING.md) | How each part of OPEN is licensed |

The issue forms and pull request template in [`.github`](.github) are shared the same way. Blank issues are turned off, so every new issue starts from one of four forms: bug report, feature or project idea, player, club, or platform feedback, or rating spec change.

## What else is here

- [`CONTRIBUTORS.md`](CONTRIBUTORS.md): everyone who has helped build OPEN, in any repository, with code or without.
- [`FUNDING.yml`](FUNDING.yml): the sponsor link GitHub shows on OPEN's repositories. It points to [openpb.org](https://www.openpb.org) until OPEN has a fiscal host and can take donations (see [Funds](GOVERNANCE.md#funds)).
- [`.github/workflows`](.github/workflows): this repository's own checks (DCO sign-off, OpenSSF Scorecard, and the script tests and lint), a monthly reminder issue for the membership review in [GOVERNANCE.md](GOVERNANCE.md), the reusable `pull-request.yml` workflow every OPEN repository calls to check commit messages and pull request descriptions, and the reusable `secrets.yml` workflow, which scans a repository's full git history for secrets and also runs here. The header of each reusable workflow shows how to call it.
- [`actions/pull-request-check`](actions/pull-request-check) and [`actions/secret-scan`](actions/secret-scan): the steps those two workflows run.
- [`.pre-commit-hooks.yaml`](.pre-commit-hooks.yaml): the `commit-message` hook, which runs the same commit message rules locally.
- [`docs/security`](docs/security): the [incident response plan](docs/security/incident-response.md), which says what OPEN does when something goes wrong with security, and the [threat model](docs/security/threat-model.md), which lists what OPEN protects, the threats it expects, and the controls and gaps today.
- [`labels.toml`](labels.toml): the labels every OPEN repository shares. The contributing guide explains how to change them.
- [`stale_prs`](stale_prs/README.md) and [`stale-config.yml`](stale-config.yml): the daily stale pull request workflow. It warns about pull requests with no activity for 30 days in any OPEN repository, then closes them 14 days later. Its README explains the GitHub App it runs as and every setting.
- [`scripts`](scripts): `membership-review.sh`, which an organization owner runs locally for that review (it only reports and never changes membership); `check_pull_request.py`, the commit message and description rules; `scan_secrets.sh`, the gitleaks scan the `secrets.yml` workflow runs, and `check_scan_secrets.sh`, which checks that scan on throwaway repositories; `response_report.py`, which an organization owner runs locally to report last month's pull request response times and new contributors (it changes nothing); and `sync_labels.py`, which an organization owner runs locally to bring every repository's labels in line with `labels.toml` (it only prints a plan unless given `--apply`). Each Python script has its tests next to it, and `test_secret_scan.py` tests the scan step of the `secret-scan` action.

## License

The documentation here is licensed under CC BY 4.0 ([`LICENSE`](LICENSE)), and the code in `scripts`, `stale_prs`, `actions`, and the workflows, plus `labels.toml` and `stale-config.yml`, under Apache-2.0 ([`LICENSE-APACHE`](LICENSE-APACHE)). The Code of Conduct is adapted from the Contributor Covenant and licensed under CC BY-SA 4.0. See [LICENSING.md](LICENSING.md) for details.
