# On-demand tools

API 4 lets a command work with a specific file, folder, tab or selection. Quack reads menu declarations when it loads the manifest. Opening a menu starts no code. Selecting a command starts its handler through the usual project approval.

## Add a context menu

This extension copies selected lines from a text or Markdown file. Create a starter, replace its `quack.json` with this manifest and replace `src/main.ts` with the handler below.

```json
{
  "id": "example.excerpts",
  "name": "Excerpts",
  "version": "1.0.0",
  "api": 4,
  "main": "src/main.ts",
  "commands": {
    "copy": {
      "title": "Copy Excerpts",
      "menus": ["selection"],
      "when": { "extensions": [".md", ".txt"] }
    }
  },
  "permissions": { "documents": "read", "clipboard": "write" }
}
```

```ts
import { commands } from "quack"

export function activate() {
  commands.register("copy", {
    async run(ctx) {
      const excerpts = await ctx.readSelections()
      const items = excerpts.map((text, i) => ({
        label: "Selection " + (i + 1),
        note: text.slice(0, 40),
        value: text
      }))
      const picked = await ctx.pickMany(items, { title: "Copy excerpts" })
      if (picked?.length) await ctx.copyText(picked.join("\n\n"))
    }
  })
}
```

Use `file` and `folder` for the project tree, `tab` for a tab, `editor` for the text editor or `selection` for selected text. The optional `when.extensions` filter matches lowercase suffixes including the dot. It leaves folders alone. Menu invocations provide `ctx.target.kind` and a project-relative `ctx.target.path`. Right-clicking a file or tab can target a different file from the active document. Palette and shortcut invocations have no target.

A multi-select picker accepts up to 1,000 items. **Done** returns values in input order, including an empty array if nothing is checked. **Escape** returns `undefined`. Clipboard writes need a focused window and a user command. Text is limited to 1 MiB and cannot contain NUL.

## Edit selections or preview changes

`ctx.readSelections()` reads up to 1 MiB of selected text across 1,000 carets, even in a larger file. The primary selection is first. An empty caret gives an empty string. With `"documents": "edit"`, replace one string per selection in a single undo step.

```ts
const parts = await ctx.readSelections()
await ctx.replaceSelections(parts.map(s => s.toUpperCase()))
```

For a review step, import `documents` from `"quack"` and use the revision from the same document snapshot as your edits. Positions use zero-based lines and UTF-16 columns.

```ts
const doc = await documents.active()
if (!doc) return
await ctx.previewEdits({
  title: "Mark for review",
  revision: doc.revision,
  edits: [{ range: doc.selection, text: "TODO" }]
})
```

The call resolves when the preview opens. **Apply** checks the revision again and edits the draft once. **Discard** or **Escape** closes the preview. Quack never saves the edit automatically. Use up to 1,000 non-overlapping edits in a document up to 1 MiB. Keep the rendered patch within 512 KiB.

## Read results on demand

| Call | Source | Read permissions |
|---|---|---|
| `ctx.symbols()` | Named declarations in the current draft using Quack's outline rules | Documents |
| `ctx.diagnostics()` | Existing Problems for this project | Project and documents |
| `ctx.searchText("TODO", { folder: "src", wholeWord: true, ignoreCase: true })` | Saved text inside a project folder | Project |
| `ctx.gitDiff({ staged: true })` | [Git patch](git.md#read-a-patch) from HEAD to the index | Project and Git |

Set `regex: true` for a project regular expression. Add `includeDrafts: true` to search or unstaged diff options to include unsaved text. Both need document read access. Symbol and diagnostic requests start no language server or checker.

Await scans in sequence. File, text, Git, outline and preview work shares one slot per window and times out after ten seconds. Cancelling the command stops its scan. Check `truncated` on results before reporting totals. Lists stop at 1,000 entries or 512 KiB of text.

## Show the results

A [page](views-and-pages.md#offer-actions-on-a-page) can open a location or run a command declared in the same manifest. In this example, declare `review` as the command that generates the report and give it project and document read access.

```ts
const problems = await ctx.diagnostics()
const first = problems.items[0]
if (!first) return
await ctx.showPage({
  title: "First problem",
  markdown: first.message,
  actions: [
    { label: "Open", path: first.path, position: first.position },
    { label: "Refresh", command: "review" }
  ]
})
```

Only explicit actions dispatch commands. A Markdown link cannot run a command. Clicking **Refresh** starts a fresh invocation, so the extension can finish as soon as the page opens.
