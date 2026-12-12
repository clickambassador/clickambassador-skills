#!/usr/bin/env python3
"""Search the live Click Ambassador operations index. Needs no token.

    python3 find_operation.py fund budget
    python3 find_operation.py --audience creator payout
    python3 find_operation.py --money
    python3 find_operation.py --dry-run

Prints one line per match: id, MCP tool, method and path, scope, flags, summary.
"""

import json
import os
import sys
import urllib.request

BASE = os.environ.get("CLICKAMBASSADOR_BASE_URL", "https://clickambassador.com").rstrip("/")


def main():
    args = sys.argv[1:]
    audience = args.pop(args.index("--audience") + 1) if "--audience" in args and args.index("--audience") + 1 < len(args) else None
    money, dry = "--money" in args, "--dry-run" in args
    words = [a.lower() for a in args if not a.startswith("--")]
    request = urllib.request.Request(f"{BASE}/api/v1/operations", headers={"User-Agent": "clickambassador-skills"})
    with urllib.request.urlopen(request, timeout=30) as response:
        operations = json.load(response)["data"]
    count = 0
    for op in operations:
        flags = [k for k, v in op["flags"].items() if v] + (["dryRun"] if op.get("dryRun") else [])
        text = f"{op['id']} {op['summary']} {op['path']}".lower()
        if audience and op["audience"] not in (audience, "any"):
            continue
        if (money and "moneyMovement" not in flags) or (dry and "dryRun" not in flags):
            continue
        if not all(word in text for word in words):
            continue
        count += 1
        scope = op["scope"] or ("none" if op.get("public") else "any token")
        print(f"{op['id']}  tool={op['id'].replace('.', '_')}  {op['method']} {op['path']}  scope={scope}  [{', '.join(flags) or 'read'}]  {op['summary']}")
    print(f"{count} of {len(operations)} operations", file=sys.stderr)


if __name__ == "__main__":
    main()
