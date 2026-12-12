---
name: creator-orders
description: Handle the package orders businesses place with a creator on Click Ambassador - see new requests, accept or decline, track due dates, deliver the work, respond to revision requests, cancel, and review the company afterwards. Use it whenever a creator asks about an order, a booking, a brief from a business, a deadline, delivering work, a revision request, getting paid for an order, or leaving a review. Needs a personal creator token (ca_cre_).
---

# Orders: accept and deliver

A business orders one tier of a creator's package (see `creator-profile-and-packages`). The price is paid into
escrow when the order is placed and released to the creator when the business approves the delivery. Read the
`clickambassador-api` skill for tokens and errors.

## The life of an order

| Status | Meaning | The creator's move |
| --- | --- | --- |
| `requested` | Paid into escrow, waiting for the creator. | `creator.orders.accept` or `creator.orders.decline` |
| `accepted` | The creator committed; the due date is set. | Do the work, then `creator.orders.deliver` |
| `delivered` | Waiting for the business. | Wait. Approved automatically after 7 days without an answer. |
| `revision_requested` | The business asked for changes, with a note. | Revise, then `creator.orders.deliver` again |
| `completed` | Approved; the price is credited to the creator's ledger. | `creator.reviews.create` |
| `declined`, `cancelled` | Ended; the business was refunded in full. | Nothing |

Orders still waiting for the business's payment are not shown to the creator.

## New requests

1. `creator.orders.list` with status requested (`creator.notifications.list` announces them too), then
   `creator.orders.get` for the terms as copied when the order was placed (tier, price, delivery days, revisions)
   and the business's brief.
2. Put it to the creator plainly: what is asked, the price, and **the due date that accepting would set** (now plus
   the tier's delivery days). Check it against anything else they have accepted.
3. The creator decides. `creator.orders.accept` commits them to deliver. `creator.orders.decline` turns it down for
   good and refunds the business; it cannot be undone. Never accept on the creator's behalf without their yes: an
   accepted order they cannot deliver costs them the fee and their reputation.

Questions about the brief go through the order's conversation: `creator.conversations.open` with `subjectType`
order, then `creator.messages.send`. Keep the agreement on the platform; escrow protects the creator only for what
is ordered here.

## Deliver

`creator.orders.deliver` with `url` (where the finished work is; files are linked, not uploaded) and an optional
`note`. Before calling: the link opens for someone who is not signed in as the creator, the work matches the brief
and the tier, and the creator has said it is ready. The business then approves (which pays the creator into the
ledger), asks for a revision, or it is approved automatically after 7 days.

A revision request uses one of the revisions the tier includes. Read the note in `creator.orders.get`, agree the
changes with the creator, deliver again.

## Cancel

`creator.orders.cancel` walks away from an accepted order (or one with a revision requested) before a delivery is
on the table: the business is refunded in full and the creator earns nothing. It cannot be undone, so confirm.
If the deadline is the problem, messaging the business first is usually better than cancelling.

## Getting paid

On approval the tier price is credited to the creator's ledger (the platform fee was added on top for the buyer).
From there it follows the normal path to a payout: `creator-earnings-and-payouts`.

## Reviews

`creator.reviews.pending.list` shows completed orders and participations the creator can still review.
`creator.reviews.create` (rating 1 to 5 and a written review, one per piece of work) becomes public once the
company has reviewed too, or after 14 days, and cannot be edited afterwards, so the words must be the creator's
own. `creator.reviews.list` shows reviews received and written; `creator.reviews.report` flags an unfair review
about the creator for an administrator.

## Operations

`creator.orders.list`, `creator.orders.get`, `creator.orders.accept`, `creator.orders.decline`,
`creator.orders.deliver`, `creator.orders.cancel`, `creator.conversations.open`, `creator.messages.send`,
`creator.notifications.list`, `creator.reviews.pending.list`, `creator.reviews.create`, `creator.reviews.list`,
`creator.reviews.report`, `packages.list`.

MCP tools: `creator_orders_list`, `creator_orders_get`, `creator_orders_accept`, `creator_orders_deliver`.
CLI: `ca creator orders list --status requested`, `ca creator orders accept <id>`,
`ca creator orders deliver <id> --url <link>`.
