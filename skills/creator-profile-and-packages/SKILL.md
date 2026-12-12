---
name: creator-profile-and-packages
description: Set up and maintain a creator's Click Ambassador profile - username, bio, categories, creator types, portfolio, social accounts and proof of ownership (bio code or platform sign-in), marketplace preferences, saved application answers, notification preferences, and the fixed-price packages businesses can order. Use it whenever a creator wants to get started on Click Ambassador, complete or improve their profile, connect or verify a TikTok, Instagram, YouTube, Facebook or X account, understand their trust profile, or create, price, edit, pause or remove a package. Needs a personal creator token (ca_cre_).
---

# Creator profile and packages

The profile is what businesses see when they review an application or search for creators to invite, and the social
accounts on it are what clips are submitted from. A complete, verified profile is the difference between qualifying
for a campaign and being told which rule you miss. Read the `clickambassador-api` skill for tokens and errors.

Write only what the creator told you. A bio, a follower count or a portfolio item you made up would misrepresent
them to businesses, and self-reported numbers are labelled as such anyway.

## 1. See where things stand

`profile.get` (everything, including what the public page hides: listing consent, payout readiness, suspension,
each social account with its verification state), `profile.trust.get` (the facts businesses see: verified accounts,
followers by how they were verified, campaigns joined and completed, publication approval rate, verified views,
approved conversions, confirmed policy violations) and `social_accounts.list`.

Then tell the creator what is missing, in order of effect: a verified social account, country and languages,
categories, creator types, bio and image, portfolio, payout setup (see `creator-earnings-and-payouts`).

## 2. Edit the profile

`profile.update` changes only the fields sent: `username` (3 to 30 lowercase letters, numbers, underscores; taken or
reserved answers 409 or 422), `displayName`, `bio`, `headline`, `location`, `country` (ISO 3166-1 alpha-2),
`languages`, `categories` (names from `public.categories.list`), `creatorTypes` (clipper, influencer, affiliate,
ambassador, ugc, publisher: pick every one that fits; types help campaigns find the creator and never stop them
joining another kind), `preferredPlatforms`, `availability` (open, limited, unavailable), `links`, `avatarUrl` and
`coverUrl` (https addresses; files cannot be uploaded through the API).

`listedPublicly` controls whether the creator is in the public directory. Changes show on the public page at once,
so read the new text back to the creator before sending, and change `listedPublicly` only when they ask.

Portfolio: `profile.portfolio.replace` sets the whole list (up to 12) in order; items left out are removed, so read
`profile.portfolio.list` first and send everything that should stay.

## 3. Add and prove social accounts

1. `social_accounts.add` with `platform` and `account` (handle or profile URL). Ownership starts unproven; a
   `followers` number given here is self-reported. An account another creator has verified answers 409.
2. Prove it, one of:
   - **Bio code** (works for every platform): `social_accounts.verification.start` issues a code (each call voids
     the last). The creator pastes it into the account's public bio and saves. Then
     `social_accounts.verification.check`: true proves ownership and replaces the self-reported follower count with
     the platform's own; false means the code is not visible yet (wait a minute, try again); `unsupported` means the
     platform cannot be read and the code stays for an administrator to review. The code can be removed after it
     passes.
   - **Platform sign-in**: `social_accounts.connect.start` returns a URL the creator must open in a browser where
     they are signed in to Click Ambassador. You cannot finish this step for them; it expires after a few minutes.
     Afterwards `social_accounts.list` shows the account connected. It answers `unsupported` for a platform that is
     not configured (today sign-in is available for YouTube); use the bio code instead.
3. An unproven account can stay on the profile, but campaigns that require a verified account will not accept it.

`social_accounts.remove` deletes an account with its verification; publications already submitted from it stay.
Confirm first: adding it again starts unverified.

## 4. Preferences that save time

- `marketplace_preferences.update` (categories, platforms, pay floors in cents and basis points, weekly digest)
  steers recommendations. It replaces the whole set: read `marketplace_preferences.get` first.
- `saved_answers.create` stores reusable application answers (up to 20) for `creator-find-and-join-campaigns`.
- `creator.notification_preferences.update` switches notification types per channel.

## 5. Packages

A package is a fixed-price offer businesses can order from the creator's public profile (see `creator-orders` for
what happens after an order).

- `packages.create`: `title`, `description` (what the buyer receives), optional `platform`, and one to three
  `tiers`, each with a name, a price in cents (at least 500, which is 5.00), delivery days and included revisions.
  At most 6 packages. The platform fee is added on top for the buyer; the creator receives the tier price.
- Agree prices and delivery times with the creator. A delivery time is a commitment: accepting an order sets the due
  date from it.
- `packages.update` replaces the whole package (read `packages.list` first); orders already placed keep the terms
  they were placed with. `active: false` pauses sales. `packages.delete` removes it for good; prefer pausing.
- `public.packages.get` shows a package as buyers see it.

## Operations

`profile.get`, `profile.update`, `profile.trust.get`, `profile.portfolio.list`, `profile.portfolio.replace`,
`social_accounts.list`, `social_accounts.add`, `social_accounts.remove`, `social_accounts.verification.start`,
`social_accounts.verification.check`, `social_accounts.connect.start`, `marketplace_preferences.get`,
`marketplace_preferences.update`, `saved_answers.list`, `saved_answers.create`, `saved_answers.update`,
`saved_answers.delete`, `creator.notification_preferences.get`, `creator.notification_preferences.update`,
`packages.list`, `packages.create`, `packages.update`, `packages.delete`, `public.categories.list`,
`public.packages.get`, `public.creators.get`, `public.levels.list`.

MCP tools: `profile_get`, `profile_update`, `social_accounts_add`, `social_accounts_verification_start`,
`social_accounts_verification_check`, `packages_create`.
CLI: `ca login --audience creator`, `ca profile get`, `ca social-accounts list`,
`ca social-accounts add --platform tiktok --account @handle`, `ca packages list`.
