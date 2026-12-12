---
name: business-ambassador-programs
description: Run ambassador (referral, affiliate) programs on Click Ambassador - choose where the referral program lives (managed, an existing Referalli program, or another platform such as Rewardful, FirstPromoter, Tolt or PartnerStack), connect and check it, import existing partners, report conversions from a server, rotate the conversion secret, read conversions and commissions, and reconcile with the program. Use it whenever a business mentions referral links, affiliates, commissions, conversions, attribution, connecting or migrating an existing referral program, or numbers that do not match between systems. Needs an organization token (ca_org_).
---

# Ambassador and referral programs

An ambassador campaign pays creators a commission when their referral link produces a conversion. Each approved
creator gets a personal link and code. Create and publish the campaign itself with `business-launch-campaign`; this
skill covers the referral program behind it. Read the `clickambassador-api` skill for tokens and errors.

## 1. Decide where the program lives

`campaigns.program.get` shows the current setup (reads stored state only). `campaigns.program.connect` sets it:

| `source` | Meaning | Extra fields |
| --- | --- | --- |
| `managed` | Click Ambassador creates and runs the program when the campaign is published. The default. | none |
| `referalli_connected` | A program the business already runs at Referalli. Never changed by Click Ambassador. | `programId`, `credentials`; optional `reportsOwnConversions`, `landingParam`, `partnerNamespace`, `settlement` |
| `external` | Any other platform. Click Ambassador issues codes and records clicks and commissions. | `platformName`, `linkTemplate` (an http(s) address containing `{code}`, optionally `{click_id}`); optional `legacyParam`, `settlement` |

- `settlement` says who pays creators: `platform` (Click Ambassador, from the campaign budget) or `program` (the
  program itself, outside Click Ambassador; the campaign then needs no budget and creators see those amounts as
  not withdrawable here). Make sure the person chooses this knowingly.
- A draft can take any source. **After publication only the credentials of the same connected program can be
  replaced**, so settle the source before publishing.
- Credentials are tested with a live call, stored encrypted and never returned. Have the person supply them through
  an environment variable or a file you read; do not echo them back or write them into notes or commits.
- On the hosted MCP server `campaigns_program_connect` takes these fields inside one `body` argument.

Then `campaigns.program.check`: a live call to the program's platform that reports its name, status, terms and any
missing scopes. Run it after connecting and whenever numbers stop arriving. `campaigns.compensation.describe`
returns the commission terms in the words creators read; show it to the person before publishing.

## 2. Bring existing partners along

`campaigns.program.import_partners` takes the text of a partner export (`format`: rewardful, firstpromoter, tolt,
partnerstack or native) and invites each partner by email. When they join they keep the code they already had, so
links shared before keep attributing. One result per record; importing the same file again sends no second
invitation; at most 900 KB per call, so split larger files. It sends real emails in the business's name: show the
person the count and a sample first.

## 3. Report conversions

When the program does not report conversions itself, the business's server reports customer events with
`conversions.report`:

- `kind`: lead, signup, purchase, renewal or refund. `amountCents` and `currency` are required for purchase, renewal
  and refund.
- Name the creator once per customer with `creatorCode` or `clickId`; later events need only
  `externalCustomerId` (the business's id for the customer, which joins sign-up, payments and refunds).
- `eventId` is the business's id for the event and makes the call idempotent: repeating it changes nothing. Derive
  it from the source record (the order id), never from a random value, so a replayed webhook cannot pay twice.
- The answer is `attributed` true or false. False means no creator referred the customer; it is not an error.
- An attributed event creates the creator's commission, charged to the campaign. Report refunds too: they reverse
  the commission.

For a server, use the campaign's **conversion secret** rather than an organization token:
`campaigns.conversion_secret.rotate` returns a secret (prefix cas_) that can do nothing but report conversions for
this one campaign. It is shown once, and rotating **stops the previous secret at once**, so every server that
reports must be updated: confirm with the person before rotating a live campaign, and hand the secret over through
their secret store, not the chat log.

## 4. Read results

- `conversions.list`: campaign totals plus one row per ambassador (link, code, clicks, conversions, revenue,
  commission). A null count means the program's platform does not report it. It is not zero.
- `conversions.events.list`: the latest attributed events (up to 500), one row each, with status and the ambassador
  credited. An event's `id` is what a dispute takes.
- `analytics.campaign.get`: the same over a date range, per creator (see `business-reporting`).

## 5. Reconcile

When Click Ambassador and the program disagree:

1. `campaigns.program.check` to see whether the credentials still reach the program.
2. `campaigns.program.reconcile` runs the daily repair on demand: it asks the program for commissions, voided
   referrals and click counts since a day before the last sync and adds what is missing. Nothing is recorded twice,
   but **new commissions found are charged to the campaign budget as usual**, so say that before running it.
3. Compare `conversions.events.list` with the business's own records for the gap that remains. A conversion that
   should not count: `disputes.open` with category `ineligible_conversion` (see `business-review-and-disputes`).
   A missing one: report it with `conversions.report` and its original `eventId`.

Hybrid campaigns also pay a fixed amount for an approved promotional activity:
`participations.activity_bonus.pay` moves money, once per participation; follow `business-budgets-and-funding`.

## Operations

`campaigns.program.get`, `campaigns.program.connect`, `campaigns.program.check`, `campaigns.program.reconcile`,
`campaigns.program.import_partners`, `campaigns.compensation.describe`, `campaigns.conversion_secret.rotate`,
`conversions.report`, `conversions.list`, `conversions.events.list`, `analytics.campaign.get`, `disputes.open`,
`participations.activity_bonus.pay`.

MCP tools: `campaigns_program_connect`, `campaigns_program_check`, `campaigns_program_reconcile`,
`conversions_report`, `conversions_list`.
CLI: `ca campaigns program check <id>`, `ca campaigns program reconcile <id>`,
`ca conversions list --campaign-id <id>`, `ca call conversions.report --data @event.json`.
