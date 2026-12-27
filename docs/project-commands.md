# Project commands

API 3 adds file and text searches, Git changes, open tabs and two ways to write text. Run them from a [command](commands.md) or an explicit [view action](views-and-pages.md). A restored view can ask for its rows automatically. Show a **Scan** action or [stored results](storage.md) there.

## Make an editable TODO list

In the [starter](getting-started.md), set `"api": 3`, declare a command called `todos` and give it `"project": "read"` and `"documents": "edit"` under `permissions`. Register this handler inside `activate`.

```ts
commands.register("todos", {
  async run(ctx) {
    const found = await ctx.searchText("TODO", { includeDrafts: true })
    const lines = found.items.map(hit =>
      hit.path + ":" + (hit.line + 1) + "  " + hit.excerpt
    )
    if (found.truncated) lines.push("Only the first matches are shown.")
    if (found.skippedDrafts) lines.push("Unloaded drafts skipped: " + found.skippedDrafts)
    await ctx.newDraft(lines.join("\n") || "No TODOs found.")
  }
})
```

`newDraft` creates one editable untitled tab per run with up to 1 MiB of literal text. The user can undo, recover the draft after a restart and choose a file with **Save As**. To expand placeholders in the current document, use [insertSnippet](packs.md#expand-a-template).

## Choose the source

| Method | Result | Permissions |
|---|---|---|
| `ctx.findFiles("srcts")` | Project paths with those characters in order, as in Quick Open. Omit the query to list files. | Project read |
| `ctx.searchText("TODO")` | Saved matches with a path, zero-based line and short excerpt. | Project read |
| `ctx.searchText("TODO", { includeDrafts: true })` | Open edits replace disk content for loaded named text drafts, even if a draft has no matches. | Project and document read |
| `ctx.listTabs()` | Named file tabs in order with active, dirty, pinned and loaded flags. Leaves unopened content unloaded. | Document read |
| `ctx.gitChanges()` | [Staged, unstaged and untracked paths](git.md#list-changed-files) within the project. | Project and Git read |

Use a case-sensitive, single-line literal for text searches. Both kinds of query accept up to 4,096 bytes. Quack uses its normal project search rules. Unloaded dirty tabs count toward `skippedDrafts` when drafts are requested. Quack skips their disk copies too. Untitled tabs, binary drafts and Git review tabs never supply search text.

## Keep the editor responsive

Check `truncated` on every list. The [command context](api/context.md) returns up to 1,000 items or 512 KiB of paths and excerpts. Ask for a narrower query when possible. Use `await ctx.open(hit.path, { line: hit.line, character: 0 })` to navigate to a chosen result.

Await scans in sequence. File, text and Git scans share one slot per window. A competing scan gets `Busy`. Each scan stops after ten seconds, when its action finishes, when its view closes or when the user cancels. A focus-changing call can fail with `UserMoved`. Let the command end in that case.
