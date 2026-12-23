# Plan: Raise the bar for joining the GitHub organization (issue #49)

Risk tier: High. The rule decides who gets triage access, and the change edits the text of a scheduled workflow.

Domain skills: humanizer: invoke (public prose; plain language, no em dashes, no emojis). django, django-ninja-api, django-allauth, django-celery, python-fastapi, react, react-native, expo, frontend-design, dataviz, claude-api, brevo: not applicable because the change is Markdown, a workflow's message text, and a shell script.

## Decisions

Posted as a plan on [issue #49](https://github.com/openpickleball/.github/issues/49#issuecomment-7932947289). Brad approved it on 2026-12-21, including:

- People who already joined keep their membership.
- Earlier contributions count when someone returns.
- People are asked before they are nominated.
- Nobody's two-factor status is discussed in public.
- During the founding phase, the steward can be the second approval on their own nomination.

Still open, and not to be presented as decided:

- A fixed number (alternative A) or maintainer judgment (alternative B). The pull request shows both, marked. The one not chosen is removed before merging.
- Whether GitHub should also enforce two-factor authentication for the whole organization. That is a settings decision outside this change. No setting changes here, and nothing here says what the setting is.

## Update, 2026-12-23

The first version merged by mistake (#78) and was reverted (#82). Brad then settled what was open. Where the text below differs, this section wins.

- **The bar:** alternative B, maintainer judgment with examples. Alternative A is gone.
- **Two-factor authentication on GitHub:** the organization setting is already on, so nothing is left to decide.
- **When it is confirmed:** in private, before the public issue opens.
- **Who it covers:** everyone in the organization, existing members and people who joined another way included.
- **People with a merged pull request who hadn't joined yet:** the new rule applies to them.
- **"You can always come back"** becomes "You can always come back to contributing."
- **A steward who isn't a maintainer** can nominate someone during the founding phase.

## Acceptance criteria

1. `GOVERNANCE.md` no longer says one merged pull request earns membership. The organization member row says a maintainer nominates in a public issue, based on sustained contribution, and a second maintainer agrees.
2. A new "Joining the organization" subsection holds the bar as two marked, undecided alternatives, the second approval and the founding phase exception, the two-factor requirement and its privacy rule, and the rule for existing members.
3. The inactive members paragraph sends returning people through the same nomination, and says earlier contributions count.
4. `CONTRIBUTING.md`, the reminder workflow, and `scripts/membership-review.sh` agree with the new rule. The bar itself is stated only in `GOVERNANCE.md`.
5. The reminder's schedule, permissions, title, and other checklist items are unchanged. The membership script still only reports, and its columns and inactive marking are unchanged.
6. No limit on the steward, power of the board, or rule about changing the document is loosened.
7. No emojis or em dashes are added. Nothing names an organization member or states anyone's two-factor status.

## Files that change

- `GOVERNANCE.md`
- `CONTRIBUTING.md`
- `.github/workflows/admin-reminders.yml`
- `scripts/membership-review.sh`
- This plan

`CONTRIBUTORS.md` stays as it is, because credit doesn't depend on membership. Issue #57 isn't edited. `CHANGELOG.md` says governance changes aren't listed there. The other OPEN repositories have no copy of the rule (searched 2026-12-21).

## Order of work

One commit covers steps 1 to 6, so the rule and the files that repeat it never disagree.

1. `GOVERNANCE.md`, Contributor roles, "Organization member" row, last cell:

   > A maintainer nominates them in a public issue, based on sustained contribution (see [Joining the organization](#joining-the-organization)), and a second maintainer agrees

2. `GOVERNANCE.md`, new subsection `### Joining the organization`, after the paragraph on appointing first maintainers and before `### Inactive members`:

   > A maintainer nominates a contributor in a public issue, after asking them, once they meet this bar:
   >
   > **Alternative A (not decided):** at least 3 merged pull requests in OPEN repositories, over at least a month.
   >
   > **Alternative B (not decided):** sustained contribution over at least a month. Examples are several merged pull requests, or regular, useful participation in issues and reviews.
   >
   > A second maintainer agrees in the issue. During the founding phase, the steward's agreement is enough, even for someone the steward nominated.
   >
   > The person must have two-factor authentication turned on for their GitHub account, and keep it on. Nobody's two-factor status is discussed in public.
   >
   > People who joined before this rule keep their membership. The rule on inactive members still applies to them.

3. `GOVERNANCE.md`, Inactive members. Replace the second sentence, and keep the rest:

   > If you step away and are removed from the organization, a maintainer can nominate you once you're contributing again, the same way as a new member. Your earlier contributions count, and there is no application.

4. `CONTRIBUTING.md`, Becoming a maintainer. Replace the paragraph with:

   > You don't need to join the GitHub organization to contribute, and there is no application. After sustained contribution, a maintainer can nominate you, in a public issue, for the organization's `contributors` team. A second maintainer has to agree (during the founding phase, the steward's agreement is enough), and you need two-factor authentication on your GitHub account. Continued contribution can earn a role team with write access, and later a maintainer role. Existing maintainers nominate people for both in public too. Members with no activity for 90 days are removed from the organization, and can return through a new nomination once they're contributing again. Removal never takes anyone off the contributor list. See [contributor roles](https://github.com/openpickleball/.github/blob/main/GOVERNANCE.md#contributor-roles) for the details.

5. `.github/workflows/admin-reminders.yml`, two checklist items:

   > - [ ] Members other than owners with no activity for 90 days are removed, each with a short, friendly note that they can return through a new nomination once they are contributing again, and stay on the contributor list.
   > - [ ] Contributors whose public nomination has been agreed are invited to the `contributors` team.

6. `scripts/membership-review.sh`: delete the comment that says membership is earned with a first merged pull request, and the block that adds "no merged PR" to the status. Someone could join under alternative B without a merged pull request. Keep the `merged` column and the closing line that explains it.

## Risks

- Both alternatives could merge by mistake. A comment on the pull request names the hold, the end of the 14 days, and the text to remove.
- Two-factor status could leak through the public nomination. The rule says it isn't discussed there.
- #52 and #67 may also edit `GOVERNANCE.md`, so whichever merges later may need an update.
- The January reminder may open with the old wording if this hasn't merged.

## Changes after review

Review found two sentences that didn't match the rule. Neither fix changes an approved decision.

- `CONTRIBUTING.md` (step 4) said a second maintainer has to agree, without the founding phase exception in `GOVERNANCE.md`. It now says the steward's agreement is enough during the founding phase.
- `GOVERNANCE.md`, Inactive members (step 3), said people return "the same way as the first time". For people who joined under the old rule, that pointed to the old path. It now says "the same way as a new member".

Review also raised gaps in the approved wording that need Brad's decision. They are listed in the pull request and not changed here.

## Proof

- Criteria 1, 3, and 4: `grep -nE "(first|next) merged pull request"` over the four files finds nothing. Measured on `origin/main` (3cb623d) on 2026-12-21: it matched in all four.
- Criteria 4 and 5, workflow: extract the step's `run` script from the YAML, run it with stand-in `gh` and `date` commands for a normal month, a quarterly month, and a month whose issue exists. The first two print the new items, only the quarterly one adds the access list, and the third creates nothing.
- Criteria 4 and 5, script: `bash -n`, then run it on `origin/main` and on this branch with a stand-in `gh` returning made-up members: active with merges, active without, inactive with merges, inactive without, and an owner. The two outputs differ only by the missing "no merged PR" text.
- Criteria 2, 3, and 6: read the diff, and render both pages with GitHub's Markdown API to check the table and the anchor.
- Criterion 7: search the added lines for characters outside ASCII.
- The CI commands in `.github/workflows/scripts.yml` pass.

There is no unit test for the reminder or the membership script in this repository, so the runs above are the live drive.
