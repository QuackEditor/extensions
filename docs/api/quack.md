# Quack API

Import these namespaces from `"quack"`. See also [command context](context.md) and [types and errors](types.md).

> Generated from the latest stable Quack SDK. [All guides](../README.md)

The API of Quack extensions, versions 1 through 16.

Quack never waits for an extension. An extension starts when the user runs
one of its commands or opens one of its views, every call returns a promise, and events arrive after
the fact. Code that runs for over a second without `await` is stopped.

## commands

### commands.register

```ts
function register(id: string, handler: CommandHandler): Disposable
```

Sets the code of a command. Call it in `activate`, once for each command
in quack.json, which also holds the title.

**Throws** QuackError "InvalidArgument" if quack.json doesn't declare the command

```ts
export function activate(): void {
  commands.register("hello", { run: () => ui.notify("Hello") })
}
```

## webviews

### webviews.register

```ts
function register(id: string, provider: WebViewProvider): Disposable
```

API 7. Register a webviews entry during activate. Package its assets inline in the HTML.

## views

Lists in the sidebar. The user opens them from the command palette.

### views.register

```ts
function register(id: string, provider: ViewProvider): Disposable
```

Sets the code of a view. Call it in `activate`, once for each view in
quack.json, which also holds the title.

**Throws** QuackError "InvalidArgument" if quack.json doesn't declare the view

```ts
let count = 50
views.register("issues", {
  async items({ signal }) {
    const issues = await load(count, signal)
    const rows: ViewItem[] = issues.map(v => ({ id: `issue-${v.id}`, label: v.title, icon: "dot", color: "green" }))
    return issues.length < count ? rows : [...rows, { id: "more", label: "Load more" }]
  },
  async open(ctx, item) {
    if (item === "more") { count += 50; return views.refresh("issues") }
    await ctx.showPage(await describe(item, ctx.signal))
  },
})
```

### views.refresh

```ts
function refresh(id: string): Promise<void>
```

Asks for the rows again if the view is open. Selected and expanded items stay. At most 4 times a second.

## inlineHints

### inlineHints.register

```ts
function register(provider: InlineHintProvider): Disposable
```

Declare "inlineHints": true in quack.json (API 6). Only the provider
chosen for this project runs. Tab applies a suggestion and cycles
through alternatives. Escape dismisses it. Quack applies the edit.

```ts
inlineHints.register({
  async provide(ctx) {
    if (ctx.language !== "go") return []
    const { beforeCursor } = await ctx.readLines({ beforeLines: 0, afterLines: 0 })
    return beforeCursor.endsWith("if err != nil {") ? [{ text: "\n\treturn err\n}" }] : []
  },
})
```

## documents

Open documents, including unsaved changes. Needs `"documents": "read"` in permissions.

### documents.active

```ts
function active(): Promise<ActiveDocument | null>
```

The document in the current tab, or null, for example in a comparison or a binary file.

### documents.read

```ts
function read(path: string, options?: CallOptions): Promise<DocumentText>
```

Reads an open document of at most 1 MiB.

**Throws** QuackError "NotFound" if it isn't open, or "TooLarge"

### documents.edit

```ts
function edit(path: string, revision: string, edits: readonly TextEdit[]): Promise<{ readonly revision: string }>
```

Changes the document in the current tab as one undo step, without saving
it. Needs `"documents": "edit"`. All ranges refer to the text of
`revision` and must not overlap. At most 1,000 edits and 1 MiB of text.

**Returns** the new revision

**Throws** QuackError "StaleDocument" if the user has typed since. Read the document again and compute new edits, or give up.

```ts
const doc = await documents.active()
if (doc) {
  const { text, revision } = await documents.read(doc.path)
  const start = { line: 0, character: 0 }
  if (!text.startsWith("//")) await documents.edit(doc.path, revision, [{ range: { start, end: start }, text: "// Title\n" }])
}
```

### documents.onDidChange

```ts
function onDidChange(f: (event: { readonly path: string }) => void | Promise<void>): Disposable
```

Called after the user pauses typing. Several changes arrive as one event,
and a busy extension can miss some.

### documents.onDidSave

```ts
function onDidSave(f: (event: { readonly path: string }) => void | Promise<void>): Disposable
```

Called after a file was saved. It can't change or delay the save.

### documents.onDidActivate

```ts
function onDidActivate(f: (event: { readonly path: string }) => void | Promise<void>): Disposable
```

Called after another document came into view.

## project

### project.name

```ts
const name: string
```

The name of the project's folder.

### project.readFile

```ts
function readFile(path: string, options?: CallOptions): Promise<string>
```

Reads a UTF-8 file of at most 1 MiB from disk, without unsaved changes.
Needs `"project": "read"`.

