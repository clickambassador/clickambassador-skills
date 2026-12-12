#!/usr/bin/env python3
"""Check that the skills are well formed and name only operations that exist.

    python3 scripts/validate.py          # against the vendored openapi/openapi.json
    python3 scripts/validate.py --live   # against https://clickambassador.com/api/v1/operations

Checks, for every skill under skills/:
- SKILL.md frontmatter: `name` (the folder's name, lowercase-and-hyphens, at most 64) and `description` (at most 1024);
  the body is under 500 lines and every relative link resolves.
- An "## Operations" section exists and names at least one operation.
- Every operation named anywhere in the skill's Markdown exists: as an id (`campaigns.publish`), as an MCP tool
  (`campaigns_publish`) or as a CLI command (`ca campaigns publish`, `ca call campaigns.publish`).
Also checks the plugin and marketplace manifests. Standard library only.
"""

import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIVE = "https://clickambassador.com/api/v1/operations"
# `ca` commands that are not operations.
CLI_BUILTINS = {"login", "logout", "whoami", "profiles", "ops", "call", "plan", "apply", "doctor", "mcp", "completion", "help"}
FILE_SUFFIXES = (".json", ".yaml", ".yml", ".md", ".py", ".sh", ".txt", ".csv", ".com", ".toml", ".skill", ".zip")
GENERATED = re.compile(r"operations-(business|creator|shared)\.md$")


def load_ids(live):
    if live:
        request = urllib.request.Request(LIVE, headers={"User-Agent": "clickambassador-skills"})
        with urllib.request.urlopen(request, timeout=60) as response:
            return {op["id"] for op in json.load(response)["data"]}
    spec = json.loads((ROOT / "openapi" / "openapi.json").read_text())
    return {op["operationId"] for item in spec["paths"].values() for op in item.values() if isinstance(op, dict) and "operationId" in op}


def frontmatter(text):
    """The top-level `key: value` pairs of the frontmatter, and the body. None when there is no frontmatter."""
    match = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not match:
        return None, text
    fields = {}
    for line in match.group(1).splitlines():
        pair = re.match(r"([A-Za-z_-]+):\s*(.*)", line)
        if pair:
            fields[pair.group(1)] = pair.group(2).strip().strip("\"'")
    return fields, match.group(2)


def references(text, ids):
    """(what was written, the operation id it means) for everything in `text` that names an operation."""
    roots = {i.split(".")[0] for i in ids}
    tools = {i.replace(".", "_"): i for i in ids}
    found = []
    for token in re.findall(r"`([^`\n]+)`", text):
        if re.fullmatch(r"[a-z_]+(\.[a-z_]+)+", token) and token.split(".")[0] in roots and not token.endswith(FILE_SUFFIXES):
            found.append((token, token if token in ids else ""))
        elif re.fullmatch(r"[a-z]+(_[a-z]+)+", token) and token not in roots and any(token.startswith(r + "_") for r in roots):
            found.append((token, tools.get(token, "")))
    for words in re.findall(r"(?<![\w/.-])ca ((?:[a-z][a-z_-]*[ \t]+)*[a-z][a-z_.-]*)", text):
        parts = [w.replace("-", "_") for w in words.split()]
        if parts[0] == "call":
            if len(parts) > 1:
                found.append((f"ca call {parts[1]}", parts[1] if parts[1] in ids else ""))
        elif parts[0] not in CLI_BUILTINS and parts[0] in roots:
            hit = next((".".join(parts[:n]) for n in range(len(parts), 0, -1) if ".".join(parts[:n]) in ids), "")
            found.append((f"ca {words}", hit))
    return found


