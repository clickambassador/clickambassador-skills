# Changelog

All notable changes to this project are recorded here. Versions follow [semantic versioning](https://semver.org):
a renamed or removed skill is a major change, a new skill or materially new guidance is a minor one.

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
