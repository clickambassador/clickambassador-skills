---
name: business-recruit-creators
description: Find, shortlist, invite and approve creators for a Click Ambassador campaign and keep the recruiting pipeline up to date. Use it whenever a business wants to search or discover creators, build or manage creator lists, save searches, send, resend or revoke invitations (to creators, an email address or an open link), review, approve or reject applications, suspend or reinstate a participant, agree custom pay with one creator, or see the recruiting pipeline. Needs an organization token (ca_org_).
---

# Recruit and review creators

Recruiting runs discovery, then a shortlist, then invitations or applications, then approval. All of it is free; money
is owed only when an accepted creator earns. Read the `clickambassador-api` skill for tokens and errors. The token
holder needs the recruiter role or higher; approving participants needs campaign manager or higher.

## 1. Discover

- `creators.search` filters by `platform`, `category`, `country`, `language`, `minFollowers`, `maxFollowers`,
  `verified`, `verifiedFollowersOnly`, `minVerifiedViews`, `minCompletedCampaigns`, `username`. It pages with `page`
  and `pageSize`. Each result shows where the creator stands in this organization's pipeline.
- `creators.get` shows one creator's public profile, social accounts, **trust facts counted from records** (verified
  accounts, completed campaigns, approval rate, confirmed policy violations) and the organization's own history with
  them. `profile` is null for a suspended creator.
- Judge on verified facts. Follower counts are labelled platform-verified or self-reported, and an unknown figure is
  unknown, not zero. Say which is which when you present a shortlist; do not rank on self-reported numbers as if
  they were verified.
- `saved_searches.create` stores filters, optionally with notifications when new creators match (at most 20 per
  member). `public.creators.list` and `public.creators.get` browse the public directory without a token.

## 2. Shortlist

- `creator_lists.create`, then `creator_lists.members.add` per creator. `creator_lists.get` returns the members'
  ids, which is exactly what an invitation takes. `creators.save` puts someone on the organization's Saved list.
- Notes, tags, source and preferred compensation: `creators.notes.update`. They are private to the organization and
  the creator never sees them. Keep them factual and professional anyway.
- `creators.pipeline.set` moves a creator between prospect, contacted, interested, invitation_sent, registered,
  application_received, approved, active, inactive. Invitations, applications and approvals advance it on their
  own; set it by hand only for what the platform cannot see (for example "contacted by email").
  `pipeline.get` is the whole board.

## 3. Invite

`invitations.create` takes a `campaignId` and one `target`:

- `{ "kind": "creators", "creatorIds": [...] }`: up to 500 creators, each notified. Those already invited or
  participating are skipped and listed in `skippedCreatorIds`.
- `{ "kind": "email", "email": "..." }`: one address; the person registers through the link and is attached to the
  campaign.
- `{ "kind": "open" }`: a link anyone can accept (the campaign's requirements still apply).

Optional `message` and `expiresAt`. Before sending, show the person who will be invited and the message: an
invitation is outreach in the business's name and cannot be unsent, only revoked (`invitations.revoke`) while
pending. It is not idempotent, so pass an Idempotency-Key. `invitations.list` shows status; `invitations.resend`
nudges a pending or expired one. The `token` in an invitation is the secret part of its link: do not post it
anywhere but to the invited person.

An invitation gives access to that campaign only. It never makes the creator a member of the organization.

Moving from another referral tool? `campaigns.program.import_partners` invites a whole partner export and keeps
their codes; see `business-ambassador-programs`.

## 4. Review applications

1. `participations.list` with `campaignId` and status `applied` or `pending_approval`.
2. For each applicant, `creators.get`, and compare with the campaign's eligibility and brief (`campaigns.get`).
3. Present a recommendation per applicant with the facts behind it. Unless the person has given a standing rule
   ("approve everyone with a verified account over 10k"), let them decide.
4. `participations.approve` or `participations.reject` (with a `note` the creator reads: be specific and polite;
   `replies.list` has the organization's saved replies). Both are idempotent.
5. A standing rule belongs in the platform, not in your loop: `rules.create` with trigger `auto_approve`
   (`minFollowers`, `requireVerifiedAccount`).

From approval on, what the creator earns is charged to the campaign budget.

## 5. Manage participants

- `participations.suspend` (reason shown to the creator) stops new submissions and earnings; what they earned stays
  owed. `participations.reinstate` undoes it. Suspending is not a way to avoid paying for valid work.
- `participations.complete` closes one creator's work for good; both sides can then review each other
  (`reviews.create`).
- `participations.tags.set` replaces private labels. `participations.terms.set` agrees different pay with one
  creator from now on (or `terms: null` to return to campaign terms): a money commitment, confirm it.
- Talk to creators with `conversations.start` and `messages.send`. Keep payment on the platform.

## Operations

`creators.search`, `creators.get`, `creators.notes.update`, `creators.pipeline.set`, `creators.save`,
`creators.saved.list`, `pipeline.get`, `creator_lists.list`, `creator_lists.create`, `creator_lists.get`,
`creator_lists.rename`, `creator_lists.delete`, `creator_lists.members.add`, `creator_lists.members.remove`,
`saved_searches.list`, `saved_searches.create`, `saved_searches.update`, `saved_searches.delete`,
`invitations.list`, `invitations.create`, `invitations.revoke`, `invitations.resend`, `participations.list`,
`participations.approve`, `participations.reject`, `participations.suspend`, `participations.reinstate`,
`participations.complete`, `participations.tags.set`, `participations.terms.set`, `rules.create`, `replies.list`,
`campaigns.get`, `conversations.start`, `messages.send`, `reviews.create`, `public.creators.list`,
`public.creators.get`.

Also there: `creators.similar` (creators like one you name), `participations.shortlist.set`, `invitations.stats`,
`rate_cards.list` and `rate_cards.save` (terms to approve with), `creator_fields.list` and `creator_fields.set` (the
organization's own fields; the body is `definitions`), `creator_tasks.create`, `creators.export`, `creators.import`.

MCP tools: `creators_search`, `invitations_create`, `participations_approve`, and the others by the same rule.
CLI: `ca creators search --platform tiktok --min-followers 10000 --verified`,
`ca participations list --campaign-id <id> --status applied`, `ca participations approve <id>`.
