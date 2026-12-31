# Command context

Quack passes `ctx` to a command or view action. See [commands](../commands.md) for a complete example.

> Generated from the latest stable Quack SDK. [All guides](../README.md)

## CommandContext

Belongs to one run of a command or view action. Only this object can take
the focus. Methods that take focus fail with "UserMoved" when the user
moves on. Read-only scans can finish while the user continues editing.
File, text, symbol and Git scans share one slot per window and a 10 second timeout.
Results are capped at 1,000 items or 512 KiB of paths and excerpts.

### ctx.output

```ts
output(name: string): OutputChannel
```

API 11. Up to 8 channels per extension and 16 per project. Names are 1 to 40 characters.

### ctx.showWebView

```ts
showWebView(id: string, options?: { readonly location?: "right" | "tab" | "existing" }): Promise<WebView>
```

API 7. Open, reveal or move a registered WebView. The page starts asynchronously.
API 10. "existing" preserves placement, preferring a free sidebar for a new view.

### ctx.target

```ts
readonly target: CommandTarget | undefined
```

API 4. Available only for a menu invocation.

### ctx.pickMany

```ts
pickMany<T>(items: Iterable<PickItem<T>>, options?: { readonly title?: string }): Promise<T[] | undefined>
```

API 4. Choose multiple items from up to 1,000 rows. Done returns values in input order. Escape cancels.

### ctx.copyText

```ts
copyText(text: string): Promise<void>
```

API 4. A command in the focused window can write up to 1 MiB. Needs clipboard write.

### ctx.readSelections

```ts
readSelections(): Promise<string[]>
```

API 4. Read up to 1 MiB of selected text, main selection first, even in a large file. Needs document read.

### ctx.replaceSelections

```ts
replaceSelections(texts: readonly string[]): Promise<void>
```

API 4. One replacement per selection, main first, as one undo step. Needs document edit.

### ctx.previewEdits

```ts
previewEdits(preview: EditPreview): Promise<void>
```

API 4. Resolves when the comparison opens. Only Apply changes the draft, in one undo step. Needs document edit.

### ctx.symbols

```ts
symbols(): Promise<Results<DocumentSymbol>>
```

API 4. Get the current draft's native outline without starting a server. Needs document read.

### ctx.diagnostics

```ts
diagnostics(): Promise<Results<Problem>>
```

API 4. Snapshot the Problems panel without running checks. Needs project and document read.

### ctx.gitDiff

```ts
gitDiff(options?: { readonly staged?: boolean; readonly includeDrafts?: boolean; readonly path?: string }): Promise<GitDiff>
```

API 4. Compare disk against the index, or the index against HEAD with staged. Needs Git and project read. Drafts require document read and cannot be combined with staged.

### ctx.signal

```ts
readonly signal: AbortSignal
```

Aborted when the user cancels the command, and once it has finished.

### ctx.pick

```ts
pick<T>(items: Iterable<PickItem<T>>, options?: { readonly title?: string }): Promise<T | undefined>
```

Shows a list that the user can filter. At most 1,000 items.

**Returns** the value of the chosen item, or undefined if the user closed the list

```ts
const n = await ctx.pick([{ label: "One", value: 1 }, { label: "Two", value: 2 }])
```

### ctx.prompt

```ts
prompt(options: { readonly title: string; readonly value?: string }): Promise<string | undefined>
```

Asks for one line of text.

**Returns** the text, or undefined if the user closed the field

### ctx.findFiles

```ts
findFiles(query?: string): Promise<Results<string>>
```

API 3. Match paths as in Quick Open. Needs project read. Omit the query for all paths up to the limit.

### ctx.searchText

```ts
searchText(query: string, options?: SearchOptions): Promise<SearchResults>
```

API 3. Find a single-line query up to 4,096 bytes. Defaults to a case-sensitive literal. Needs project read.
Searches disk unless includeDrafts is true, which also needs document read.
API 4 adds regex, ignoreCase, wholeWord and folder.
Loaded text drafts replace saved matches. Unloaded drafts are skipped and counted.
Returns at most 1,000 hits. One scan per window, cancelled with the command.

### ctx.gitChanges

```ts
gitChanges(): Promise<Results<GitChange>>
```

API 3. List changed project paths on disk and in the index. Needs Git and project read.

### ctx.listTabs

```ts
listTabs(): Promise<Results<OpenTab>>
```

API 3. Named file tabs in order, without loading them. Needs document read.

### ctx.newDraft

```ts
newDraft(text: string): Promise<void>
```

API 3. Open one unsaved, editable tab per run with literal text up to 1 MiB. Needs document edit.

### ctx.insertSnippet

```ts
insertSnippet(template: string): Promise<void>
```

API 3. Expand a template at one caret or selection. Up to 64 KiB and 1,000 fields. Needs document edit.

### ctx.open

```ts
open(path: string, position?: Position | { readonly symbol: string }): Promise<void>
```

Opens a file of the project in a tab. API 13 accepts { symbol: "TestCart" }
to jump to the first exact declaration in the current draft, like Quick Open.

**Parameter** `path` relative to the project, with forward slashes

### ctx.showPage

```ts
showPage(page: ExtensionPage): Promise<void>
```

Shows a read-only page. Without tab it covers the editor until the user
closes it or opens another file or page. At most 256 KiB of
Markdown. Images show their alternative text, and HTML is left out.
API 4 adds native action buttons for declared commands and project locations.

