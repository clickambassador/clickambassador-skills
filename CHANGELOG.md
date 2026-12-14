# Changelog

All notable changes to this project are recorded here. Versions follow [semantic versioning](https://semver.org):
a renamed or removed skill is a major change, a new skill or materially new guidance is a minor one.

## 0.1.2

Written against the current API document (279 operations).

- A social account is proven by the code in its bio only: `social_accounts.connect.start` and the message-code
  operations are gone from the API, and the profile skill, the API model, troubleshooting and the platform rules no
  longer offer platform sign-in.
- The operation catalogue lists `exports.bigquery.set` and `exports.bigquery.remove`; the reporting skill names them.
- The budget skill says `campaigns.refund` answers `refunds` (each refund's provider id and status).
- The pinned CLI in the campaigns-as-code skill and its workflow is 0.1.9.

## 0.1.1

Written against the current API document (280 operations).

- The operation catalogue lists the 74 operations added since 0.1.0, among them campaign terms and controls, referral
  links for clipping campaigns, budget and pacing, shortlist and rate cards, recruiting, the company page, reports and
  exports.
- Dry run: most business write operations now have one; the API model and the campaigns-as-code skill say so.
- One line in the launch, budget, recruiting and reporting skills names the new operations each of them can use.
- Install lines point at the current packages.

## 0.1.0

First release. Written against API document 1.0.0 (206 operations).

- Claude Code plugin `clickambassador` and marketplace manifest, bundling the skills and the hosted MCP server
  (`https://clickambassador.com/api/mcp`); the local `@clickambassador/mcp` server documented as the alternative.
- Skills for businesses: `business-launch-campaign`, `business-budgets-and-funding`, `business-recruit-creators`,
  `business-review-and-disputes`, `business-ambassador-programs`, `business-reporting`,
  `business-campaigns-as-code`.
- Skills for creators: `creator-profile-and-packages`, `creator-find-and-join-campaigns`, `creator-submit-clips`,
  `creator-referral-links`, `creator-earnings-and-payouts`, `creator-orders`, `creator-messaging-and-rules`.
- Shared reference skill `clickambassador-api`: the API model, choosing between MCP, CLI and SDK, troubleshooting by
  error code, a generated catalogue of every operation, and a script that searches the live operations index.
- `integrations/`: a runtime-neutral `AGENTS.md` block, MCP configuration examples and a prompt builder for other
  agent runtimes.
- CI: frontmatter and format validation, a check that every operation id, MCP tool and CLI command named in a skill
  exists in the vendored document and in the live operations index, and a check that the generated catalogue is
  current. Daily sync with the live API document. Releases carry build-provenance attestations.
