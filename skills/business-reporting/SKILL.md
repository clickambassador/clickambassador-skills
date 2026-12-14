---
name: business-reporting
description: Turn Click Ambassador analytics into a report a business can act on, such as a weekly summary. Use it whenever a business asks how its campaigns are doing, wants a weekly or monthly report, performance by campaign, creator or platform, spend, views, clicks, conversions, attributed revenue, cost per thousand views or per acquisition, top creators, budget runway, or a CSV export of campaign, creator or financial data. Reads only. Needs an organization token (ca_org_) with analytics read access.
---

# Reporting: from analytics to a weekly summary

Everything here is read-only, so it is safe to run unattended with a token that holds only read scopes
(`ca login --read-only`). The numbers are the ones payouts are calculated from: verified views and recorded
conversions. Where a platform does not report a figure the API answers null, and the report must say "not
reported", never zero and never an estimate. Read the `clickambassador-api` skill for tokens and pagination.

## 1. Fix the period

Analytics take `from` and `to` as calendar days in UTC, both included. For "last week" use the last complete
Monday to Sunday, and fetch the week before it too so every headline number has a comparison. State the period and
that it is UTC in the report.

## 2. Collect

| Question | Operation |
| --- | --- |
| Organization totals, per-day series, per-platform comparison | `analytics.organization.get` with `from`, `to` |
| One campaign over the period, broken down per creator | `analytics.campaign.get` |
| Which campaigns exist and their status | `campaigns.list` (read every page) |
| Budget position now | `campaigns.budget.get`, or `payouts.list` for all campaigns at once |
| Referral results per ambassador | `conversions.list` |
| What creators earned, and the fee rate | `earnings.list` |
| Work waiting on the business | `publications.list` with status submitted, `participations.list` with status applied, `disputes.list` with status open |
| What needs attention | `notifications.list` with unread only |

Call `analytics.organization.get` twice (this period and the previous one), then `analytics.campaign.get` for each
campaign that was active in the period. Clipping campaigns report views, publications and cost per thousand views;
ambassador campaigns report clicks, conversions, revenue, commission, cost per acquisition and revenue per
ambassador.

CSV instead of JSON: both analytics operations answer CSV when asked with `Accept: text/csv` (CLI `--csv`); the
organization report takes `report` set to creators or financial. Financial exports need the finance role.

## 3. Compute carefully

- Amounts are integer cents: add and compare in cents, format once at the end with the currency. Do not add amounts
  in different currencies together; report per currency.
- A few derived rates in analytics (cost per thousand views, cost per acquisition, revenue per ambassador) can carry
  fractions of a cent. Round only for display.
- Spend includes the platform fee; say so where you show spend next to creator earnings.
- Changes: show absolute and percent change against the previous period; when the previous value is zero or not
  reported, write "new" or "n/a" instead of a percent.
- Runway: remaining budget divided by average daily spend in the period. Label it a projection.
- Do not rank or praise creators on numbers that are not verified, and do not infer fraud from one spike; list it
  under "worth a look" and point to `business-review-and-disputes`.

## 4. Write the summary

Use the template in [assets/weekly-summary.md](assets/weekly-summary.md). Keep it to one screen: headline numbers
with change, what moved and why (only causes the data supports), budget and runway per active campaign, the queue
of things waiting on the business, and at most three recommended actions, each naming the operation or skill that
would carry it out. Every figure must trace to one of the calls above; if you could not fetch something (missing
scope, an error), say which section is incomplete rather than leaving it out silently.

## 5. Run it every week

A scheduled job with the CLI and a read-only token is enough; see `business-campaigns-as-code` for how to run `ca`
in CI. Example collection step:

```sh
ca analytics organization get --from 2026-01-05 --to 2026-01-11 --json > org.json
ca campaigns list --status active --all --json > campaigns.json
ca analytics campaign get <id> --from 2026-01-05 --to 2026-01-11 --json > campaign-<id>.json
```

## Operations

`analytics.organization.get`, `analytics.campaign.get`, `campaigns.list`, `campaigns.budget.get`, `payouts.list`,
`conversions.list`, `earnings.list`, `publications.list`, `participations.list`, `disputes.list`,
`notifications.list`, `me.get`.

Also there: `reports.campaigns.get`, `analytics.campaign.clips.get`, `analytics.campaign.funnel.get`,
`reports.schedule.set` (the weekly report by email), `reports.digest.set` (a daily digest to Slack or Discord),
`exports.create`, `exports.bigquery.set` and `exports.bigquery.remove` (a weekly load of the export datasets into the
business's own BigQuery dataset; prove the settings with `exports.create` and `destination: "bigquery"`).

MCP tools: `analytics_organization_get`, `analytics_campaign_get`, `campaigns_list`, `payouts_list`.
