---
name: clickambassador-api
description: The Click Ambassador API model that every other Click Ambassador skill builds on. Use it whenever a task touches the Click Ambassador API, CLI (`ca`), SDKs or MCP server - choosing between them, tokens and scopes (ca_org_ business tokens, ca_cre_ creator tokens), error codes such as forbidden, conflict or rate_limited, idempotency keys, dry runs, pagination, money in cents, the daily spend cap, or finding which operation does something. Read it before the first Click Ambassador call in a session and when any call fails.
---

# Click Ambassador API model

Click Ambassador is a marketplace where businesses pay creators for clips (per verified view) and referrals (per
conversion). Everything either side can do in the dashboard is an **operation** with a stable dot-case id such as
`campaigns.publish` or `creator.publications.submit`. The same operation is reachable four ways:

| Surface | How an operation is named | Example |
| --- | --- | --- |
| MCP tool | id with dots as underscores | `campaigns_publish` |
| CLI | `ca` + id with spaces for dots | `ca campaigns publish <id>` |
| SDK | the id as a method path | `ca.campaigns.publish({ id })` |
| REST | method and path under `/api/v1` | `POST /api/v1/campaigns/{id}/publish` |

Pick the surface with [references/choosing-a-surface.md](references/choosing-a-surface.md). When you are connected
through the MCP server, prefer its tools: they carry the input schema, so you do not have to guess field names.

## Start every session the same way

1. Call `me.get` (`ca whoami`). It says which side the token is on (`business` or `creator`), which organization or
   creator it acts as, its scopes and its limits (daily spend cap, rate limit). Everything else follows from this:
   a business token cannot call creator operations and the other way round, and a missing scope is a `forbidden`
   you can predict before you try.
2. If you do not know which operation does something, look it up instead of guessing a name:
   `python3 scripts/find_operation.py <words>` searches the live index (no credentials), `ca ops <words>` does the
   same from the CLI, and the full catalogue is in `references/operations-business.md`,
   `references/operations-creator.md` and `references/operations-shared.md`.
3. No token yet? `ca login` (business) or `ca login --audience creator` runs the device flow: the person approves in
   a browser at https://clickambassador.com/device. Do not ask the person to paste a token into the chat; have them
   set `CLICKAMBASSADOR_API_KEY` or use `ca login`.

## The rules that keep calls safe

These are short here and exact in [references/api-model.md](references/api-model.md). Read that file before the
first mutating or money-moving call.

- **Money is integer cents** next to a currency. `amountCents: 50000` is 500.00. Convert when you talk to a person,
  never when you call the API, and never send a float.
- **Money-moving operations** (flag `moneyMovement`: `campaigns.fund`, `campaigns.refund`, `orders.place`,
  `orders.pay`, `orders.approve`, `participations.activity_bonus.pay`, `creator.payouts.request`) need the extra
  scope `money:write` and count against the token's daily spend cap. State the amount and get the person's explicit
  go-ahead in this conversation before each one.
- **Dry run first** where the operation supports it (`dry_run=true`, `--dry-run`, `dryRun: true`): the answer is what
  the real call would return and nothing changes. Asking for a dry run on an operation without the flag is a 422,
  never a real run.
- **Idempotency-Key on every mutation.** Reuse the same key when you retry the same request; a new key means a new
  action. The CLI, SDKs and MCP tools generate one, but only you know that two attempts are "the same request".
- **Destructive operations** (`*.delete`, `campaigns.cancel`, `campaigns.complete`, `tokens.revoke` and others
  flagged `destructive`) cannot be undone: confirm with the person first.
- **Never invent data.** `unsupported` (501) and null figures mean the platform cannot know; report that, do not
  estimate.
- **Some steps need a person in a browser**: paying at a `checkoutUrl`, Stripe onboarding, platform sign-in,
  approving a device login. Hand over the URL and wait; then read the status operation.

## When a call fails

Read `error.code`, not the status alone, and go to
[references/troubleshooting.md](references/troubleshooting.md): it lists, per code, what it means, whether a retry
is safe, and what to do next.

## Operations

`me.get`, `operations.list`, `tokens.list`, `tokens.create`, `tokens.revoke`, and the public marketplace reads that
need no token: `public.campaigns.list`, `public.campaigns.get`, `public.companies.list`, `public.companies.get`,
`public.creators.list`, `public.creators.get`, `public.packages.get`, `public.categories.list`,
`public.industries.list`, `public.levels.list`.

CLI: `ca login`, `ca whoami`, `ca ops`, `ca doctor`, `ca call me.get`.
