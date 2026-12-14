---
name: business-campaigns-as-code
description: Keep Click Ambassador campaigns in a YAML file under version control and apply them with the ca CLI, locally or in CI. Use it whenever a business wants campaigns as code, GitOps or infrastructure-as-code for campaigns, a campaigns.yaml file, ca plan or ca apply, a GitHub Actions or other CI pipeline that creates or updates campaigns, scripted or scheduled use of the ca CLI, or a narrow API token for automation. Needs the ca CLI (Node 20 or later) and an organization token (ca_org_).
---

# Campaigns as code with the CLI

Campaign definitions live in a YAML file in the repository; a pull request shows the plan, and merging applies it.
The file describes drafts and their settings. **Funding and publishing stay explicit commands run by a person**:
`ca apply` never moves money and never publishes, which is what makes it safe to automate. Read the
`clickambassador-api` skill for tokens and errors.

## The file

```yaml
# campaigns.yaml
campaigns:
  - name: Summer clips          # matched by name among campaigns that have not ended, or by `id:`
    type: clipping              # needed to create; can never change
    platforms: [tiktok, youtube]
    accessMode: application
    currency: USD
    budgetCents: 500000         # integer cents: 5,000.00
    config: { cpmCents: 300, minQualifyingViews: 1000, holdDays: 7 }
    eligibility: { countries: [US, CA], minFollowers: 5000 }
    brief:
      objective: Drive trial sign-ups from the summer launch video
      requiredMentions: ["@acme"]
      hashtags: ["#ad"]
      disclosure: Mark the post as a paid partnership
```

The fields are those of `campaigns.create`; the keys inside `config`, `eligibility` and `brief` are listed in the
`business-launch-campaign` skill (`references/campaign-fields.md`). A starter file is in
[assets/campaigns.yaml](assets/campaigns.yaml). Things to know:

- Matching is by `name` unless `id:` is given. Renaming a campaign in the file without an `id:` creates a second
  draft; add the id first, then rename.
- Object fields (`config`, `eligibility`, `brief`) are sent whole when they differ, so keep each complete in the file.
- A running campaign cannot be edited: the update answers `conflict`. Pause it (`ca campaigns pause <id>`), apply,
  then resume, as a deliberate step rather than inside the pipeline.
- No secrets in the file. Referral program credentials are set with `campaigns.program.connect`, never here.

## Plan, then apply

```sh
ca plan -f campaigns.yaml          # what would change; changes nothing
ca apply -f campaigns.yaml         # shows the plan, asks, then creates or updates
ca apply -f campaigns.yaml --yes   # for scripts
ca apply -f campaigns.yaml --dry-run   # stops after the plan
```

Each change carries an Idempotency-Key derived from what it does, so running the same apply again after a lost
answer repeats nothing. `ca apply --dry-run` prints the plan only; server validation happens at apply time, or
before it with the operation's own dry run (`campaigns.create`, `campaigns.update`) and, for completeness of a draft,
with `ca campaigns publish <id> --dry-run`.

After an apply, the explicit steps a person takes (see `business-budgets-and-funding` and
`business-launch-campaign`):

```sh
ca campaigns fund <id> --amount-cents 500000 --dry-run    # then without --dry-run, by someone allowed to move money
ca campaigns publish <id> --dry-run                       # lists what is missing
ca campaigns publish <id>
```

## In CI

Use the workflow in [assets/github-workflow.yml](assets/github-workflow.yml): plan on pull requests, apply on merge
to the main branch.

- **Token.** Create one for the pipeline with only what it needs and **without `money:write`**:
  `ca login --profile ci --scopes campaigns:write` on a workstation, or `tokens.create` from an existing token. Store
  it as the secret `CLICKAMBASSADOR_API_KEY`. The token acts as the member who created it and stops working if that
  member leaves the organization, so prefer a member who owns the automation.
- **Non-interactive behaviour.** When stdin is not a terminal or `CI` is set the CLI never prompts; a destructive or
  money-moving command without `--yes` exits 11. Output is JSON when piped; a failure is one JSON line, the last on
  stderr.
- **Exit codes**: 0 ok, 1 internal, 2 usage, 3 unauthorized, 4 forbidden, 5 not found, 6 invalid, 7 conflict, 8 rate
  limited, 9 unsupported, 10 network, 11 confirmation needed. Fail the job on any non-zero code; do not retry 4, 6
  or 7.
- **First step of every job:** `ca doctor` checks reachability, the clock, the token, its scopes, money limits and
  the rate limit, and fails early with a clear message.
- Do not print the token, and do not pass it on the command line (it would appear in logs); the environment
  variable is read automatically.
- Pin the CLI version (`npm install -g @clickambassador/cli@0.1.6`) so a pipeline does not change behaviour on its
  own.

## Scripting beyond campaigns

Every operation is a command (`ca ops` lists them; `ca call campaigns.create --data @campaign.json` takes JSON from
a file or stdin). Useful flags in scripts: `--json`, `--jq .data[].id` (paths only; pipe to jq for more), `--all`
to follow pagination, `--profile <name>`.

## Operations

`campaigns.create`, `campaigns.update`, `campaigns.list`, `campaigns.get`, `campaigns.pause`, `campaigns.resume`,
`campaigns.fund`, `campaigns.publish`, `campaigns.program.connect`, `tokens.create`, `me.get`.

CLI: `ca plan`, `ca apply`, `ca doctor`, `ca login`, `ca whoami`, `ca ops`, `ca campaigns list --all --json`,
`ca campaigns pause <id>`, `ca campaigns resume <id>`, `ca campaigns fund <id>`, `ca campaigns publish <id>`.
