# Test API

Import helpers from `"quack/test"`. See [testing](../testing.md) for a working test.

> Generated from the latest stable Quack SDK. [All guides](../README.md)

Only in *.test.ts, run by `quack-ext test`.

## test

```ts
function test(name: string, run: () => void | Promise<void>): void
```

Adds a test. Each one gets a new extension and an empty fake editor.

## run

```ts
function run(command: string, target?: CommandTarget): Promise<void>
```

Runs a command like the user would, and fails if the command fails.

## provideHints

```ts
function provideHints(language: string, trigger?: "automatic" | "manual"): Promise<InlineHint[]>
```

Ask the provider at the active fake document's main caret.

## buttons

```ts
function buttons(view: string): Promise<import("quack").ViewButton[]>
```

Asks a view for its rows, like opening it or expanding `parent` would.

## items

```ts
function items(view: string, parent?: string): Promise<ViewItem[]>
```

## openItem

```ts
function openItem(view: string, item: string): Promise<void>
```

Opens an item of a view, like a click.

## runAction

```ts
function runAction(view: string, item: string, action: string): Promise<void>
```

Runs an entry of the menu of an item.

## assert

### assert.ok

```ts
ok(value: unknown, message?: string): asserts value
```

### assert.equal

```ts
equal<T>(got: T, want: T): void
```

Compares objects and arrays by their content.

### assert.rejects

```ts
rejects(f: () => Promise<unknown>, code?: string): Promise<void>
```

Expects an error, with this `code` if given.

## FakeResponse

```ts
interface FakeResponse {
  /** 200 by default. */
  readonly status?: number
  readonly headers?: Readonly<Record<string, string>>
  /** Anything but a string is sent as JSON. */
  readonly body?: Json
}
```

## FakeWebView

```ts
interface FakeWebView {
  /** Last title requested, or undefined before setTitle. */
  readonly title: string | undefined
  setVisible(visible: boolean): void
  readonly location: "right" | "tab"
  readonly messages: readonly Json[]
  readonly program: string | undefined
  readonly input: readonly Json[]
  postMessage(message: Json): Promise<void>
  output(message: Json): Promise<void>
  close(): void
}
```

A test page and its simulated JSON lines program. No browser or child is started.

## editor

### editor.webView

```ts
webView(id: string): FakeWebView | undefined
```

### editor.setDocument

```ts
setDocument(path: string, text: string, options?: { readonly selection?: Range; readonly selections?: readonly Range[]; readonly active?: boolean }): void
```

Opens a document or replaces its text, like typing would. It becomes the current tab by default.

### editor.text

```ts
text(path: string): string
```

The text of an open document.

### editor.selections

```ts
selections(path: string): readonly Range[]
```

The selections of an open document, with the main one first.

### editor.setProgram

```ts
setProgram(name: string, result: Partial<ExecResult> | undefined): void
```

Sets what `ctx.exec` returns for a program, with code 0 and no output by default. Undefined closes the field in which the user types the command.

### editor.executed

```ts
readonly executed: readonly string[]
```

The programs that `ctx.exec` was asked to run, in order.

### editor.targets

```ts
readonly targets: readonly (ProgramTarget | undefined)[]
```

### editor.argv

```ts
readonly argv: readonly (readonly string[] | undefined)[]
```

Argument arrays passed to exec, or undefined for a fixed command.

### editor.formats

```ts
readonly formats: readonly string[]
```

### editor.annotations

```ts
annotations(path: string): readonly Annotation[]
```

This extension's current annotations on a document.

### editor.problems

```ts
readonly problems: readonly Problem[]
```

What `ui.setProblems` set last.

### editor.ran

```ts
readonly ran: readonly QuackCommand[]
```

What `ctx.run` ran, in order. The fake editor only records it.

### editor.setFile

```ts
setFile(path: string, text: string): void
```

Adds a file for `project.readFile`.

### editor.respond

```ts
respond(method: string, url: string, response: FakeResponse): void
```

Sets the response to a request, in place of an earlier one. A request without one fails the test.

### editor.answer

```ts
answer(value: string | readonly string[] | undefined): void
```

Answers the next `pick` with the label of an item, or the next `prompt` with a text. The answer to `signIn` is the account name, and to `send` it is "send". Undefined closes any of them.

### editor.emit

```ts
emit(name: "change" | "save" | "activate", event: { readonly path: string }): Promise<void>
```

Sends an event to the listeners.

### editor.setGitChanges

```ts
setGitChanges(changes: readonly GitChange[]): void
```

Sets what `git.status` returns.

### editor.drafts

```ts
readonly drafts: readonly string[]
```

Literal text passed to ctx.newDraft.

### editor.setGit

```ts
setGit(status: GitStatus): void
```

### editor.signIn

```ts
signIn(account: string, login: Login): void
```

Signs in without asking.

### editor.links

```ts
readonly links: readonly string[]
```

What `ctx.openExternal` opened.

### editor.checkouts

```ts
readonly checkouts: readonly { readonly remote: string; readonly ref: string; readonly branch: string }[]
```

### editor.pushReviews

```ts
readonly pushReviews: number
```

How often `ctx.reviewPush` was called.

### editor.requests

```ts
readonly requests: readonly { readonly account: string; readonly url: string; readonly method: string; readonly headers: Readonly<Record<string, string>>; readonly body: string }[]
```

### editor.notices

```ts
readonly notices: readonly { readonly text: string; readonly level: "info" | "warning" }[]
```

### editor.sounds

```ts
readonly sounds: readonly ("completion" | "notification" | "warning")[]
```

Requested cues in order. Tests never open an audio device.

### editor.opened

```ts
readonly opened: readonly { readonly path: string; readonly position?: Position | { readonly symbol: string } }[]
```

### editor.output

```ts
output(name: string): string
```

### editor.shownOutput

```ts
readonly shownOutput?: string
```

### editor.pages

```ts
readonly pages: readonly ExtensionPage[]
```

### editor.diffs

```ts
readonly diffs: readonly ExtensionDiff[]
```

### editor.copied

```ts
readonly copied: readonly string[]
```

### editor.previews

```ts
readonly previews: readonly EditPreview[]
```

### editor.setDiagnostics

```ts
setDiagnostics(items: readonly Problem[]): void
```

### editor.setSymbols

```ts
setSymbols(items: readonly DocumentSymbol[]): void
```

### editor.setGitDiff

```ts
setGitDiff(result: GitDiff): void
```

### editor.refreshed

```ts
readonly refreshed: readonly string[]
```

The views that were refreshed, in order.

### editor.statusCounts

```ts
readonly statusCounts: Readonly<Record<string, number>>
```

### editor.status

```ts
readonly status: { readonly text: string; readonly command?: string } | null
```

### editor.view

```ts
readonly view: string | undefined
```

The last view opened with `ctx.showView`.
