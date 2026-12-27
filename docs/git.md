# Git

Start with read access to show the current branch and repository. Only request checkout access when the user needs to switch branches or review a push.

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
