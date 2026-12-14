# Using these skills outside Claude Code

The skills are plain Markdown with a small YAML header, a few standard-library Python scripts, and references to an
MCP server and a CLI. None of that is tied to Claude. This page says what works where, and is explicit about the
parts that are Claude-specific.

## What is portable and what is not

| Piece | Portable? | Notes |
| --- | --- | --- |
| `skills/*/SKILL.md` and their `references/`, `assets/`, `scripts/` | Yes | The Agent Skills format: a folder with `SKILL.md` (frontmatter `name`, `description`). Any runtime that loads Agent Skills can use the folders as they are; any other runtime can read them as documentation. |
| The MCP server (hosted or `@clickambassador/mcp`) | Yes | Standard MCP: Streamable HTTP with a Bearer header, or stdio. |
| The CLI `ca` | Yes | Any runtime that can run shell commands. |
| `integrations/AGENTS.md` | Yes | A runtime-neutral instruction block with the core rules and a task-to-skill index. |
| `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` | **Claude Code only** | The plugin manifest, the marketplace listing, the token prompt (`userConfig`) and `${user_config.api_key}` substitution. |
| `/clickambassador:<skill>` invocation and automatic triggering from the `description` | **Claude only** (Claude Code; Claude apps for uploaded skills) | Other runtimes that support Agent Skills have their own triggering; without skill support, the AGENTS.md index does the routing. |
| `.skill` files on the release page | **Claude apps** | A zip of one skill folder for upload under Settings, Capabilities, Skills. Elsewhere, unzip it: it is the same folder. |
| Tool names like `mcp__plugin_clickambassador_clickambassador__campaigns_publish` | **Claude Code** | The prefix is the client's. The server's tool name is `campaigns_publish` everywhere. |

Not tested by us: the skills were written against the documented formats and validated structurally in CI. They were
not run end to end inside Cursor, VS Code, Codex or other runtimes, and nothing was run with a real token.

## 1. Runtimes that load Agent Skills

Copy (or symlink) the folders under `skills/` into the directory your runtime loads skills from; its documentation
names that directory. Keep each folder intact, since `SKILL.md` links to files next to it. Then connect the MCP
server (below) or install the CLI.

```sh
git clone --depth 1 --branch v0.1.2 https://github.com/clickambassador/clickambassador-skills
cp -R clickambassador-skills/skills/* <your-runtime-skills-directory>/
```

## 2. Runtimes with an instruction file but no skills

1. Put the `skills/` folder somewhere the agent can read, for example `.agents/clickambassador/skills/`.
2. Copy the content of [AGENTS.md](AGENTS.md) into your project's `AGENTS.md` (or the runtime's equivalent) and
   replace `SKILLS_DIR` with that path.
3. Connect the MCP server or install the CLI.

The index tells the agent which file to read before which task: progressive disclosure by hand.

## 3. Your own agent loop

Build the system prompt from the instruction block plus the skills the job needs:

```sh
python3 integrations/examples/skill_prompt.py business-reporting clickambassador-api > system-prompt.md
```

Then give the model the operations as tools. With the Python SDK
(`pip install git+https://github.com/clickambassador/clickambassador-python@v0.1.2`):

```python
from clickambassador import ClickAmbassador, tools

definitions = tools.openai_tools(audience="business", read_only=True)   # or tools.anthropic_tools(...)
# ...send system-prompt.md and `definitions` to your model; for each tool call it returns:
with ClickAmbassador() as client:                                        # reads CLICKAMBASSADOR_API_KEY
    result = tools.call_tool(client, name, arguments)
```

Tool names are the same as on the MCP server, so the skills' tool references hold. Start with `read_only=True` and
`allow_money_movement=False`, and widen only for a job that needs it.

## Connecting the MCP server

Hosted endpoint: `https://clickambassador.com/api/mcp` (Streamable HTTP, `Authorization: Bearer <token>`).
Local alternative: `npx -y @clickambassador/mcp` (stdio; add `--read-only` or `--no-money` to restrict it). Use one,
not both, or every tool appears twice.

**Project `.mcp.json`** (Claude Code and other clients that read this format): copy
[mcp/hosted.mcp.json](mcp/hosted.mcp.json) or [mcp/stdio.mcp.json](mcp/stdio.mcp.json).

**Cursor** (`.cursor/mcp.json`):

```json
{
  "mcpServers": {
    "clickambassador": {
      "url": "https://clickambassador.com/api/mcp",
      "headers": { "Authorization": "Bearer ${env:CLICKAMBASSADOR_API_KEY}" }
    }
  }
}
```

**VS Code** (`.vscode/mcp.json`):

```json
{
  "inputs": [{ "id": "ca-token", "type": "promptString", "description": "Click Ambassador API token", "password": true }],
  "servers": {
    "clickambassador": {
      "type": "http",
      "url": "https://clickambassador.com/api/mcp",
      "headers": { "Authorization": "Bearer ${input:ca-token}" }
    }
  }
}
```

**Codex CLI** (`~/.codex/config.toml`), local server:

```toml
[mcp_servers.clickambassador]
command = "npx"
args = ["-y", "@clickambassador/mcp", "--no-money"]
env = { CLICKAMBASSADOR_API_KEY = "ca_org_..." }
```

**Anything else**: any MCP client that can start a stdio command can use the local server with
`CLICKAMBASSADOR_API_KEY` in its environment; any client that can send a header to a remote server can use the
hosted one. More client examples are in the
[MCP package README](https://github.com/clickambassador/clickambassador-js/tree/main/packages/mcp).

## Without MCP

Install the CLI (`npm install -g @clickambassador/cli`), sign in with `ca login` (add `--audience creator` for a
creator), and let the agent run `ca` commands. Each skill lists the CLI form of its operations, and
`skills/clickambassador-api/references/choosing-a-surface.md` covers flags and exit codes.

## Keeping skills honest in your own fork

`python3 scripts/validate.py --live` fails when a skill names an operation that is no longer in the live operations
index. Run it in your CI if you edit or add skills.
