---
name: business-launch-campaign
description: Launch a Click Ambassador campaign for a business, from a brief to a live campaign - draft, configure pay and eligibility, write the creative brief and listing, check the budget, dry-run the publish, then publish. Use it whenever someone wants to create, set up, draft, configure, publish, pause, resume, complete or cancel a clipping campaign (pay per verified view, CPM) or an ambassador campaign (pay per referral or sale), or asks why a campaign will not publish. Needs an organization token (ca_org_).
---

# Launch a campaign

A campaign is created as a **draft**, filled in, funded, then **published**. Nothing is visible to creators and no
money moves until the publish, and the type (clipping or ambassador) can never be changed afterwards, so the cheap
moment to get things right is before publishing. Work in this order and stop for the person where marked.

Read the `clickambassador-api` skill first for tokens, cents, idempotency and dry run.

## 1. Turn the request into a brief you both agree on

Before any call, settle with the person (ask for what is missing; do not invent commercial terms):

- **Type.** Clipping pays per 1,000 qualified views of clips creators cut from the business's content. Ambassador pays
  a commission when a creator's referral link produces a conversion.
- **Pay.** Clipping: the CPM in cents, optional tiers, minimum qualifying views, caps per publication and per creator,
  bonuses. Ambassador: destination URL, the conversion event, the commission model, the attribution window.
- **Budget** in cents and currency. The budget must cover creator earnings **plus the platform fee on top** (10%
  standard; the organization's rate is on `organization.get`). 1,000.00 of budget at 10% buys about 909.09 of creator
  earnings.
- **Who may join**: access mode (`public`, `application`, `invite_only`), countries, platforms, minimum followers,
  categories, verified account required, approval required.
- **Creative brief**: objective, messaging, required mentions and hashtags, prohibited claims, and the **disclosure
  creators must include**. Do not leave the disclosure empty: sponsored content has to be disclosed.
- **Dates**, brand, and the hold period before earnings become withdrawable.

Field names and shapes for `config`, `eligibility` and `brief` are in
[references/campaign-fields.md](references/campaign-fields.md). The API types them as free-form objects, so read that
file rather than guessing keys; wrong keys surface only at publish time.

## 2. Create the draft

1. `me.get` to confirm the organization. `brands.list` to pick `brandId` (an agency has one brand per client).
   `organization.campaign_defaults.get` shows standing brief sections and presets; `useDefaults: true` on create
   copies them in.
2. `campaigns.create` with `name`, `type` and what you have. It is not idempotent, so pass an Idempotency-Key and, if
   unsure whether an earlier attempt landed, `campaigns.list` with status draft before creating again.
3. `campaigns.update` to fill the rest. It changes only the fields sent, but send `config`, `eligibility` and `brief`
   **whole** each time (read with `campaigns.get`, change, send back): whether nested objects merge is not documented.
4. Ambassador only: `campaigns.compensation.describe` returns one sentence saying what the saved terms pay, in the
   words creators will read. Show it to the person. A 422 lists what the configuration still lacks. To use a referral
   program the business already runs elsewhere, see the `business-ambassador-programs` skill before publishing.
5. `campaigns.listing.update` for how the campaign presents itself (cover, gallery, highlights, perks, FAQ,
   application questions, welcome message). It replaces the whole listing: read `campaigns.listing.get` first.
6. `assets.create` with `campaignId` to attach source material by URL (files are linked, not uploaded).
7. Optional automation with `rules.create` (budget alerts, auto-approval, milestone bonuses). A `view_milestone` rule
   is a standing commitment of money from the budget; treat it like a pay term and confirm it.

## 3. Fund it

A draft's `budgetCents` is only the plan. It can be published once the money paid in (`fundedCents` on
`campaigns.budget.get`) reaches the plan. Funding moves money: follow the `business-budgets-and-funding` skill
(dry run, explicit approval, `checkoutUrl` for a person to pay). If your token has no `money:write`, tell the person
the amount to fund in the dashboard and continue when `campaigns.budget.get` shows it.

## 4. Dry-run the publish, then publish

1. `campaigns.publish` with `dry_run=true`. It answers either the campaign as it would be, or `invalid` with the list
   of what is missing (incomplete configuration, no platform, planned budget not paid in, end date in the past).
   Fix and repeat until clean.
2. Show the person a summary: name, type, pay terms, budget and fee, access mode, eligibility, dates, disclosure.
   **Get an explicit yes.** Publishing makes the offer public and binding for creators who join.
3. `campaigns.publish` for real. The resulting status is `active`, `scheduled` (starts later) or pending review when
   platform moderation is on; platform administrators can reject campaigns with prohibited products, misleading
   claims or unworkable pay. Report the status you got, not the one you hoped for.

## 5. After launch

- Changing terms: only a draft, paused or budget-exhausted campaign can be edited. `campaigns.pause`, then
  `campaigns.update`, then `campaigns.resume`. The listing can be edited any time.
- `campaigns.pause` is reversible. `campaigns.complete` and `campaigns.cancel` are final: creators keep what they
  earned, and the unspent budget can then be returned with `campaigns.refund`. Confirm before either.
- `campaigns.archive` hides a finished campaign from working lists.
- Next: recruit with `business-recruit-creators`, review work with `business-review-and-disputes`.

## Operations

`me.get`, `organization.get`, `brands.list`, `organization.campaign_defaults.get`, `campaigns.create`,
`campaigns.update`, `campaigns.get`, `campaigns.list`, `campaigns.compensation.describe`, `campaigns.listing.get`,
`campaigns.listing.update`, `assets.create`, `rules.create`, `campaigns.budget.get`, `campaigns.publish`,
`campaigns.pause`, `campaigns.resume`, `campaigns.complete`, `campaigns.cancel`, `campaigns.archive`.

Also there: `campaigns.clone`, `campaigns.diff` (a campaign document against the live campaign, changing nothing),
`campaigns.terms.update` and `campaigns.terms.list` for the money terms of a published clipping campaign.

MCP tools: `campaigns_create`, `campaigns_update`, `campaigns_publish` (with `dry_run`), and the others by the same
rule. CLI: `ca campaigns create --name "Summer clips" --type clipping --platforms tiktok,youtube --budget-cents 500000`,
`ca campaigns publish <id> --dry-run`, `ca campaigns publish <id>`.
