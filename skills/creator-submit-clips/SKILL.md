---
name: creator-submit-clips
description: Submit a creator's published clips to a Click Ambassador clipping campaign and follow them through verification to earnings. Use it whenever a creator has posted (or is about to post) a clip for a campaign and wants to submit the link, check the brief before posting, see whether a clip was verified, approved or rejected, answer a change request, understand why views are not counting or how earnings are calculated, look at view history, or dispute missing views or a rejection. Needs a personal creator token (ca_cre_).
---

# Submit clips and track verification

In a clipping campaign the creator cuts their own clip from the business's source material, publishes it on one of
their social accounts, then registers the link so its verified views earn. Read the `clickambassador-api` skill for
tokens and errors.

## Before publishing: read the brief

`creator.campaigns.get` (brief, pay, platforms) and `creator.campaigns.assets.list` (source material; `canDownload`
is false for view-only assets). Give the creator a short checklist from the brief: required mentions and hashtags,
prohibited claims, length and editing guidance, and **the disclosure they must include**. A clip that ignores the
brief can be rejected, and a rejected clip earns nothing however many views it has.

## Submit

Preconditions the API enforces: the creator is an **active participant** of the campaign, the link is on one of the
campaign's platforms, it **belongs to the chosen social account**, and the link has not been submitted before by
anyone (each URL can be submitted once; a repeat answers `conflict`).

1. `creator.campaigns.list` for the campaign id, `social_accounts.list` for the account the clip was posted from.
2. `creator.publications.submit` with `dry_run=true`, then for real: `campaignId`, `socialAccountId`, `url` (the full
   link to the published post), optional `description` and `evidenceUrl` (for example an analytics screenshot).
3. Submit only links the creator gave you for clips they published themselves. Do not submit someone else's post,
   and do not "try" URLs to see what sticks: a submission is a claim, made in the creator's name, that this is
   their work for this campaign.

Verification against the platform starts right after, and the business may review the clip.

## Track

`creator.publications.list` (filter by `campaignId` or `status`) and `creator.publications.get` (status, the
reviewer's note, sync state, every recorded view count).

| Status | Meaning | What to do |
| --- | --- | --- |
| Submitted / Pending verification | The post and account are being checked. | Wait; check back later rather than polling. |
| Verified | The post counts. Views earn. | Nothing. |
| Still under review, with a reviewer's note | The business asked for changes; the note says what to fix. | `creator.publications.update` with a new description or evidence link puts it back in the queue. Fixing the post itself is the creator's job. |
| Rejected | It did not meet the brief or the rules; the note says why. | It can no longer be changed. If the rejection looks mistaken, dispute it. |
| Restricted, Removed, Unavailable | The post is limited, was deleted or cannot be read. | It stops earning. Deleting or hiding a post ends its earnings. |

## How earnings are calculated

earnings = qualified views / 1,000 x CPM. At a 4.00 CPM, 24,000 qualified views earn 96.00. The campaign can add
rules, all visible in `creator.campaigns.get` before joining: minimum qualifying views (nothing is earned below),
tiered CPM, a bonus per verified publication, milestone bonuses, caps per publication and per creator, and the
budget (earnings stop when it is used up).

Views are read from the platform where it gives access, or from evidence a reviewer checked. **A count that cannot
be verified is not paid on.** Earnings are calculated on total verified views so far and each sync credits only the
difference, so re-reading the same views never pays twice. When the creator asks "why haven't my views counted",
look at the snapshots and sync state in `creator.publications.get` and say what the record shows; do not guess, and
do not state a view count the API did not give you.

Earnings then pass through a hold before they are withdrawable: see `creator-earnings-and-payouts`.
`creator.analytics.performance.get` shows views and earnings per platform and campaign and the top publications.

## If something looks wrong

`creator.disputes.open` with `subjectType` publication and category `missing_views` or `rejected_publication`, a
clear `reason` and evidence links (the platform's own analytics). One open dispute per record. An administrator
decides; no money moves by opening it. Artificial views and duplicate submissions are exactly what the platform's review
looks for: see `creator-messaging-and-rules`.

## Operations

`creator.campaigns.list`, `creator.campaigns.get`, `creator.campaigns.assets.list`, `social_accounts.list`,
`creator.publications.submit`, `creator.publications.list`, `creator.publications.get`,
`creator.publications.update`, `creator.analytics.performance.get`, `creator.disputes.open`.

MCP tools: `creator_publications_submit` (with `dry_run`), `creator_publications_list`, `creator_publications_get`,
`creator_publications_update`.
CLI: `ca creator publications submit --campaign-id <id> --social-account-id <id> --url <link> --dry-run`,
`ca creator publications list --status verified --all`.
