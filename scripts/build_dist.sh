#!/usr/bin/env bash
# Rebuild the upload-ready zip files in dist/ after editing the plugin.
set -euo pipefail
cd "$(dirname "$0")/.."
PLUGIN=plugins/atpserve-ip-skill
rm -rf dist && mkdir -p dist/skills
(cd "$PLUGIN" && zip -qr "../../dist/atpserve-ip-skill.zip" . -x "*.DS_Store" -x "*__pycache__*")
for d in "$PLUGIN"/skills/*/; do
  name=$(basename "$d")
  (cd "$PLUGIN/skills" && zip -qr "../../../dist/skills/$name.zip" "$name" -x "*.DS_Store" -x "*__pycache__*")
done
ls -1 dist dist/skills
