#!/usr/bin/env bash
# Run locally as a maintainer. Never put tokens on the command line.
set -euo pipefail
set +x
read -rs -p 'Token for QuackEditor/extensions (Actions write): ' registry
echo
test -n "$registry"
read -rs -p 'Token for QuackEditor/Quack (Actions write): ' site
echo
test -n "$site"
if [[ "$registry" == "$site" ]]; then echo "Use two separate tokens." >&2; exit 1; fi
GH_TOKEN="$registry" gh api repos/QuackEditor/extensions/actions/workflows/registry.yml --silent
GH_TOKEN="$site" gh api repos/QuackEditor/Quack/actions/workflows/extensions.yml --silent
printf %s "$site" | gh secret set SITE_DISPATCH_TOKEN --repo QuackEditor/extensions
for extension in bun-tests format go-tests issues markdown-preview plenty-themes test-coverage; do
  printf %s "$registry" | gh secret set REGISTRY_DISPATCH_TOKEN --repo "QuackEditor/quack-ext-$extension"
done