```ts
await ctx.showPage({ title: "Issue 12", markdown: `# ${issue.title}\n\n${issue.body}` })
```

### ctx.showDiff

```ts
showDiff(diff: ExtensionDiff): Promise<void>
```

API 16. Open a native, read-only diff with optional line comments.

### ctx.showView

```ts
showView(id: string): Promise<void>
```

Opens a view of this extension in the sidebar.

### ctx.openExternal

```ts
openExternal(url: string): Promise<void>
```

Opens an https link in the browser.

### ctx.signIn

```ts
signIn(account: string, options?: { readonly server?: string }): Promise<Login | undefined>
```

Lets the user choose a login for this project. Quack asks for it, checks
whose it is and keeps the token, which the extension never sees.
API 8: for an apiKey account, set or replace the shared key using
Quack's masked prompt. Each project must approve use separately.

**Parameter** `account` from `"accounts"` in permissions

**Parameter** `options.server` suggested when quack.json names no server. The user can change it.

**Returns** the login, or undefined if the user gave up

**Throws** QuackError "SignedOut" if the login doesn't work

### ctx.send

```ts
send(url: string, options: SendOptions): Promise<Response | undefined>
```

Changes something on a server with the user's account. Quack shows the
account, the address, the body and your summary, and sends it only if the
user agrees. Needs `"write": true` in the account. Redirects are not followed.

**Returns** undefined if the user declined

**Throws** QuackError "SignedOut"

```ts
const res = await ctx.send("https://api.example.com/items", {
  account: "example", summary: "Add an item", body: JSON.stringify({ title }),
  headers: { "Content-Type": "application/json" },
})
if (res && !res.ok) throw new Error(`The server answered ${res.status}`)
```

### ctx.checkout

```ts
checkout(options: { readonly remote: string; readonly ref: string; readonly branch: string }): Promise<void>
```

Fetches `ref` into the local branch `branch` and switches to it. Quack
asks what to do with drafts. An existing branch only moves forward.
Needs `"git": "checkout"`. Resolves once the fetch is done.

**Throws** QuackError "Failed" if the branch has other commits or is the current one, or "Busy"

```ts
await ctx.checkout({ remote: "origin", ref: "refs/pull/42/head", branch: "pr/42" })
```

### ctx.select

```ts
select(selection: Range | readonly Range[]): Promise<void>
```

Selects text in the current document, scrolls to it and moves the focus
there. Of several selections, the first is the main one. An empty range
is a caret. Needs `"documents": "read"`. At most 1,000 selections in a
document of up to 1 MiB, without overlaps.

**Throws** QuackError "NotFound" without a document, or "InvalidArgument"

```ts
const doc = await documents.active()
if (doc) await ctx.select({ start: { line: doc.selection.start.line, character: 0 }, end: doc.selection.end })
```

### ctx.run

```ts
run(command: QuackCommand): Promise<void>
```

Runs one of Quack's own commands, as the command palette would. List it
in `"commands"` in permissions. Resolves once it has started: a save can
still be running, and after a command that opens a field, such as
"find", the other methods of `ctx` fail with "UserMoved".

**Throws** QuackError "PermissionDenied", or "Failed" if it isn't available here

```ts
await ctx.run("save")
```

### ctx.prepareRun

```ts
prepareRun(reset?: boolean): Promise<"clean" | "saved" | "disk" | "reset">
```

API 2. With permissions.targets, offer to save named drafts before running.
Wait for outstanding writes. Throws Cancelled on dismissal or Failed on
save failure. Pass true to clear the saved choice for this project.

### ctx.format

```ts
format(action: "document" | "selection" | "toggleOnSave"): Promise<void>
```

API 2. Apply a declared formatter or toggle format on save for this file type.

### ctx.exec

```ts
exec(program: string, target?: ProgramTarget | readonly string[], options?: {
  /** API 11. Append captured output, including any ANSI styling, to this
   * channel on completion. The returned output stays plain. */
  output?: string
  /** API 11. Receive plain output in order, batched at line boundaries.
   * The last line may lack a newline. Quack awaits each callback before
   * delivering more. Lines over 256 KiB may be skipped (truncated=true).
   * The returned output is empty. Cannot be combined with output. */
  onLines?: (text: string) => void | Promise<void>
}): Promise<ExecResult>
```

Runs a program in the project's folder and waits until it ends. Declare
it under `"programs"` in permissions, where the user approves the exact
command, or under `"customPrograms"`, for which the user types one. You
can also declare a command under targets (API 2). For those commands
supply a project path and, when declared, literal names. Quack inserts
the path and builds an anchored filter.

API 15. To pass an argument array, declare the executable name in
`permissions.executables`. Even an empty array requires separate project
approval. Quack runs the selected file directly without a shell.
Example: `await ctx.exec("java", ["-version"])`.

It waits for saves in progress first. The user can go on typing or switch
tabs, and it doesn't fail with "UserMoved". Running
the same program again stops the earlier one, whose call fails with
"Cancelled". It also stops with `ctx.signal`, when the command ends, and
after 10 minutes. At most 4 run at once.

**Throws** QuackError "PermissionDenied", "NotFound" if it isn't installed, "Cancelled", "Busy", or "Failed" if a save failed or it took too long. A program that reports errors doesn't throw, so check `code`.

```ts
// "programs": { "check": ["npx", "--no-install", "tsc", "--noEmit", "--pretty", "false"] }
const { code, output } = await ctx.exec("check")
```

### ctx.reviewPush

```ts
reviewPush(): Promise<void>
```

Shows Quack's review of what a push would send. Only the user can push.
Needs `"git": "checkout"`. Resolves at once, so end the command after it.
