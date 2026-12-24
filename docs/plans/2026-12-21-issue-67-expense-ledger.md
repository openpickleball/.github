# Plan: Publish an expense ledger of what the steward pays to run OPEN (issue #67)

Risk tier: Medium. Markdown only, but it makes public statements about money, commits the steward to monthly updates, and changes the organization profile, which needs code owner review.

Domain skills: humanizer: invoke (public prose; plain language, no em dashes, no emojis), without changing the approved wording. django, django-ninja-api, django-allauth, django-celery, python-fastapi, react, react-native, expo, frontend-design, dataviz, claude-api, brevo: not applicable because the change is Markdown only.

## Owner's decisions (2026-12-21)

1. The owner approved this plan as posted on issue #67, as written, including the wording of `LEDGER.md` and the monthly updates.
2. No billing figures yet. Every `TO FILL IN` stays until the owner supplies them.
3. The pull request opens as a draft and stays one until the figures are in, so the gaps don't become public on the ledger page.
4. Still open: whether OPEN is applying again for a fiscal host. Until the owner answers on issue #67, the two "applying again" sentences (`profile/README.md` and `GOVERNANCE.md`) and issue #7 stay as they are.

## Acceptance criteria

1. `LEDGER.md` exists with exactly the text below. No amount or date appears that the owner didn't supply.
2. It says OPEN can't take donations yet and that the interim steward pays personally, asks nobody for money, and words future donations with "will".
3. It says who updates it and how often.
4. Nothing on the issue's never-publish list appears: account numbers, card details, invoice IDs, a home address, cloud resource IDs, hostnames, or bucket names.
5. "How OPEN is funded" in `profile/README.md` links to it, and no existing sentence there changes.
6. `README.md` lists it.
7. No em dashes or emojis, and every added link works once the change is merged.

Not met by this change alone: "lists every cost to date" waits for the owner's figures, so the pull request says "Refs #67".

## Files that change

- `LEDGER.md` (new)
- `profile/README.md`
- `README.md`
- This plan

`FUNDING.yml` needs no change: it already points only to openpb.org.

## Order of work

1. Create `LEDGER.md` with exactly this text:

   ```markdown
   # What it costs to run OPEN

   This page lists what has been paid to run OPEN since the project started. OPEN can't take donations yet and holds no money. The interim steward pays every cost personally.

   | Summary | |
   | --- | --- |
   | Monthly run rate | TO FILL IN |
   | Total to date | TO FILL IN |
   | Last updated | TO FILL IN |

   The monthly run rate adds up the current monthly charges and one twelfth of each yearly charge. One-time charges count only toward the total.

   ## Charges

   One row per charge, oldest first. All amounts are in US dollars.

   | Date | Vendor | What it pays for | Amount (USD) | How often | Paid by |
   | --- | --- | --- | --- | --- | --- |
   | TO FILL IN | DigitalOcean | Hosting for the app, its database, and its queue | TO FILL IN | Monthly | Interim steward (personal funds) |
   | TO FILL IN | TO FILL IN (domain registrar) | The openpb.org domain | TO FILL IN | TO FILL IN | Interim steward (personal funds) |
   | TO FILL IN | Resend | Sending OPEN's email | TO FILL IN | TO FILL IN | Interim steward (personal funds) |

   ## How this page is kept

   - The interim steward updates it every month, after the hosting bill arrives.
   - It shows vendor names, what each cost is for, and amounts. It never shows account numbers, card details, invoice numbers, addresses, or technical details of OPEN's systems. Receipts are not attached.
   - It lists expenses only. Once OPEN has a fiscal host, every dollar in and out will be published, as the [funding rules](GOVERNANCE.md#funds) say.
   ```

2. `profile/README.md`, "How OPEN is funded": add this sentence at the end of the last paragraph: `Until then, the [expense ledger](https://github.com/openpickleball/.github/blob/main/LEDGER.md) lists what it costs to run OPEN today, which the interim steward pays personally.`
3. `README.md`, "Shared community files" table, after the Pilot notice row: `| [Expense ledger](LEDGER.md) | What it costs to run OPEN, and who pays for it |`
4. Run the gate and the checks under Proof.

## Before merge

- The owner supplies the date and amount of every DigitalOcean, domain, and Resend charge, the registrar's name, every domain, how often each charge recurs, and any charges from Cloudflare, Tally, Sentry, GitHub, or anything else paid for OPEN. A vendor that has never charged anything gets no row.
- The monthly run rate and the total to date are worked out from the rows and checked against them.
- A code owner who didn't write the change approves it, because it touches `profile/`.

## Risks

- Riskiest step: a merge while there are gaps. The draft state and a merge hold comment cover it.
- The estimate of about $45 a month (openpickleball/backend#61) being read as a charge. It stays out of the ledger.
- The ledger going stale. It names who updates it and when, and shows the date of the last update.

Left out on purpose: the "applying again" sentences, issue #7, a CODEOWNERS entry for `LEDGER.md`, and a link from openpb.org. The site's plan says no ledger link shows until OPEN has a fiscal host, and no open frontend issue fits.

## Proof

- Criteria 1 to 6: compare each file with the text in this plan, and read the diff.
- Criterion 7: search the added lines for em dashes and emojis, and check each link target. The profile link answers only after the merge.
- No automated test fits a wording change. The gate (the commands in `.github/workflows/scripts.yml`) shows nothing else broke. There is no app to drive, so the live check is rendering the changed files with GitHub's Markdown API.