def check_skill(folder, ids):
    errors = []
    skill = folder / "SKILL.md"
    if not skill.exists():
        return [f"{folder.name}: no SKILL.md"]
    fields, body = frontmatter(skill.read_text())
    if fields is None:
        return [f"{folder.name}: SKILL.md has no frontmatter"]
    name, description = fields.get("name", ""), fields.get("description", "")
    if name != folder.name:
        errors.append(f"{folder.name}: frontmatter name is '{name}', not the folder's name")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or len(name) > 64:
        errors.append(f"{folder.name}: name must be lowercase letters, digits and hyphens, at most 64 characters")
    if not description or len(description) > 1024 or "<" in description:
        errors.append(f"{folder.name}: description must be 1 to 1024 characters without angle brackets")
    if len(body.splitlines()) > 500:
        errors.append(f"{folder.name}: SKILL.md body is over 500 lines; move detail into references/")
    section = re.search(r"^## Operations\b.*?(?=^## |\Z)", body, re.S | re.M)
    if not section or not [r for r in references(section.group(0), ids) if r[1]]:
        errors.append(f"{folder.name}: SKILL.md needs an '## Operations' section naming the operations it uses")
    for path in sorted(folder.rglob("*.md")):
        text = path.read_text()
        where = path.relative_to(ROOT)
        for link in re.findall(r"\]\((?!https?:|#|mailto:)([^)#\s]+)", text):
            if not (path.parent / link).exists():
                errors.append(f"{where}: broken link {link}")
        if GENERATED.search(path.name):
            continue
        for written, op in references(text, ids):
            if not op:
                errors.append(f"{where}: `{written}` is not an operation in the index")
    return errors


def check_manifests():
    errors = []
    plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())
    market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
    for key in ("name", "version", "description", "license"):
        if not plugin.get(key):
            errors.append(f"plugin.json: missing {key}")
    if not re.fullmatch(r"\d+\.\d+\.\d+", plugin.get("version", "")):
        errors.append("plugin.json: version must be semver")
    names = [p.get("name") for p in market.get("plugins", [])]
    if plugin.get("name") not in names:
        errors.append("marketplace.json: does not list the plugin")
    changelog = (ROOT / "CHANGELOG.md").read_text()
    if f"## {plugin.get('version')}" not in changelog:
        errors.append(f"CHANGELOG.md: no entry for {plugin.get('version')}")
    return errors


def self_test():
    ids = {"campaigns.publish", "creator.publications.submit", "creator_lists.members.add", "me.get"}
    good = "`campaigns.publish` `campaigns_publish` `ca campaigns publish <id>` `ca call me.get` ca creator-lists members add x"
    assert all(op for _, op in references(good, ids)) and len(references(good, ids)) == 5, references(good, ids)
    bad = "`campaigns.launch` `campaigns_launch` `ca campaigns launch` `ca call campaigns.launch`"
    assert [op for _, op in references(bad, ids)] == ["", "", "", ""], references(bad, ids)
    ignored = "`campaigns.yaml` `dry_run` `error.code` `ca login` `ca plan -f x` `creator_lists` a local campaigns list"
    assert references(ignored, ids) == [], references(ignored, ids)
    assert frontmatter("---\nname: a\ndescription: b c\n---\nbody\n") == ({"name": "a", "description": "b c"}, "body\n")
    assert frontmatter("no frontmatter")[0] is None


def main():
    self_test()
    ids = load_ids("--live" in sys.argv)
    folders = sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir())
    errors = check_manifests()
    for folder in folders:
        errors += check_skill(folder, ids)
    for path in [ROOT / "README.md", *sorted((ROOT / "integrations").rglob("*"))]:
        if path.suffix == ".md":
            errors += [f"{path.relative_to(ROOT)}: `{w}` is not an operation in the index" for w, op in references(path.read_text(), ids) if not op]
        elif path.suffix == ".json":
            json.loads(path.read_text())
    for error in errors:
        print(f"error: {error}")
    source = "the live operations index" if "--live" in sys.argv else "openapi/openapi.json"
    print(f"{len(folders)} skills checked against {len(ids)} operations in {source}: {len(errors)} problem(s)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
