# Campaign fields

`campaigns.create` and `campaigns.update` take `config`, `eligibility` and `brief` as objects whose keys the OpenAPI
document describes only in prose. These are the keys the platform validates when a draft is published. Check your
work with `campaigns.publish` and `dry_run=true`, which lists every problem, and for ambassador campaigns with
`campaigns.compensation.describe`. If a key here is refused, trust the error message and the API reference at
https://clickambassador.com/developers/api over this file.

All money is integer cents; rates are basis points (2000 = 20%); days are 0 to 365.

## Top level

| Field | Notes |
| --- | --- |
| `name`, `type` | Required to create. `type` is `clipping` or `ambassador` and is permanent. |
| `description`, `brandId`, `industry` | Optional. |
| `accessMode` | `public`, `application`, `invite_only`. |
| `platforms` | Any of `tiktok`, `instagram`, `youtube`, `facebook`, `x`. A clipping campaign needs at least one. |
| `currency`, `budgetCents` | The planned budget. Covers creator earnings plus the platform fee. |
| `startsAt`, `endsAt` | ISO 8601. The end must be after the start and in the future. |
| `useDefaults` | Create only: start from the organization's campaign defaults. |

## eligibility

| Key | Meaning |
| --- | --- |
| `countries` | ISO 3166-1 alpha-2 codes; empty means worldwide. |
| `platforms` | Empty means the campaign's platforms. |
| `minFollowers` | Positive integer. |
| `categories` | Content categories (`public.categories.list`). |
| `requireVerifiedAccount` | Only creators with an ownership-verified social account. |
| `requireApproval` | Public campaigns: hold joiners for approval. |
| `autoApprove` | Approve creators who meet every rule without review. |

## config for a clipping campaign

| Key | Meaning |
| --- | --- |
| `cpmCents` | Price per 1,000 qualified views. Required. |
| `tiers` | `[{ fromViews, cpmCents }]`, ascending by `fromViews`: a different rate above a view count. |
| `minQualifyingViews` | Nothing is earned below this. Default 0. |
| `maxPayoutPerPublicationCents`, `maxPayoutPerCreatorCents` | Caps. |
| `publicationBonusCents` | Fixed amount per verified publication. |
| `milestones` | `[{ views, bonusCents }]`, ascending: one-off bonuses at view milestones. |
| `holdDays` | Days before an earning becomes withdrawable. Default 7. |

Example: `{ "cpmCents": 400, "minQualifyingViews": 1000, "maxPayoutPerPublicationCents": 50000, "holdDays": 7 }`.
At a 4.00 CPM, 24,000 qualified views earn 96.00.

## config for an ambassador campaign

| Key | Meaning |
| --- | --- |
| `destinationUrl` | Where referral links land. Required. |
| `conversionEvent` | What counts, for example `purchase`, `signup`, `lead`. Required. |
| `model` | The commission model, below. Required. |
| `product` | `{ name, description?, targetAudience?, url? }`. `name` is required. |
| `attributionWindowDays` | 1 to 365. Default 30. |
| `holdDays` | Default 30. |

Commission models (`model.type`):

| Type | Shape | Example in words |
| --- | --- | --- |
| `percent` | `{ type, rateBps }` | 20% of eligible order revenue |
| `fixed` | `{ type, amountCents }` | 10.00 per qualified registration |
| `recurring` | `{ type, rateBps, durationMonths? }` | 15% of each subscription payment for N months (every period when absent) |
| `tiered` | `{ type, tiers: [{ fromConversions, amountCents }] }` | starts at conversion 1, ascending |
| `lead` | `{ type, amountCents }` | 25.00 per qualified lead |
| `hybrid` | `{ type, activityAmountCents, commission }` | a fixed amount for an approved activity plus a `percent` or `fixed` commission |

Where the referral program lives (managed by Click Ambassador, an existing Referalli program, or another platform)
is set with `campaigns.program.connect`, not here; credentials can never be written through `campaigns.update`.

## brief

| Key | Meaning |
| --- | --- |
| `objective` | Required. |
| `messaging` | What to say. |
| `requiredMentions`, `hashtags`, `prohibitedClaims` | Lists of strings. |
| `disclosure` | The disclosure creators must include. |
| `lengthGuidance`, `editingRequirements`, `publicationInstructions` | Free text. |
| `platformNotes` | Per platform, for example `{ "tiktok": "..." }`. |
| `exampleUrls` | Links to examples. |

## Automation rules (`rules.create`)

| Trigger | `config` | Effect |
| --- | --- | --- |
| `budget_threshold` | `thresholds`: percents (50, 75, 90, 100 when absent) | Notifies the finance team. |
| `auto_approve` | `minFollowers`, `requireVerifiedAccount` | Accepts matching applicants as they apply. |
| `invitation_accepted` | none | Notifies. |
| `view_milestone` | `views`, `bonusCents` | **Pays a bonus from the budget**, once per publication. Clipping only. |
| `high_performer` | `views` | Notifies. Clipping only. |
| `performance_decline` | `dropPct` | Notifies. |
