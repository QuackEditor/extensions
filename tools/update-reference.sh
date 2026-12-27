#!/usr/bin/env bash
set -euo pipefail
branch=docs/stable-api
ref=refs/heads/$branch
pr=$(gh pr list --head "$branch" --base main --json number,author,isCrossRepository \
  --jq '.[] | select(.isCrossRepository == false) | if .author.login == "app/github-actions" then .number else error("Unexpected PR owner") end')
git add -A -- docs/api
if git diff --cached --quiet; then
  # The release may have reverted a change that was still under review.
  if [[ -n $pr ]]; then gh pr close "$pr" --delete-branch; fi
  exit 0
fi

# Refresh a stale base or changed SDK. Leave an identical pending commit
# alone so a scheduled run cannot invalidate checks that are still running.
base=$(git rev-parse HEAD)
remote=$(git ls-remote origin "$ref" | cut -f1)
head=$remote
if [[ -n $remote ]]; then
  git fetch --depth=1 origin "$ref"
  [[ $(git rev-parse FETCH_HEAD) == "$remote" ]]
  # Never rewrite a branch containing work outside the generated folder.
  parent=$(git cat-file -p "$remote" | sed -n 's/^parent //p')
  [[ $parent =~ ^[0-9a-f]{40}$ ]]
  git fetch --depth=1 origin "$parent"
  git diff --exit-code "$parent" "$remote" -- . ':(exclude)docs/api'
  if [[ $parent != "$base" ]] ||
      ! git diff --cached --quiet "$remote"; then
    head=
  fi
fi
title="docs: refresh extension API for Quack $TAG"
if [[ -z $head ]]; then
  git switch -c "$branch"
  git config user.name 'github-actions[bot]'
  git config user.email '41898282+github-actions[bot]@users.noreply.github.com'
  git commit -m "$title"
  git push --force-with-lease="$ref:$remote" origin "HEAD:$ref"
  head=$(git rev-parse HEAD)
fi
body="Generated from the published Quack $TAG SDK. Merges after strict registry and documentation checks."
if [[ -z $pr ]]; then
  gh pr create --head "$branch" --base main --title "$title" --body "$body"
elif [[ $remote != "$head" ]]; then
  gh pr edit "$pr" --title "$title" --body "$body"
fi
# Explicitly run checks for workflow-created PRs, including retries.
gh workflow run registry.yml --ref "$branch"
gh pr merge "$branch" --match-head-commit "$head" --auto --merge --delete-branch
