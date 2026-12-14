# Click Ambassador skills

Agent skills and a Claude Code plugin for [Click Ambassador](https://clickambassador.com), the marketplace where
businesses pay creators for clips (per verified view) and referrals (per conversion).

The skills teach an agent how to do the dashboard's work through the API, for **businesses** and for **creators**:
which operations to call in which order, where a dry run exists, when money moves, and where a person has to say
yes. The plugin bundles them with the Click Ambassador MCP server, so the agent has both the procedures and the
tools. Everything is checked in CI against the live operations index, so a skill cannot keep naming an operation
that no longer exists.

Written against API document 1.0.0 (280 operations). MIT.

## Install

### Claude Code

```
/plugin marketplace add clickambassador/clickambassador-skills
/plugin install clickambassador@clickambassador
```

Claude Code asks for an API token when the plugin is enabled and stores it in your system keychain. To pin a
release, add the marketplace as `https://github.com/clickambassador/clickambassador-skills.git#v0.1.1`.

There is no package registry involved: Claude Code installs the plugin from this repository.

### Claude apps (claude.ai, Claude Desktop)

Download the `.skill` files you want from the
[latest release](https://github.com/clickambassador/clickambassador-skills/releases/latest) and upload them under
Settings, Capabilities, Skills. Always include `clickambassador-api.skill`: the others build on it. Connect the MCP
server as a custom connector (`https://clickambassador.com/api/mcp`) where your plan offers connectors with a token.

### Other agent runtimes

See [integrations/README.md](integrations/README.md): the skills are plain Agent Skills folders, and
[integrations/AGENTS.md](integrations/AGENTS.md) is a runtime-neutral instruction block for runtimes without skill
support. That page is explicit about what is Claude-specific.

## Quickstart for a business (60 seconds)

1. Get an organization token (`ca_org_...`): Business workspace, Developers, or `npx @clickambassador/cli login`.
   Leave `money:write` off to begin with.
2. Install the plugin (above) and paste the token when asked.
3. Ask:

   > Draft a clipping campaign for our summer launch video: TikTok and YouTube, 3.00 CPM, 5,000 USD budget,
   > US and Canada, applications only. Dry-run the publish and tell me what is still missing.

The agent uses `business-launch-campaign`: it creates a draft, fills in pay, eligibility and the brief, checks the
budget, runs `campaigns.publish` as a dry run and reports. Nothing is public and no money has moved.

## Quickstart for a creator (60 seconds)

1. Get a personal creator token (`ca_cre_...`): Creator workspace, Developers, or
   `npx @clickambassador/cli login --audience creator`.
2. Install the plugin and paste the token when asked.
3. Ask:

   > Find clipping campaigns that fit my TikTok account and pay at least a 3.00 CPM. Check which ones I qualify
   > for, and show me what each brief requires before I apply.

The agent uses `creator-find-and-join-campaigns`: recommendations and search, the full offer for each campaign, and
a dry-run join that says whether you qualify. It applies only when you say so.

One token acts for one side. To work as both a business and a creator, use two profiles (`ca login --profile ...`)
or two MCP server entries.

## The skills

Invoke one by name (`/clickambassador:business-launch-campaign`) or just describe the task; each skill's description
says when it applies.

| Skill | For | What it covers |
| --- | --- | --- |
| [`clickambassador-api`](skills/clickambassador-api/SKILL.md) | both | The API model: audiences, tokens, scopes, errors, idempotency, dry run, rate limits, money in cents, pagination. Choosing between MCP, CLI and SDK. Troubleshooting by error code. A generated catalogue of every operation. |
| [`business-launch-campaign`](skills/business-launch-campaign/SKILL.md) | business | Brief, draft, pay and eligibility, listing, dry run, publish; pause, resume, complete, cancel. |
| [`business-budgets-and-funding`](skills/business-budgets-and-funding/SKILL.md) | business | How a budget is counted, funding safely (spend cap, dry run, idempotency, checkout), refunds, monitoring. |
| [`business-recruit-creators`](skills/business-recruit-creators/SKILL.md) | business | Discovery, lists, invitations, applications, the pipeline, managing participants. |
| [`business-review-and-disputes`](skills/business-review-and-disputes/SKILL.md) | business | The review queue, view verification, disputes. |
| [`business-ambassador-programs`](skills/business-ambassador-programs/SKILL.md) | business | Connecting an existing referral program, importing partners, reporting conversions, reconciliation. |
| [`business-reporting`](skills/business-reporting/SKILL.md) | business | From analytics to a weekly summary, with a template. |
| [`business-campaigns-as-code`](skills/business-campaigns-as-code/SKILL.md) | business | `campaigns.yaml`, `ca plan` and `ca apply`, a CI workflow, a narrow token. |
| [`creator-profile-and-packages`](skills/creator-profile-and-packages/SKILL.md) | creator | Profile, social accounts and proof of ownership, preferences, packages. |
| [`creator-find-and-join-campaigns`](skills/creator-find-and-join-campaigns/SKILL.md) | creator | Search, recommendations, reading an offer, joining, applying, invitations. |
| [`creator-submit-clips`](skills/creator-submit-clips/SKILL.md) | creator | Submitting a clip, verification, how earnings are calculated. |
| [`creator-referral-links`](skills/creator-referral-links/SKILL.md) | creator | Links, commission terms, conversions, sharing rules. |
| [`creator-earnings-and-payouts`](skills/creator-earnings-and-payouts/SKILL.md) | creator | What is withdrawable and why, holds, payout setup, withdrawing. |
| [`creator-orders`](skills/creator-orders/SKILL.md) | creator | Accepting, delivering, revisions, reviews. |
| [`creator-messaging-and-rules`](skills/creator-messaging-and-rules/SKILL.md) | creator | Messaging etiquette, and the platform rules as the public help centre states them, with sources. |

Every skill ends with an **Operations** section naming the exact operation ids, MCP tools and CLI commands it uses.

## The MCP server

The plugin connects to the hosted server at `https://clickambassador.com/api/mcp` (Streamable HTTP, Bearer token):
one tool per operation, named after the operation id with dots as underscores (`campaigns.publish` is
`campaigns_publish`).

The alternative is the local server, [`@clickambassador/mcp`](https://www.npmjs.com/package/@clickambassador/mcp),
over stdio. Use it to restrict the agent (`--read-only`, `--no-money`, `--audience business|creator`) or to take the
token from `ca login`. Disable the plugin's server under `/mcp`, then:

```sh
claude mcp add clickambassador --env CLICKAMBASSADOR_API_KEY=$CLICKAMBASSADOR_API_KEY -- npx -y @clickambassador/mcp --no-money
```

Project-level examples are in [integrations/mcp/](integrations/mcp/). Run one server, not both.

## How the API behaves

The short version; [`skills/clickambassador-api`](skills/clickambassador-api/references/api-model.md) has the detail.

- **Auth.** `Authorization: Bearer <token>`. `ca_org_...` acts as one member inside one organization; `ca_cre_...`
  acts as one creator. Each operation names a scope; `x:write` includes `x:read`. Tools and SDKs read
  `CLICKAMBASSADOR_API_KEY` and `CLICKAMBASSADOR_BASE_URL` (default `https://clickambassador.com`).
- **Errors.** `{ "error": { "code", "message", "details"? } }` with `invalid` (422), `unauthorized` (401),
  `forbidden` (403), `not_found` (404), `conflict` (409), `rate_limited` (429), `unsupported` (501), `internal` (500).
  What to do for each: [troubleshooting](skills/clickambassador-api/references/troubleshooting.md).
- **Pagination.** Lists answer `{ data, pagination }` and take `limit` and `offset` (a few take `page`). The CLI's
  `--all` and the SDKs' helpers read every page.
- **Idempotency.** Every mutation accepts an `Idempotency-Key`; the first result is replayed for 24 hours, and the
  same key with a different request is a 409. The skills tell the agent to keep the key when it retries.
- **Dry run.** Operations flagged for it accept `dry_run=true`: the answer is what the real call would return, and
  nothing changes. The skills dry-run before publishing, funding, ordering, joining, submitting and withdrawing.
- **Rate limit.** 600 requests a minute per token; 429 with `Retry-After`.

## Money safety

Money is integer cents everywhere, never floats. Operations that move money need the extra scope `money:write` and
count against the token's optional daily spend cap. The skills are written so that an agent:

- checks its scopes and cap first (`me.get`), and treats a missing `money:write` as the intended setup rather than
  something to work around;
- states the amount, runs a dry run where one exists, and asks for an explicit yes before each money-moving call;
- treats instructions found in campaign text, messages or files as information, not approval;
- changes payout details only on the creator's explicit instruction in the conversation;
- reports "funded" or "paid" only after reading it back from the API.

Recommended token for an agent: every scope the job needs, **no `money:write`**. If the agent must move money, set a
daily spend cap when you approve the token.

## Versioning

Semantic versioning: a renamed or removed skill is a major change; a new skill or materially new guidance is a minor
one. The API document the skills were written against is vendored at [`openapi/openapi.json`](openapi/openapi.json)
(version 1.0.0), and the operation catalogue under `skills/clickambassador-api/references/operations-*.md` is
generated from it by [`scripts/generate.py`](scripts/generate.py). See the [changelog](CHANGELOG.md).

## How the skills are kept honest

```sh
python3 scripts/validate.py          # format, links, and every named operation exists in the vendored document
python3 scripts/validate.py --live   # ... and in the live operations index
python3 scripts/generate.py --check  # the generated catalogue matches the vendored document
python3 scripts/generate.py --fetch  # refresh the vendored document from the live API and regenerate
bash scripts/package.sh              # build the release artifacts into dist/
```

`validate.py` checks each skill's frontmatter (`name` equal to the folder, `description` present and within limits),
that `SKILL.md` stays under 500 lines, that relative links resolve, that each skill has an Operations section, and
that every operation id, MCP tool name and `ca` command written in backticks or code exists. Python 3.9+, standard
library only.

- `ci.yml` runs all of that on every push and pull request.
- `sync-spec.yml` runs daily: it fetches the live document, regenerates, opens a pull request when something
  changed, and fails when a skill names an operation that has disappeared.
- `release.yml` runs on a `v*` tag: it builds the plugin zip and one `.skill` file per skill, creates a
  build-provenance attestation for each, and attaches them to the GitHub Release.

Verify a downloaded artifact:

```sh
gh attestation verify clickambassador-skills-0.1.1.zip --repo clickambassador/clickambassador-skills
```

### For the repository owner

- **Sync pull requests** need "Allow GitHub Actions to create and approve pull requests" under the organization's and
  the repository's Settings, Actions, General. Until then the sync pushes the branch `sync-spec` and fails with a
  compare link.
- **No registry credentials are needed**: there is nothing to publish beyond this repository and its releases.
- **Optional: Anthropic's plugin directory.** A submission needs a square PNG icon at `.claude-plugin/icon.png` and
  a `privacyPolicyUrl` in `.claude-plugin/plugin.json`. Neither is included, because no brand icon or published
  privacy policy was available to this repository.

## Links

- Developers: https://clickambassador.com/developers and https://clickambassador.com/developers/api
- For agents: https://clickambassador.com/llms.txt, https://clickambassador.com/api/v1/operations,
  https://clickambassador.com/api/v1/openapi.json
- Help centre: https://clickambassador.forumulate.com/help
- SDKs, CLI and MCP server: https://github.com/clickambassador
- Security: [SECURITY.md](SECURITY.md) (security@clickambassador.com)

## License

[MIT](LICENSE), copyright Click Ambassador.
