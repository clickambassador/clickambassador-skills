# Platform rules for creators, with sources

Everything below is quoted or closely paraphrased from Click Ambassador's public help centre
(https://clickambassador.forumulate.com/help, index for agents at https://clickambassador.forumulate.com/help/llms.txt)
and the API reference (https://clickambassador.com/developers/api), as read on 2026-12-12. Nothing here is added
from general knowledge. The help centre refers to three binding documents: the Terms of Service, the Acceptable Use
Policy and the Creator Earnings and Payout Terms. Where they say more, or differ, they win. For anything not
covered, the help centre says to use the Help button in the app to reach support.

## Content and disclosure

- "Read the campaign's creative brief ... It lists the source content, required brand mentions and hashtags,
  prohibited claims, and the disclosure you must include. A clip that ignores the brief can be rejected."
  (help: Clipping: submit a publication)
- "Use the campaign's promotional material and include the disclosure it requires." (help: Ambassador campaigns)
- "Each URL can be submitted once. If the same link was already submitted, you are told so instead of creating a
  duplicate." (help: Clipping: submit a publication). The API: the link must "belong to the chosen account" and
  "can be submitted only once by anyone" (`creator.publications.submit`).

## Views

- "Views are read from the platform where it gives us access, or from evidence checked by a reviewer. We do not
  guess: if a count cannot be verified it is not paid on." (help: Clipping: submit a publication)
- "The platform watches for signals such as sudden view spikes, duplicate submissions, self-referrals and duplicate
  conversions, and routes them to review. Earnings under review can be held until the review ends."
  (help: Review publications and handle problems)
- Businesses can dispute when they "believe views are artificial, a submission is invalid, a conversion is
  ineligible or campaign rules were broken". (same page)

## Referral links

- "Not allowed: Referring yourself, buying through your own link, paying people to click, and bidding on the
  brand's name in ads unless the campaign allows it. See the Acceptable Use Policy." (help: Ambassador campaigns)
- A refunded conversion: "The commission is reversed. If it was already paid out, the amount is deducted from your
  next payout." (same page)

## Holds, reversals and adjustments

- "A hold gives time to catch fake views and refunded sales before money leaves the platform. ... An earning flagged
  for review can be held longer while it is checked." (help: Earnings and payouts)
- Reversed: "Cancelled, for example invalid views or a refunded sale." "If an earning is reversed after it was
  already paid, a negative row is added and is deducted from your next payout." (same page)

## Trust profile

- Businesses see "which social accounts you have proven you own, how many campaigns you have taken part in and
  completed, how many of your publications were approved, your view and conversion results, any policy
  violations." (help: Create your creator profile). The API counts "confirmed policy violations"
  (`profile.trust.get`).
- "Follower counts read from a platform are marked as verified. Counts you typed in yourself are marked as
  self-reported." (same page)

## Suspension

- Participation status Suspended: "The business or an administrator paused your participation. You cannot submit
  new work; earnings already recorded are unaffected unless they are separately reversed."
  (help: Find and join a campaign)
- From the business side: "What they already earned under the campaign's rules remains payable unless it is
  reversed through review or a dispute." (help: Review publications and handle problems)
- The API refuses these for a suspended creator: joining a campaign (`creator.campaigns.join`), sending messages
  (`creator.messages.send`), requesting a payout (`creator.payouts.request`). A suspended participation cannot be
  withdrawn (`creator.participations.withdraw`). `profile.get` includes the creator's suspension state.
- The help centre does not publish a list of what leads to an account suspension. Do not state one.

## Messaging

- A creator may write to a company "only once there is something between them: a participation or invitation in
  one of its campaigns, an order, or a thread the company started" (`creator.conversations.open`).
- Reporting a conversation is "for abuse, spam or pressure to work outside the platform"
  (`creator.conversations.report`); the business-side operation names "attempts to move payment off the platform".
- Messages are refused "when the company blocked the creator, the creator blocked the thread or is suspended, or
  after 20 messages a minute" (`creator.messages.send`).

## Fair treatment of creators

- "Judge clips against the brief you published. Rejecting work that follows the brief, to avoid paying for it, is a
  breach of the Terms of Service." (help: Review publications and handle problems)
- Creators can dispute missing views, a rejected publication, an incorrect commission, and a missing or failed
  payment. Outcomes: Open, Under review, Upheld ("The correction, for example a ledger adjustment, is made and
  linked to the dispute"), Denied. "Every decision and adjustment is recorded in an audit trail." (help: Open a
  dispute)

## Accounts

- An account is proven by a code in its bio, or by manual review of that code by an administrator. "An unproven
  account can still be listed on your profile, but campaigns that require a verified account will not accept it."
  (help: Connect your social accounts)
- An account another creator has verified cannot be added (`social_accounts.add` answers 409).
