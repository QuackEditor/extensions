# Git

Start with read access to show the current branch and repository. Only request checkout access when the user needs to switch branches or review a push.

## List changed files

With API 3, give the command both `"git": "read"` and `"project": "read"`. Run `const changes = await ctx.gitChanges()` to get project-relative paths from a fresh Git status. A path can have both `staged` and `unstaged` changes. New untracked files have `untracked` and `unstaged` set. Ignored files and paths outside a nested project stay out. Use [open tabs](project-commands.md) to check for unsaved edits separately. Check `changes.truncated` before treating the list as complete.

## Read a patch

With API 4 and the same two permissions, `await ctx.gitDiff()` compares the worktree to the index. Pass `{ staged: true }` to compare the index to HEAD. A project-relative `path` limits either request to a literal file. Only tracked files appear in a patch. Use `ctx.gitChanges()` to find untracked files.

```ts
const diff = await ctx.gitDiff({ path: "src/index.ts", includeDrafts: true })
if (diff.truncated || diff.skippedDrafts) {
  await ui.notify("Partial diff", "warning")
} else {
  await ctx.newDraft(diff.patch)
}
```

This example also needs document edit to create a draft. With document read, `includeDrafts` replaces each dirty file's saved changes with a comparison of the loaded draft against the index. It applies only to unstaged changes. Check `skippedDrafts` for unavailable, binary, untracked or oversized drafts. Pick a single file when more than 64 drafts are dirty. A patch stops at 512 KiB.

## Inspect the repository

Set `"git": "read"` in `permissions`. Import `git` and `ui` from `"quack"` and use this inside a command.

```ts
const repo = await git.status({ signal: ctx.signal })
const label = repo.branch || repo.head.slice(0, 8) || "No commits"
await ui.setStatus({ text: label.slice(0, 40) })
await ui.notify(repo.subject || label)
```

[GitStatus](api/types.md#gitstatus) contains the full commit ID, first line of the commit message, remotes and optional upstream information. An empty branch can mean a detached HEAD. Without a repository the call rejects with `NotFound`. Upstream status reflects the last fetch.

`repo.remotes` contains names, servers and repository paths. A server may be an SSH alias. Check the remote before building a service URL. For authenticated requests use [accounts](accounts.md).

## Check out a review

Set `"git": "checkout"`. The following example assumes a GitHub remote named `origin` with pull request 42. Run it only from an explicit user command.

```ts
await ctx.checkout({
  remote: "origin",
  ref: "refs/pull/42/head",
  branch: "pr/42"
})
```

Quack asks what to do with drafts. An existing local branch can only move forward. If it has diverged or is already current, explain the failure and let the user choose a different branch. The promise resolves after fetching. Avoid relying on an immediate tab or branch change.

## Review a push

Call `await ctx.reviewPush()` at the end of the command. Quack opens its own review. The user decides whether to push. In [tests](testing.md), assert against `editor.checkouts` and `editor.pushReviews` without contacting a remote.