**Parameter** `path` relative to the project, with forward slashes

**Throws** QuackError "NotFound", "TooLarge" or "InvalidArgument"

## accounts

Project logins and shared API keys. Declare each service in permissions.accounts.
For API 8 keys use { title: "Example", server: "api.example.com",
apiKey: { post: ["/complete"] } }. Each project approves automatic use
separately. Extensions never see a token.

### accounts.current

```ts
function current(account: string): Promise<Login | null>
```

The chosen login, or null. It isn't checked before the first request.

### accounts.signOut

```ts
function signOut(account: string): Promise<void>
```

Forgets the project login. For API 8 apiKey accounts, removes the shared key across all projects.

## git

### git.status

```ts
function status(options?: CallOptions): Promise<GitStatus>
```

Needs `"git": "read"`.

**Throws** QuackError "NotFound" if the project has no repository

## http

### http.image

```ts
function image(url: string, options?: CallOptions): Promise<string>
```

API 16. Fetch a small public PNG, JPEG or WebP as a base64 data URL for
an image in a WebView. No login, cookies or custom headers. The URL and
redirects must use HTTPS hosts listed in permissions.hosts. Limit of
128 KiB and 1024 pixels per side. In tests, supply the data URL as the
body of a GET response with editor.respond.

### http.fetch

```ts
function fetch(url: string, options?: FetchOptions): Promise<Response>
```

Sends an https request to a host listed in `"hosts"` in permissions, with
a limit of 30 seconds and a 3 MiB response. Redirects can only lead to
listed hosts. A request with an account needs no entry in `"hosts"`.

**Throws** QuackError "PermissionDenied", "Network", "TooLarge" or "SignedOut"

```ts
const res = await http.fetch("https://api.example.com/items", { signal: ctx.signal })
if (!res.ok) throw new Error(`The server answered ${res.status}`)
const items = await res.json<{ name: string }[]>()
```

## storage

Values that stay after a restart. Shared across windows unless the user isolates storage for this project. At most 1 MiB. Not for secrets.

### storage.project

```ts
const project: ProjectStorage
```

API 3. Separate JSON storage for this project, up to 1 MiB.

### storage.get

```ts
function get<T extends Json = Json>(key: string): Promise<T | null>
```

**Returns** null if there is no value

### storage.set

```ts
function set(key: string, value: Json): Promise<void>
```

### storage.remove

```ts
function remove(key: string): Promise<void>
```

## ui

### ui.setAnnotations

```ts
function setAnnotations(batch: { readonly path: string; readonly revision: string; readonly marks: readonly Annotation[] } | null): Promise<void>
```

API 5. Replace this extension's annotations on one loaded text document.
Needs document read. Use the revision from documents.read. A changed
document rejects the call with StaleDocument. Editing, closing the file
or stopping the host clears the marks. Pass null to clear all your files.
Up to 10,000 highlighted lines per call (each range counts once per
line it touches), with at most 32 marks per line. A range's label goes
on its first line. Marks never change layout, selection or diagnostics.

```ts
const { revision } = await documents.read(path)
await ui.setAnnotations({ path, revision, marks: [{ line: 0, color: "green", label: "1 hit" }] })
```

### ui.notify

```ts
function notify(text: string, level?: "info" | "warning"): Promise<void>
```

Shows a short message for four seconds, without taking the focus.

### ui.playSound

```ts
function playSound(name?: "completion" | "notification" | "warning"): Promise<void>
```

API 12. Request a short built-in chime. Defaults to "completion".
Resolves when the editor handles the request. Unavailable audio and
repeat requests within one second are silently skipped.

### ui.setStatus

```ts
function setStatus(status: { /** At most 40 characters. */ readonly text: string; /** Runs on a click. */ readonly command?: string } | null): Promise<void>
```

Shows a label in the status bar while the extension runs, or removes it
with null. An extension has one label, and it is hidden in a narrow window.

```ts
await ui.setStatus({ text: "3 reviews", command: "reviews" })
```

### ui.setStatusCounts

```ts
function setStatusCounts(counts: Readonly<Record<string, number>>): Promise<void>
```

API 10. Replace the extension's foreground statusBar counts. Zero hides an item.

### ui.setProblems

```ts
function setProblems(problems: Iterable<Problem>): Promise<void>
```

Shows problems in the Problems panel, where the user can click one to go
there. Each call replaces the whole list of this extension, and an empty
one clears it. It leaves the problems of language servers alone, and
keeps the first 2,000. Works while the user goes on typing. The panel
opens by itself only while a command of this extension runs.

```ts
await ui.setProblems([{ path: "src/a.ts", position: { line: 2, character: 4 }, message: "Missing name" }])
```
