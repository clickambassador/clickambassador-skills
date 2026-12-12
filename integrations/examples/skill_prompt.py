#!/usr/bin/env python3
"""Build a system prompt for any agent runtime from the instruction block and the skills a job needs.

    python3 integrations/examples/skill_prompt.py business-reporting clickambassador-api > system-prompt.md

Prints integrations/AGENTS.md followed by each named skill's SKILL.md (frontmatter removed) and its references.
Standard library only.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def build(names):
    parts = [(ROOT / "integrations" / "AGENTS.md").read_text().replace("SKILLS_DIR/", "the section named ")]
    for name in names:
        folder = ROOT / "skills" / name
        if not (folder / "SKILL.md").exists():
            sys.exit(f"No such skill: {name}. Available: {', '.join(sorted(p.name for p in (ROOT / 'skills').iterdir() if p.is_dir()))}")
        body = re.sub(r"\A---\n.*?\n---\n", "", (folder / "SKILL.md").read_text(), flags=re.S)
        parts.append(f'<skill name="{name}">\n{body.strip()}\n</skill>')
        for reference in sorted((folder / "references").glob("*.md")):
            if not reference.name.startswith("operations-"):  # the catalogue is long; tools carry the same facts
                parts.append(f'<reference skill="{name}" file="references/{reference.name}">\n{reference.read_text().strip()}\n</reference>')
    return "\n\n".join(parts) + "\n"


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.stdout.write(build(sys.argv[1:]))
