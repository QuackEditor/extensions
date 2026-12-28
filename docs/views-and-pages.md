# Views and pages

For a custom HTML interface or a long-running chat, see [WebViews and interactive programs](webviews.md). API 7 can move the same page between a right sidebar and an editor tab.

Use a view when the user needs a list that stays beside their code. Open a Markdown page when a row needs more room.

## Declare a view

Add this field to the [starter manifest](manifest.md). Keep the existing command and read permission.

```json
{
  "views": {
    "outline": { "title": "Headings", "refreshOnFocus": true }
  }
}
```

## Show the current headings

Import `views` alongside `documents` in `src/main.ts`. Add the following inside `activate`. The example recognizes lines starting with `# `. The line number in the ID distinguishes repeated titles. For a changing tree, prefer a persistent ID.

```ts
views.register("outline", {
  async items({ signal }) {
    const doc = await documents.active()
    if (!doc) return []
    const { text } = await documents.read(doc.path, { signal })
    return text.split(/\r?\n/).flatMap((line, i) => line.startsWith("# ")
      ? [{ id: String(i), label: line.slice(2).trim() || "Untitled", note: "Line " + (i + 1) }]
      : []).slice(0, 1000)
  },
  async open(ctx, id) {
    await ctx.showPage({ title: "Heading", markdown: "Found on **line " + (Number(id) + 1) + "**." })
  }
})
documents.onDidChange(() => views.refresh("outline"))
documents.onDidActivate(() => views.refresh("outline"))
```

Reload, open a Markdown file with two headings and choose **Headings** from the palette. Click a row to open the page. A command can also open the sidebar with `await ctx.showView("outline")`.

## Build a tree

For nested results, return rows with `expandable: true`. Quack passes the expanded row ID as the second argument to `items`. Return just that level. Use stable IDs across the whole tree when the data has a persistent identity. Supply a `menu` and implement `action(ctx, item, action)` for context actions. See [ViewItem](api/types.md#viewitem) and [ViewProvider](api/types.md#viewprovider).

Quack keeps the old rows visible while a request runs. Pass the supplied signal to long operations. [views.refresh](api/quack.md#viewsrefresh) asks again for an open view and preserves selection and expansion. Focus refresh runs at most once a minute.

## Write a page

[ctx.showPage](api/context.md#ctxshowpage) shows up to 256 KiB of read-only Markdown over the editor and replaces an earlier page. Use headings, lists, links and code. HTML is omitted and images show their alternative text. When you need the user to edit something, open a project file with [ctx.open](api/context.md#ctxopen).

## Offer actions on a page

With API 4, pass up to 20 `actions` to `ctx.showPage`. Give each a short label and either a command ID from this extension or a project-relative file path. A file may also have a zero-based `position`. Quack renders buttons in the header or groups them under **Actions…**. Press **Tab** to use the keyboard. The page can outlive the command that opened it. See [a report with actions](on-demand.md#show-the-results).
