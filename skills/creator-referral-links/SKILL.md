---
name: creator-referral-links
description: Work with a creator's Click Ambassador referral links and conversions in ambassador campaigns. Use it whenever a creator asks for their referral link or code, how many clicks or conversions it has, what commission they earned or will earn, why a conversion is pending, rejected or refunded, what the commission terms and attribution window are, where they may share the link, or wants to dispute a wrong commission. Needs a personal creator token (ca_cre_).
---

# Referral links and conversions

When a creator is approved for an ambassador campaign they get a referral link and code that are theirs alone for
that campaign. Clicks and conversions are recorded by the referral program behind the campaign and mirrored into
Click Ambassador. Read the `clickambassador-api` skill for tokens and errors.

## Get the link

`referral_links.list`: one row per ambassador campaign the creator was accepted into, with the link and code to
share, clicks, conversions, attributed revenue and commission by state. No row means not accepted yet: check
`creator.campaigns.list` (an application may still be pending) or see `creator-find-and-join-campaigns`.

Give the creator the link exactly as returned. Do not shorten it, rebuild it or add parameters: attribution depends
on it arriving intact.

## Know the terms before sharing

`creator.campaigns.get` states, before the creator promotes anything:

| Model | Example |
| --- | --- |
| Percentage | 20% of eligible order revenue |
| Fixed | 10.00 for each qualified registration |
| Recurring | 15% of each subscription payment, for the stated number of months |
| Tiered | 10.00 each for the first 10 conversions, 15.00 each after that |
| Per lead | 25.00 per qualified lead |
| Hybrid | A fixed amount for an approved promotional activity, plus commission |

It also states the **conversion event** (a purchase, a sign-up) and the **attribution window**: how long after a
click a conversion still counts as the creator's. Quote these from the campaign; rates are in basis points and
amounts in cents.

`settlement` on the link row matters: `program` means the business's own program pays those commissions outside
Click Ambassador. They appear as external amounts in the balance and are **never withdrawable here**; tell the
creator so they do not wait for a payout that will not come from this platform.

## Sharing rules

Share the link wherever the campaign's rules allow, use the campaign's promotional material
(`creator.campaigns.assets.list`), and include the disclosure the brief requires. The help centre lists what is not
allowed: referring yourself, buying through your own link, paying people to click, and bidding on the brand's name
in ads unless the campaign allows it. If the creator asks you to do any of these, decline and explain that
self-referrals and duplicate conversions are routed to review and reversed. More in `creator-messaging-and-rules`.

When you help write a post, write the disclosure into it, keep to the brief's messaging, and make no claim about
the product that the brief does not support (prohibited claims are listed there).

## Read results

`referral_links.get` with the participation id: totals plus the conversion history (newest first, up to 500) and
clicks per day. A count the program's platform does not report is null: say "not reported", not zero.

| Conversion status | Meaning |
| --- | --- |
| Pending | Recorded, waiting for the business's approval or for the hold period. |
| Approved | Confirmed. The commission moves towards the available balance. |
| Rejected | The business found it ineligible. No commission. |
| Refunded | The customer was refunded. The commission is reversed; if it was already paid out, the amount is deducted from the next payout. |

Commission is split into pending, approved and paid. For the whole picture across campaigns:
`creator.analytics.overview.get`; for when money becomes withdrawable: `creator-earnings-and-payouts`.

Do not promise an amount from pending conversions: they can still be rejected or refunded.

## A wrong or missing commission

Check first: is the event inside the attribution window, is it the campaign's conversion event, is it still pending?
If the record is wrong, `creator.disputes.open` with `subjectType` conversion (or ledger_entry) and category
`wrong_commission`, with a `reason` and evidence. A conversion that never appeared cannot be created from the
creator's side: message the business with the details (`creator.conversations.open`, `creator.messages.send`), since
only the business or its program can report it.

## Operations

`referral_links.list`, `referral_links.get`, `creator.campaigns.list`, `creator.campaigns.get`,
`creator.campaigns.assets.list`, `creator.analytics.overview.get`, `creator.disputes.open`,
`creator.conversations.open`, `creator.messages.send`.

MCP tools: `referral_links_list`, `referral_links_get`.
CLI: `ca referral-links list`, `ca referral-links get <participationId>`.
