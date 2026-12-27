#!/usr/bin/env bash
# Resolve the published release once, then read the three inputs from one commit.
set -euo pipefail
dest=$1
repo=repos/QuackEditor/Quack
tag=$(gh api "$repo/releases/latest" --jq 'select(.draft == false and .prerelease == false).tag_name')
[[ $tag =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ ]]
sha=$(gh api "$repo/commits/$tag" --jq .sha)
mkdir -p "$dest"
for file in quack.d.ts globals.d.ts manifest.schema.json; do
  gh api -H 'Accept: application/vnd.github.raw+json' \
    "$repo/contents/extensions/sdk/$file?ref=$sha" > "$dest/$file"
done
echo "$tag"
