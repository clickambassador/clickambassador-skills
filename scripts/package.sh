#!/usr/bin/env bash
# Build the release artifacts into dist/: the plugin as one zip, and each skill as a .skill file (a zip of its folder).
# The plugin zip is made by `git archive`, so it holds exactly what is committed.
set -euo pipefail
cd "$(dirname "$0")/.."
version=$(python3 -c "import json; print(json.load(open('.claude-plugin/plugin.json'))['version'])")
rm -rf dist && mkdir dist
git archive --format=zip --prefix="clickambassador-skills-$version/" -o "dist/clickambassador-skills-$version.zip" HEAD \
  .claude-plugin skills integrations README.md LICENSE CHANGELOG.md SECURITY.md
for skill in skills/*/; do
  name=$(basename "$skill")
  git archive --format=zip -o "dist/$name.skill" HEAD:skills "$name"
done
(cd dist && { sha256sum -- *.zip *.skill 2>/dev/null || shasum -a 256 -- *.zip *.skill; } > SHA256SUMS)
ls -l dist
