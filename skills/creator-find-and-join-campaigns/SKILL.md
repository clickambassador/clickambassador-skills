---
name: creator-find-and-join-campaigns
description: Help a creator find Click Ambassador campaigns that fit them and join, apply or accept an invitation. Use it whenever a creator asks what campaigns are available, which ones pay best or suit their platform, niche or country, wants recommendations, wants to save campaigns or searches, asks whether they qualify, wants to apply or join, has an invitation link, wants to check on an application, or wants to leave a campaign or decline an invitation. Needs a personal creator token (ca_cre_); browsing the public marketplace needs none.
---

# Find and join campaigns

Two kinds of campaign: **clipping** pays per 1,000 verified views of clips the creator makes from the business's
content; **ambassador** pays a commission when the creator's referral link produces a conversion. Joining costs
nothing, but it is a commitment in the creator's name to follow the brief, so the creator decides; you find, compare
and explain. Read the `clickambassador-api` skill for tokens and errors.

## 1. Know the creator

`profile.get` and `social_accounts.list` (platforms, verified or not, followers), `marketplace_preferences.get`
(favoured categories and platforms, pay floors), and `creator.campaigns.list` so you do not suggest what they are
already in. If the profile is thin or no account is verified, say that this limits what they qualify for and point
to `creator-profile-and-packages`.

## 2. Search

- `marketplace.recommendations.list`: up to 10 open campaigns the creator qualifies for and has not joined, best
  match first, with the real reasons each was picked.
- `marketplace.campaigns.search`: running public and application-based campaigns with what each pays and the
  creator's participation status if any. Filters: `q`, `type`, `platform`, `industry`, `compensationModel`,
  `minCpmCents`, `minCommissionBps`, `country`, `maxDurationDays`, `brandId`, `accessMode`, `availableOnly`, `sort`.
  It pages with `limit` and `offset` and answers `hasMore`. Invite-only campaigns are never listed here.
- Without a token: `public.campaigns.list`, `public.campaigns.get`, `public.companies.list`,
  `public.companies.get`, `public.industries.list`.
- Keep things for later with `favorites.add` (campaign or company; tells the business nothing) and
  `creator.saved_searches.create` (with `notify` for new matches).

## 3. Read the offer before recommending it

`creator.campaigns.get` is the full offer as this creator sees it: brief, pay, requirements, application questions,
perks, **whether they qualify and the reasons when not**. `creator.campaigns.assets.list` shows the source material.
For each campaign you put forward, tell the creator:

- What it pays, exactly as stated: CPM (cents per 1,000 qualified views), minimum qualifying views, tiers, caps per
  publication and per creator, bonuses; or the commission model, the conversion event and the attribution window.
- The hold period before earnings become withdrawable, and the remaining budget (earnings stop when it is used up).
- What the brief demands: required mentions and hashtags, prohibited claims, the disclosure they must include.
- The access mode and whether they qualify.

Do not project income. "24,000 qualified views at a 4.00 CPM earn 96.00" is arithmetic you can show; "you will
probably make 500 a month" is a guess about views nobody can know.

## 4. Join

| Access mode | What `creator.campaigns.join` does |
| --- | --- |
| Public | Active at once, or pending approval when the business reviews joiners. |
| Application | Applied, with `applicationNote` and `answers` to the campaign's questions (required ones must be answered). |
| Invite only | Only with an invitation; a pending invitation addressed to the creator is accepted by the same call. |

1. Dry run first: `creator.campaigns.join` with `dry_run=true` checks eligibility without applying. A `forbidden`
   lists the rules the creator does not meet; relay them, do not look for a way around them.
2. Draft the note and answers with the creator. `saved_answers.list` has their reusable answers. Write in their
   voice and only facts they gave you; the business reads this as the creator speaking.
3. Confirm, then call it for real. `socialAccountIds` picks which accounts to promote with (default: all theirs on
   the campaign's platforms). The business is notified. Pass an Idempotency-Key; the call is not idempotent.

**Invitation links** (the last part of an /invite/... address is the token): `creator.invitations.get` previews the
campaign, the business's message and the pay; `creator.invitations.accept` joins (dry run available; repeating it
returns the same participation). It is refused when the invitation expired, was revoked, or was sent to someone
else. To decline, do nothing. An invitation gives access to that campaign only.

## 5. Follow up

`creator.campaigns.list` groups everything: `clipping` and `ambassador` (accepted, running), `pendingApplications`,
`invitations` and `completed`. Decisions also arrive in `creator.notifications.list`.

| Status | Meaning |
| --- | --- |
| Invited | Not answered yet. |
| Applied / Pending approval | The business is reviewing. |
| Approved / Active | Accepted; the creator can start. |
| Suspended | Paused by the business or an administrator: no new work; recorded earnings unaffected unless separately reversed. |
| Rejected, Completed, Withdrawn | Declined; finished; left. |

`creator.participations.withdraw` leaves a campaign, withdraws an application or declines a listed invitation.
Earnings already recorded stay, but it cannot be undone except by joining again through the normal entry: confirm
first. A suspended participation cannot be withdrawn.

Once accepted: `creator-submit-clips` for clipping, `creator-referral-links` for ambassador campaigns.

## Operations

`profile.get`, `social_accounts.list`, `marketplace_preferences.get`, `marketplace.recommendations.list`,
`marketplace.campaigns.search`, `favorites.list`, `favorites.add`, `favorites.remove`,
`creator.saved_searches.list`, `creator.saved_searches.create`, `creator.saved_searches.update`,
`creator.saved_searches.delete`, `creator.campaigns.list`, `creator.campaigns.get`,
`creator.campaigns.assets.list`, `creator.campaigns.join`, `creator.participations.withdraw`,
`creator.invitations.get`, `creator.invitations.accept`, `saved_answers.list`, `creator.notifications.list`,
`public.campaigns.list`, `public.campaigns.get`, `public.companies.list`, `public.companies.get`,
`public.industries.list`.

MCP tools: `marketplace_campaigns_search`, `marketplace_recommendations_list`, `creator_campaigns_get`,
`creator_campaigns_join` (with `dry_run`), `creator_invitations_accept`.
CLI: `ca marketplace campaigns search --type clipping --platform tiktok --min-cpm-cents 300`,
`ca creator campaigns get <id>`, `ca creator campaigns join <id> --dry-run`.
