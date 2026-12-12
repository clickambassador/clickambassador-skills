---
name: business-review-and-disputes
description: Review the clips creators submit to a Click Ambassador clipping campaign and handle problems fairly - approve, reject, request changes or flag a publication, record a view count by hand, inspect view history for suspicious spikes, open a dispute about a publication or conversion, and follow disputes creators opened. Use it whenever a business wants to work through its review queue, check whether views look real, deal with a rule-breaking clip, or asks about a dispute. Needs an organization token (ca_org_).
---

# Review publications and handle disputes

Approving a clip makes its verified views earn from the campaign budget, so review decides who gets paid. The
standard is the **brief the business published**: a clip that follows it is approved, one that does not is sent back
or rejected with a reason the creator can act on. Rejecting work that follows the brief in order not to pay for it
breaches the platform's Terms of Service. Read the `clickambassador-api` skill for tokens and errors.

## The review loop

1. `publications.list` with `campaignId` and status `submitted` or `pending_verification` (read every page).
2. Have the brief at hand: `campaigns.get` (required mentions, hashtags, prohibited claims, disclosure, platforms).
3. Per clip, `publications.get`: the link, the account, every view snapshot with **where it came from and its
   confidence**, the per-day growth series, `syncError` if the last metrics sync failed, and whether a fraud check
   is open (status flagged).
4. Check the clip against the brief. You can read numbers and text, but you usually cannot watch the video: say what
   you verified and what a person still needs to look at (for example whether the disclosure is spoken or shown).
   Do not approve on the strength of a URL alone when the brief has content requirements you could not check.
5. Decide with `publications.review`:

| `decision` | Use when | Note |
| --- | --- | --- |
| `approve` | The clip follows the brief. | Optional. Views start earning. |
| `request_changes` | Fixable: missing hashtag, disclosure, evidence. | Required. Say exactly what to change. |
| `reject` | It cannot be fixed or breaks a rule. | Required. Name the rule; the creator reads it. |
| `flag` | Views or account look fraudulent. | Required. Raises a platform fraud check; earnings can be held. |

`publications.review` is not idempotent: pass an Idempotency-Key, and re-read the clip before retrying. Batch
approvals only on a rule the person gave you; show rejections and flags to the person before sending unless told
otherwise, because they affect someone's income and reputation.

## Views

- Counts are read from the social platform where it gives access, or come from evidence a reviewer checked. Each
  snapshot records its source. A count that cannot be verified is not paid on, and you must not supply an estimate.
- `publications.metrics.record` stores a count a person read off the post, for a clip whose platform cannot be
  synced. It pays views above what was already credited, at the campaign rate. Use it only with a number the person
  gave you from the post itself, and say in your summary that the snapshot is manual.
- Signals worth raising (they are reasons to look, not proof): a sudden spike with no matching growth afterwards,
  the same clip submitted twice or by two accounts, views far out of line with the account's verified followers.
  The platform watches for these too and routes them to review.

## Disputes

Open a dispute when the record itself is wrong and review cannot fix it. `disputes.open` takes:

| `subjectType` | `subjectId` from | `category` |
| --- | --- | --- |
| `publication` | `publications.list` | `invalid_submission`, `suspicious_views`, `rule_violation` |
| `conversion` | `conversions.events.list` | `ineligible_conversion`, `rule_violation` |

Write a `reason` with the evidence (dates, numbers, links). Opening a dispute moves no money: a platform
administrator decides, and either upholds it (with a reversal or adjustment) or denies it. Both sides see the
decision. One open dispute per record; a second answers `conflict`. Needs the finance role or higher.

`disputes.list` (filter by `status`: open, under_review, upheld, denied) includes disputes creators opened about the
organization's campaigns; `disputes.get` shows one with its resolution. When a creator disputes, answer the
platform's questions with facts; do not retaliate through review, suspension or messages.

## Removing a creator

`participations.suspend` stops a creator submitting to this campaign (reason shown to them). What they already
earned under the campaign's rules stays payable unless it is reversed through review or a dispute. For abuse in
messages use `conversations.report`.

## Operations

`publications.list`, `publications.get`, `publications.review`, `publications.metrics.record`, `campaigns.get`,
`conversions.events.list`, `disputes.open`, `disputes.list`, `disputes.get`, `participations.suspend`,
`participations.reinstate`, `conversations.report`, `messages.send`.

MCP tools: `publications_list`, `publications_get`, `publications_review`, `disputes_open`.
CLI: `ca publications list --campaign-id <id> --status submitted --all`,
`ca publications review <id> --decision request_changes --note "Add #ad in the caption"`,
`ca disputes list --status open`.
