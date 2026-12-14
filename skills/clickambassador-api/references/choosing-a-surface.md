# MCP, CLI or SDK?

All three call the same operations with the same rules. Choose by where the work runs.

| Situation | Use | Why |
| --- | --- | --- |
| An agent in a chat or IDE doing a task for a person | **MCP server** | One tool per operation with its input schema; destructive and money tools are annotated so the client can ask first. |
| A shell is available: scripts, CI, cron, "campaigns as code" | **CLI** (`ca`) | Exit codes per error code, JSON when piped, `--dry-run`, `--all`, `ca plan` / `ca apply`, never prompts when not a terminal. |
| Code that ships: a backend reporting conversions, a dashboard, a bot | **SDK** | Typed inputs and results, retries, pagination helpers, typed errors. |
| None of the above | **REST** | Plain HTTPS and JSON; follow `references/api-model.md` by hand. |

## MCP

- Hosted: `https://clickambassador.com/api/mcp`, Streamable HTTP, `Authorization: Bearer <token>`. Nothing to
  install; always matches the live API.
- Local: `npx -y @clickambassador/mcp` over stdio, token from `CLICKAMBASSADOR_API_KEY` or the profile stored by
  `ca login`. Choose it when the client cannot send a header to a remote server, or to restrict the agent:
  `--read-only` hides everything that changes something, `--no-money` hides money-moving tools,
  `--audience business|creator` picks a side.
- Tool name = operation id with dots as underscores (`creator.publications.submit` is `creator_publications_submit`).
  A client may add its own prefix (Claude Code shows `mcp__<server>__creator_publications_submit`).
- Tool input = path, query and body fields in one flat object, plus `dry_run` and `idempotency_key` where they
  apply. One exception: on the hosted server `campaigns_program_connect` takes its fields inside one `body` argument.
- The hosted server also offers prompts (launch_campaign, review_queue, performance_report, find_campaigns,
  submit_content, earnings_summary). The skills in this plugin cover the same ground with more of the rules.

## CLI

`npm install -g @clickambassador/cli` (Node 20+) installs `ca`.

```sh
ca login                      # business; --audience creator for a creator; --read-only for read scopes only
ca whoami                     # me.get
ca ops <words>                # search operations; --money, --audience business|creator
ca campaigns list --status active --json
ca call campaigns.create --data @campaign.json     # any operation by id, input as JSON
ca campaigns fund <id> --amount-cents 50000 --dry-run
```

Useful in scripts: `--json`, `--jq <path>` (paths only, such as `.data[].id`), `--all`, `--yes`, `--profile <name>`.
Exit codes: 0 ok, 1 internal, 2 usage, 3 unauthorized, 4 forbidden, 5 not found, 6 invalid, 7 conflict, 8 rate
limited, 9 unsupported, 10 network, 11 confirmation needed (a destructive or money-moving call without `--yes` when
not in a terminal). The last line on stderr is the error as one JSON object.

## SDKs

| Language | Install | Call |
| --- | --- | --- |
| TypeScript / JavaScript | `npm install @clickambassador/sdk` | `await ca.campaigns.publish({ id }, { dryRun: true })` |
| Python | `pip install git+https://github.com/clickambassador/clickambassador-python@v0.1.1` | `client.campaigns.publish(id, dry_run=True)` |

Other languages are published under https://github.com/clickambassador. Every SDK reads `CLICKAMBASSADOR_API_KEY`,
generates Idempotency-Keys, retries 429, 5xx and network errors only when that is safe, raises typed errors by
`error.code`, and has `request(operationId, params)` for operations newer than the package.

## Mixing them

Fine and common: an agent uses MCP tools interactively and writes a `ca` script or SDK code for what should run
unattended. Use the same token rules everywhere, and give unattended jobs their own narrow token (`tokens.create`)
without `money:write` unless moving money is the job.
