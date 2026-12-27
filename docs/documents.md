# Documents and edits

A draft can be ahead of the saved file. A formatter should see what the user just typed. A tool that runs on disk needs the saved version.

## Pick the source

| Call | Reads | Permission |
| --- | --- | --- |
| `documents.active()` | Current path, revision and selections, or `null` | `documents: "read"` |
| `documents.read(path)` | Open text and its revision, including unsaved edits | `documents: "read"` |
| `project.readFile(path)` | UTF-8 text on disk, even in a closed file | `project: "read"` |

Use project-relative paths with forward slashes. Each text read is limited to 1 MiB. Check for `null` before using the active document, for example when the user is comparing files.

## Edit one revision

Give the [starter](getting-started.md) `"documents": "edit"`, add `"heading": { "title": "Add Heading" }` under `commands` and register this handler inside `activate`. Import `QuackError` from `"quack"` alongside `commands`, `documents` and `ui`.

```ts
commands.register("heading", {
  async run(ctx) {
    const doc = await documents.active()
    if (!doc) return
    const { text, revision } = await documents.read(doc.path, { signal: ctx.signal })
    if (text.startsWith("# ")) return
    const start = { line: 0, character: 0 }
    const newline = text.includes("\r\n") ? "\r\n" : "\n"
    try {
      await documents.edit(doc.path, revision, [
        { range: { start, end: start }, text: "# Notes" + newline }
      ])
    } catch (error) {
      if (!(error instanceof QuackError) || error.code !== "StaleDocument") throw error
      await ui.notify("The draft changed. Run Add Heading again.", "warning")
    }
  }
})
```

Quack applies the edits to the current document in one undo step. Saving stays up to the user. Each range refers to the same original revision. Keep edits disjoint and within the [size and count limits](api/quack.md#documentsedit). If the revision is stale, reread and recompute or stop.

## Positions and selections

Lines and characters start at zero. Characters count UTF-16 code units, like JavaScript string indexes. In `a🦆b`, the duck spans characters 1 through 3, with 3 excluded. An empty range is a caret.

`doc.selection` is the primary range. `doc.selections` includes it first. To select a whole word under your control, use [ctx.select](api/context.md#ctxselect) with a range or a list of non-overlapping ranges. Selection needs read access. When using selections to edit, compare `doc.revision` with the revision from `read` first.

## Listen for changes

Register [onDidActivate](api/quack.md#documentsondidactivate), [onDidChange](api/quack.md#documentsondidchange) or [onDidSave](api/quack.md#documentsondidsave) in `activate`. Each returns a disposable registration. Events arrive after the action, can be grouped or missed, and cannot block a save. Read the current state when you need it.

Use a [formatter](tools.md#formatters) to change a draft before saving.
