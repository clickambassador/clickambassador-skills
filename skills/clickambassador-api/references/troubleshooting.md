# Troubleshooting by error code

Every failure is `{ "error": { "code", "message", "details"? } }`. The `message` is written to be shown to a person;
quote it. First check for any failure: `ca doctor` (reachability, clock, token, scopes, money limits, rate limit) or
`me.get`.

| Code | Status | CLI exit | Retry? |
| --- | --- | --- | --- |
| `invalid` | 422 | 6 | No. Fix the input. |
| `unauthorized` | 401 | 3 | No. Fix the token. |
| `forbidden` | 403 | 4 | No. Needs a person. |
| `not_found` | 404 | 5 | No. |
| `conflict` | 409 | 7 | Only after reading the current state. |
| `rate_limited` | 429 | 8 | Yes, after `Retry-After`. |
| `unsupported` | 501 | 9 | No. |
| `internal` | 500 | 1 | Yes for reads and keyed mutations, with the same Idempotency-Key. |

## invalid (422)

- `details` is `[{ path, message }]`: fix exactly those fields. Common causes: dollars sent where cents are expected,
  a float, a missing required field, an id that is not a UUID, an enum value spelled differently.
- The domain refused the input: `campaigns.publish` lists what the draft still lacks; `campaigns.compensation.describe`
  lists what the commission configuration is missing.
- `dry_run=true` on an operation that has no dry run. Check the `dryRun` flag in the catalogue.

## unauthorized (401)

No token, or one that is unknown, revoked or expired. Check that `CLICKAMBASSADOR_API_KEY` is set in the process that
makes the call (an MCP server started before the variable was exported does not see it), that the right CLI profile
is selected (`ca profiles`), and that the token was not revoked or its holder removed from the organization. Fix:
`ca login` again. Do not ask the person to paste a token into the conversation.

## forbidden (403)

Read the message; it is one of:

- **Missing scope.** Compare the operation's scope in the catalogue with `me.get`. A new token is needed
  (`ca login --scopes ...`); scopes cannot be added to an existing one.
- **`money:write` missing** on a money-moving operation. This is deliberate on most agent tokens. Tell the person
  what you wanted to do and the amount; they either do it in the dashboard or issue a token that can.
- **Daily spend cap reached** (per UTC day). Do not split the amount or switch tokens to get around it; report it.
- **Wrong audience**: a business token on a creator operation or the reverse.
- **Role too low**: the token holder's organization role does not allow it (for example funding needs finance, owner
  or admin).
- **Creator does not qualify** for a campaign (`creator.campaigns.join`): the reasons are listed; relay them.

## not_found (404)

The thing does not exist **or belongs to another organization or creator**. Check which organization or creator the
token acts as (`me.get`), then that the id is the right kind (a participation id is not a campaign id; an invitation
`token` is not an invitation id). List the parent to find the right id rather than guessing.

## conflict (409)

- **The state machine refused.** Read the current status first (`campaigns.get`, `orders.get`, ...), then choose the
  operation that fits it. Examples: `campaigns.update` on a running campaign (pause it first), `campaigns.resume` on
  anything not paused, `orders.approve` on an order that is not `delivered`, a second review or dispute for the same
  record, a clip URL that was already submitted, a username that is taken.
- **Idempotency-Key reused for a different request.** Use a new key for a new action; keep the old key only for an
  exact retry.
- **A sensitive result cannot be replayed** (`tokens.create`, `campaigns.conversion_secret.rotate`): the first call may
  have succeeded. List (`tokens.list`) before trying again.

## rate_limited (429)

Wait `Retry-After` seconds; the CLI and SDKs do this for you. If it keeps happening, you are polling too hard: read
lists with larger `limit`, use `after` on conversation reads, and space polling of payment or verification status by
tens of seconds.

## unsupported (501)

The platform cannot do it: a social platform that cannot be read or is not configured for sign-in
(`social_accounts.connect.start`, `social_accounts.verification.check`), Stripe not configured
(`payout_account.onboarding.start`). There is no workaround through the API; say so, and offer the documented
alternative (bio code instead of sign-in, manual review by an administrator). Never fill the gap with an estimate.

## internal (500)

A bug on the platform's side. Retry once with the same Idempotency-Key. If it repeats, stop, and report the
operation id, the time and the request id (the CLI prints `requestId`) to support@clickambassador.com.

## Not an API error

- **`checkoutUrl` returned, budget unchanged**: a person has not paid yet. That is the expected state.
- **A number is null or "unknown"**: the source platform does not report it. It is not zero.
- **CLI exit 11**: a destructive or money-moving command needs `--yes` when no terminal is attached. Add it only
  after the person approved that exact action.
- **MCP tool missing**: the local server hides tools the token's scopes do not allow, and `--read-only` /
  `--no-money` hide more. Check `me.get`.
