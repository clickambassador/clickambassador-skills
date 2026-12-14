# The API model in detail

Contents: [Audiences and tokens](#audiences-and-tokens) · [Scopes](#scopes) · [Money](#money) ·
[Idempotency](#idempotency) · [Dry run](#dry-run) · [Flags](#flags) · [Pagination](#pagination) ·
[Rate limit](#rate-limit) · [Responses](#responses) · [Device login](#device-login)

Source of truth: https://clickambassador.com/api/v1/openapi.json (OpenAPI 3.1) and
https://clickambassador.com/api/v1/operations (compact index, no credentials). Human docs:
https://clickambassador.com/developers and https://clickambassador.com/llms.txt.

## Audiences and tokens

| Token | Acts as | Operations |
| --- | --- | --- |
| `ca_org_...` organization token | one member inside one organization, with that member's role | `business` and shared |
| `ca_cre_...` personal creator token | one creator | `creator` and shared |
| none | nobody | `public.*` reads and `operations.list` |

- Send it as `Authorization: Bearer <token>`. SDKs, CLI and the local MCP server read `CLICKAMBASSADOR_API_KEY`; the
  base URL comes from `CLICKAMBASSADOR_BASE_URL` (default `https://clickambassador.com`).
- A token never reaches outside its organization or creator. Anything it may not see answers `not_found`, not
  `forbidden`, so a 404 on an id you believe exists usually means "wrong token", not "deleted".
- An organization token is also limited by its holder's role (owner, admin, campaign_manager, recruiter, analyst,
  finance, viewer). A scope the role cannot use still answers `forbidden`.
- `tokens.create` mints a narrower token for another agent: only scopes the caller holds, never outliving the caller,
  and a caller with a daily cap cannot grant money movement. The secret is shown once. `tokens.revoke` ends a token.
- Treat tokens as secrets: never print them, write them into files that get committed, or put them in URLs.

## Scopes

`<resource>:read` and `<resource>:write`; write includes read; `*` is everything on the token's side. Each row of the
operation catalogue names the scope it needs. `me.get` lists the token's scopes.

`money:write` is separate and additional: every operation flagged `moneyMovement` needs its own scope **and**
`money:write`. A token created with `ca login` and no `--scopes` has every scope of its side except `money:write`,
which is the right default for an agent.

## Money

- Integer cents with a currency, everywhere (`budgetCents`, `amountCents`, `cpmCents`). Rates are basis points
  (`rateBps: 2000` is 20%).
- The **daily spend cap** (`dailySpendCapCents`, per UTC day, optional per token) is counted when a money-moving call
  starts a payment. Passing it answers `forbidden`. Refunds to the business count nothing but still need
  `money:write`.
- A business pays creator earnings plus a platform fee on top (10% standard; the organization's own rate is on
  `organization.get` and `earnings.list` in basis points). The fee is not taken out of what creators are promised.
- Many payments finish in a browser: the answer carries a `checkoutUrl` and the money counts only once the payment is
  confirmed. Do not report "funded" until the follow-up read says so.

## Idempotency

- Every mutating call accepts an `Idempotency-Key` header (MCP: `idempotency_key`; CLI: `--idempotency-key`; SDKs: an
  option). The first result is stored and replayed for 24 hours with `Idempotency-Replayed: true`.
- The same key with a different request is a `conflict` (409). A failed call stores nothing, so it can be retried
  with the same key.
- CLI, SDKs and MCP generate a key when you give none. That protects a transport-level retry, not you calling the
  tool a second time: when you repeat an action because you are unsure the first attempt landed, pass the same key
  you used before (so choose and remember one for anything that moves money or sends a message).
- Operations flagged `idempotent` land on the same state when repeated, key or no key.
- Responses that hold a secret (`tokens.create`, `campaigns.conversion_secret.rotate`) are never stored: a repeated
  key answers 409 instead of replaying. List and revoke rather than retry blindly.
- Some operations carry their own key in the body: `orders.place` (`orderKey`) and `conversions.report` (`eventId`).

## Dry run

Operations flagged `dryRun` accept `dry_run=true`: the handler runs in a transaction that is rolled back, effects
outside the database are skipped, and the answer is what the real call would return, with status 200 and
`X-Dry-Run: true`. Today: most business write operations (`campaigns.create`, `campaigns.update`,
`campaigns.publish`, `campaigns.fund`, `campaigns.terms.update`, `orders.place`, ...) and, for creators,
`creator.campaigns.join`, `creator.invitations.accept`, `creator.publications.submit`, `creator.payouts.request`.
Not `campaigns.refund`. The catalogue is authoritative; a dry run of anything else is a 422.

## Flags

| Flag | Meaning for an agent |
| --- | --- |
| `mutates` | Changes something. Sends an Idempotency-Key; one audit row per call. |
| `idempotent` | A blind retry is safe. |
| `destructive` | Deletes or irreversibly ends something. Confirm with the person. |
| `moneyMovement` | Needs `money:write`, counts against the cap. Confirm the amount with the person. |
| `dryRun` | Accepts `dry_run=true`. |

## Pagination

Most lists answer `{ data: [...], pagination: { limit, offset, total } }` and take `limit` and `offset`. Three
variants exist, and the SDK and CLI helpers (`--all`, `paginate`, async iteration) hide them:

- `{ limit, offset, hasMore }` where a total is not cheap (`marketplace.campaigns.search`, `creator.ledger.list`,
  `creator.disputes.list`).
- `{ page, pageSize, hasMore }` on `public.campaigns.list`, `public.companies.list`, `public.creators.list` (send
  `page`). `creators.search` takes `page` and `pageSize` too.
- No pagination at all on small lists (`brands.list`, `members.list`, `rules.list`, ...), and a few lists are capped
  at "the latest N" (their summary says so).

When you total or summarise, make sure you have read every page first, or say that the figure covers only one page.

## Rate limit

600 requests a minute per token, with `RateLimit-*` headers; beyond it `rate_limited` (429) with `Retry-After`. The
CLI and SDKs wait and retry reads and keyed mutations. `messages.send` and `creator.messages.send` have their own
limit of 20 messages a minute per sender.

## Responses

- Success: `{ data }` or `{ data, pagination }`, sometimes with extra top-level totals.
- Failure: `{ "error": { "code", "message", "details"? } }`; for `invalid`, `details` is `[{ path, message }]`.
- `analytics.campaign.get` and `analytics.organization.get` answer CSV when asked with `Accept: text/csv` (CLI:
  `--csv`).
- Timestamps are ISO 8601 UTC; analytics `from` and `to` are calendar days in UTC, both included.

## Device login

`POST /api/v1/auth/device/code` then poll `POST /api/v1/auth/device/token` (RFC 8628 shape, OAuth error format, not
the API envelope). The person approves at https://clickambassador.com/device. `ca login` does all of it and stores the
token readable by the user only. The approver chooses the daily cap on the approval page.
