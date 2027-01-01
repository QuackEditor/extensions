# Types and errors

Import types from `"quack"` with `import type`. Follow [the document guide](../documents.md) to use positions, ranges and revisions.

> Generated from the latest stable Quack SDK. [All guides](../README.md)

## ErrorCode

```ts
type ErrorCode =
  /** Any other failure. */
  | "Failed"
  /** The user cancelled the command, or its signal was aborted. */
  | "Cancelled"
  /** quack.json lacks the permission. The message says which one to add. */
  | "PermissionDenied"
  /** The document has changed since the given revision. Read it again. */
  | "StaleDocument"
  /** There is no such file or open document. */
  | "NotFound"
  /** A text, response or edit is over its limit. */
  | "TooLarge"
  | "InvalidArgument"
  /** More than 64 calls are waiting for an answer. */
  | "Busy"
  /** The user went on to something else, so this command can't take the focus. */
  | "UserMoved"
  /** The request got no response. An HTTP error status is not an error. */
  | "Network"
  /** The user hasn't signed in to the account, or the login no longer works. Offer `ctx.signIn`. */
  | "SignedOut"
```

Why a call failed. Compare `code`, since messages can change.

## QuackError

```ts
class QuackError extends Error {
  constructor(code: ErrorCode, message: string)
  readonly name: "QuackError"
  readonly code: ErrorCode
}
```

## Disposable

```ts
interface Disposable {
  /** Undoes the registration. Later calls do nothing. */
  dispose(): void
}
```

## Position

```ts
interface Position {
  readonly line: number
  readonly character: number
}
```

Lines and characters start at 0. Characters count UTF-16 units, like string indexes.

## Range

```ts
interface Range {
  readonly start: Position
  readonly end: Position
}
```

`end` is not included. An empty range is a caret or a place to insert at.

## CallOptions

```ts
interface CallOptions {
  /** Stops the call with the error "Cancelled". */
  readonly signal?: AbortSignal
}
```

Options of calls that can take long.

## PickItem

```ts
interface PickItem<T> {
  readonly label: string
  /** Shown in a dimmer color at the right. */
  readonly note?: string
  /** What `pick` returns for this item. It is never shown. */
  readonly value: T
}
```

## Results

```ts
interface Results<T> {
  readonly items: readonly T[]
  readonly truncated: boolean
}
```

A bounded reply. Narrow the query when truncated is true.

## SearchHit

```ts
interface SearchHit {
  readonly path: string
  /** Zero-based line, ready for ctx.open(path, { line, character: 0 }). */
  readonly line: number
  readonly excerpt: string
}
```

## SearchResults

```ts
interface SearchResults extends Results<SearchHit> {
  /** Number of unloaded or binary named drafts skipped instead of using stale disk matches. */
  readonly skippedDrafts: number
}
```

## OpenTab

```ts
interface OpenTab {
  readonly path: string
  readonly active: boolean
  readonly dirty: boolean
  readonly pinned: boolean
  readonly loaded: boolean
}
```

## GitChange

```ts
interface GitChange {
  readonly path: string
  readonly staged: boolean
  readonly unstaged: boolean
  readonly untracked: boolean
}
```

## CommandTarget

```ts
interface CommandTarget {
  readonly kind: "file" | "folder" | "editor" | "selection" | "tab"
  readonly path: string
}
```

A right-click target. The path is relative to the project.

## SearchOptions

```ts
interface SearchOptions {
  readonly includeDrafts?: boolean
  /** API 4. Use Quack's project regular expressions. */
  readonly regex?: boolean
  readonly ignoreCase?: boolean
  readonly wholeWord?: boolean
  /** API 4. Restrict results to this project-relative directory. */
  readonly folder?: string
}
```

## GitDiff

```ts
interface GitDiff {
  readonly patch: string
  readonly truncated: boolean
  readonly skippedDrafts: number
}
```

A bounded patch for tracked project files. Check truncated and skippedDrafts before treating it as complete.

## ExtensionDiff

```ts
interface ExtensionDiff {
  readonly id: string
  readonly title: string
  readonly files: readonly DiffFile[]
}
```

API 16. A read-only native changes tab. Reuse an ID to replace its contents.
Up to 500 files, 1 MiB of JSON. Paths are labels only. No checkout or disk reads.

## DiffFile

```ts
interface DiffFile {
  readonly path: string
  readonly previousPath?: string
  readonly status?: "added" | "modified" | "removed" | "renamed" | "copied"
  /** Unified hunks starting with @@, without file headers. Up to 3000 rows per file. */
  readonly patch?: string
  readonly info?: string
  /** Zero-based source line. Omit for a file note. Unmatched notes keep their original coordinates. */
  readonly annotations?: readonly { readonly side?: "old" | "new"; readonly line?: number; readonly author?: string; readonly body: string }[]
}
```

## DocumentSymbol

```ts
interface DocumentSymbol {
  readonly name: string
  /** Zero-based source line. */
  readonly line: number
}
```

## PageAction

```ts
type PageAction =
  | { readonly label: string; readonly command: string }
  | { readonly label: string; readonly path: string; readonly position?: Position }
```

A declared command or a project location. Markdown cannot invoke commands.

## ExtensionPage

```ts
interface ExtensionPage {
  readonly title: string
  readonly markdown: string
  /**
   * API 4. Keep a read-only preview tab for this project-relative path.
   * One tab per extension and path, at most one new tab per run.
   * When you return to the tab, Quack runs the
   * optional declared refresh command with a "tab" target for that path.
   * Older hosts ignore this option. Tabs last for the current session.
   */
  readonly tab?: { readonly path: string; readonly refresh?: string }
  /** API 4. Up to 20 clickable actions. */
  readonly actions?: readonly PageAction[]
}
```

## EditPreview

```ts
interface EditPreview {
  readonly title: string
  readonly edits: readonly TextEdit[]
  /** The source revision, when edits were computed from a document read. */
  readonly revision?: string
}
```

## OutputChannel

```ts
interface OutputChannel {
  append(text: string, location?: { path: string; position?: Position }): Promise<void>
  replace(text: string, location?: { path: string; position?: Position }): Promise<void>
  clear(): Promise<void>
  /** Reveal without taking keyboard focus. Fails with UserMoved like showView. */
  show(): Promise<void>
}
```

API 11. Project-local, named output. Await writes in order. Each write
accepts up to 256 KiB of text with ANSI SGR styling. Other terminal
controls are ignored. Styles reset between writes. History keeps the latest 10,000 lines, 1 MiB and 16,384 style changes at most.
Attach a project location to make the written lines clickable.

## ProgramTarget

```ts
interface ProgramTarget {
  /** A project file or directory, relative to the root. Use "." for the root. */
  readonly path: string
  /** Literal alternatives for {names} or successive path elements for {segments}. */
  readonly names?: readonly string[]
}
```

## ExecResult

```ts
interface ExecResult {
  /** 0 usually means success. -1 if a signal ended the program. */
  readonly code: number
  /** What it printed to stdout and stderr, in order, with \n line ends and without colors. */
  readonly output: string
  /** Whether the output was over 1 MiB. Only its start is here. */
  readonly truncated: boolean
}
```

## Problem

```ts
interface Problem {
  /** Relative to the project, or absolute. A file outside of the project is listed but can't be opened. */
  readonly path: string
  /** Counts from 0, while most compilers count from 1. */
  readonly position: Position
  /** "error" by default. */
  readonly severity?: "error" | "warning"
  /** At most 1,000 characters. */
  readonly message: string
  /** Such as "TS2322". */
  readonly code?: string
}
```

## QuackCommand

```ts
type QuackCommand =
  | "addCursorAbove" | "addCursorBelow" | "deleteLine" | "duplicateLineDown" | "duplicateLineUp" | "expandSelection"
  | "find" | "findInProject" | "findNext" | "findPrevious" | "goBack" | "goForward" | "goToLastEdit" | "goToLine"
  | "goToMatchingBracket" | "goToSymbol" | "indentWithSpaces" | "indentWithTabs" | "insertLineAbove"
  | "insertLineBelow" | "joinLines" | "lastTab" | "lowercase" | "moveLineDown" | "moveLineUp" | "newTab"
  | "nextChangedFile" | "nextGitChange" | "nextTab" | "previousChangedFile" | "previousGitChange" | "previousTab"
  | "quickOpen" | "redo" | "reopenTab" | "replace" | "revealFile" | "save" | "saveAll" | "selectAll"
  | "selectAllOccurrences" | "selectBrackets" | "selectLine" | "selectNextOccurrence" | "shrinkSelection"
  | "sortLinesAscending" | "sortLinesDescending" | "splitSelection" | "switchTest" | "toggleBranchPanel"
  | "toggleComment" | "toggleFileBlame" | "toggleGitView" | "toggleLineBlame" | "toggleProblems" | "toggleWordWrap"
  | "trimWhitespace" | "undo" | "uppercase"
```

The commands that `ctx.run` accepts.

## CommandHandler

```ts
interface CommandHandler {
  run(ctx: CommandContext): Promise<void> | void
}
```

## Icon

```ts
type Icon =
  | "flask" | "play" | "file-play" | "cursor" | "refresh" | "trash" | "output"
  | "branch" | "check" | "clock" | "close" | "commit" | "dot" | "download" | "file" | "folder" | "info"
  | "merge" | "pencil" | "plus" | "search" | "tag" | "upload" | "warning"
```

## Color

```ts
type Color = "blue" | "dim" | "green" | "purple" | "red" | "yellow"
```

## ViewItem

```ts
interface ViewItem {
  /** Identifies the item in the whole view, also after a refresh. 1 to 200 characters. */
  readonly id: string
  /** One line. */
  readonly label: string
  /** Shown in a dimmer color at the right. Keep it short. */
  readonly note?: string
  readonly icon?: Icon
  /** Of the icon. "dim" by default. */
  readonly color?: Color
  /** Whether the item has children. Quack asks `items` for them once the user expands it. */
  readonly expandable?: boolean
  /** API 13. On expandable items, click the label or press Enter to open. The arrow still toggles children. */
  readonly openOnClick?: boolean
  /** API 11. Suggest opening this branch. Quack follows one suggestion per list and respects manual collapse. */
  readonly expanded?: boolean
  /** Entries of the context menu. `action` runs them. At most 20. */
  readonly menu?: readonly { readonly id: string; readonly label: string }[]
}
```

## BackgroundHandler

```ts
type BackgroundHandler = (
  event: { type: "attach" | "detach" } | { type: "input" | "output", message: Json },
  port: {
    /** Write a line to the declared program. */
    send(message: Json): void
    /** Post a line to the connected WebProcess handler, if present. */
    post(message: Json): void
    /** API 10. Update declared process counters. For persistent items pass a
     * map of opaque keys to revisions. Returns false if saving failed. */
    setStatus(counts: Readonly<Record<string, number | Readonly<Record<string, string>>>>): boolean
    /** API 10. Last saved keys and revisions for this process and project. */
    savedStatus(id: string): Readonly<Record<string, string>> | null
  }
) => boolean
```

API 9, Linux. Export a synchronous handle function from the .ts entry in
permissions.backgroundProcesses. It runs in a separate runtime with no
editor or storage APIs. Each message is JSON, up to 1 MiB. Return true
while work should continue with no view. Return false to exit when idle.
Attach and detach occur on each connection. A new editor can reconnect
to the same project, extension, grant and program after a restart.

## WebProcess

```ts
interface WebProcess {
  /** Approved local workspace directories, working directory first. Empty outside workspaces. */
  readonly workspaceFolders?: readonly string[]
  /** Await sends to preserve order. One JSON value per line, up to 1 MiB. */
  send(message: Json): Promise<void>
  stop(): Promise<void>
}
```

API 7. One approved JSON lines connection per live WebView.

## WebView

```ts
interface WebView {
  /** API 10. True when displayed, independently of keyboard focus. */
  readonly visible: boolean
  onVisibilityChange(handler: (visible: boolean) => void): Disposable
  /** API 16. Update this tab and sidebar heading without reopening the view.
   * Quack displays a single line of up to 160 characters. Pass "" to restore the manifest title. */
  setTitle(title: string): Promise<void>
  /** Send up to 256 KiB of JSON after onOpen. */
  postMessage(message: Json): Promise<void>
  /** Moving the view leaves it, its page and its process alive. */
  onDispose(handler: () => void): Disposable
  /** Runs the approved command until stopped or closed. API 9 background processes can reattach. */
  startProcess(id: string, handler: {
    onMessage(message: Json): void | Promise<void>
    onExit?(reason: string): void | Promise<void>
  }): Promise<WebProcess>
}
```

## WebViewProvider

```ts
interface WebViewProvider {
  /** Also called after a renderer recovery. Restore state without restarting the process. */
  onOpen?(ctx: CommandContext, view: WebView): void | Promise<void>
  onMessage(ctx: CommandContext, view: WebView, message: Json): void | Promise<void>
}
```

## ViewButton

```ts
interface ViewButton {
  readonly command: string
  readonly icon: Icon
  readonly tooltip?: string
  readonly disabled?: boolean
}
```

## ViewProvider

```ts
interface ViewProvider {
  /** API 11. Up to 12 declared commands. Called with the root items on refresh. */
  buttons?(): readonly ViewButton[]
  /**
   * Returns the rows below `parent`, or the top rows without one. At most
   * 1,000. Quack calls it when the user opens the view or expands an item,
   * and after a refresh. It shows the old rows until the new ones arrive.
   */
  items(ctx: { readonly signal: AbortSignal }, parent?: string): Promise<readonly ViewItem[]> | readonly ViewItem[]
  /** Called when the user opens an item that isn't expandable. A newer one cancels it. */
  open?(ctx: CommandContext, item: string): Promise<void> | void
  /** Called with the id of the chosen entry of an item's menu. */
  action?(ctx: CommandContext, item: string, action: string): Promise<void> | void
}
```

## InlineHint

```ts
interface InlineHint {
  readonly text: string
  /** Omit to insert at the caret. A replacement must touch or contain the caret. */
  readonly range?: Range
}
```

A suggestion for the original draft. Newlines are allowed in either form.

## InlineHintLines

```ts
interface InlineHintLines {
  /** Text on either side of the cursor, preserving the original line endings. */
  readonly prefix: string
  readonly suffix: string
  /** Surrounding lines in document order without line endings or the cursor line. */
  readonly beforeLines: readonly string[]
  readonly afterLines: readonly string[]
  readonly beforeCursor: string
  readonly afterCursor: string
  /** The requested window exceeded the byte limit. */
  readonly truncated: boolean
}
```

## InlineHintContext

```ts
interface InlineHintContext {
  /** One indentation level for this draft, a tab or spaces. Older hosts may omit it. */
  readonly indentUnit?: string
  /** API 8. Opaque identity for this open draft, stable across revisions in this window. */
  readonly draftId: string
  /** Project-relative path, omitted for untitled drafts. */
  readonly path?: string
  readonly language: string
  readonly revision: string
  readonly position: Position
  readonly trigger: "automatic" | "manual"
  /** Pass this to asynchronous work so it stops when the user moves on. */
  readonly signal: AbortSignal
  /**
   * Read from this request's draft. Counts exclude the current line.
   * Each side supports 0 to 500 lines and up to 64 KiB, including the
   * current line fragment. Needs documents read or edit permission.
   */
  readLines(options: { readonly beforeLines: number; readonly afterLines: number }): Promise<InlineHintLines>
}
```

## InlineHintProvider

```ts
interface InlineHintProvider {
  /**
   * Return up to 20 suggestions in priority order, or [] to decline.
   * Each text may contain up to 16 KiB and 200 line breaks. Ranges
   * span at most 64 KiB within 500 lines of the cursor. Invalid
   * alternatives are skipped. Pass ctx.signal to http.fetch.
   */
  provide(ctx: InlineHintContext): Promise<readonly InlineHint[]>
}
```

## ActiveDocument

```ts
interface ActiveDocument {
  /** Relative to the project, with forward slashes. */
  readonly path: string
  readonly revision: string
  /** The main selection. */
  readonly selection: Range
  /** All selections, with the main one first. At most 1,000. */
  readonly selections: readonly Range[]
}
```

## DocumentText

```ts
interface DocumentText {
  /** Lines end in "\n", or "\r\n" if the file has those. */
  readonly text: string
  /** Pass it to `edit`. */
  readonly revision: string
}
```

## TextEdit

```ts
interface TextEdit {
  readonly range: Range
  readonly text: string
}
```

## Login

```ts
interface Login {
  /** For an API key, the service title from the manifest. */
  readonly name: string
  /** True when a shared API key could only be kept in the current host process. */
  readonly sessionOnly?: boolean
  /** With the port, if it isn't 443. */
  readonly server: string
}
```

## GitRemote

```ts
interface GitRemote {
  readonly name: string
  /** In lowercase. For SSH this can be an alias from the user's SSH settings. */
  readonly server: string
  /** Without slashes around it and without ".git", such as "owner/name". */
  readonly path: string
}
```

## GitStatus

```ts
interface GitStatus {
  /** Empty if no branch is checked out. */
  readonly branch: string
  /** The full commit ID, or empty before the first commit. */
  readonly head: string
  /** The first line of the last commit message. */
  readonly subject: string
  /** Where the branch was pushed to, as of the last fetch or push, or null. */
  readonly pushed: { readonly remote: string; readonly branch: string; /** Whether nothing is left to push or pull. */ readonly upToDate: boolean } | null
  readonly remotes: readonly GitRemote[]
}
```

## SendOptions

```ts
interface SendOptions {
  /** From `"accounts"` in permissions. */
  readonly account: string
  /** "POST" by default. */
  readonly method?: "POST" | "PUT" | "PATCH" | "DELETE"
  /** Accept, Accept-Language, Content-Type, If-None-Match, If-Modified-Since, User-Agent and names that end in -Version. */
  readonly headers?: Readonly<Record<string, string>>
  /** At most 1 MiB. */
  readonly body?: string
  /** Tells the user what this does, in one line. */
  readonly summary: string
}
```

## FetchOptions

```ts
interface FetchOptions extends CallOptions {
  /**
   * Adds the user's login for this account. The URL must be on its server,
   * the method GET or HEAD, and the headers those that `ctx.send` allows.
   * API 8: accounts declared with apiKey instead allow only POST to
   * exact paths listed in apiKey.post. The host attaches a bearer key.
   * Redirects are not followed. Use `ctx.send` to change something.
   */
  readonly account?: string
  /** "GET" by default. */
  readonly method?: "GET" | "HEAD" | "POST" | "PUT" | "PATCH" | "DELETE"
  readonly headers?: Readonly<Record<string, string>>
  /** At most 1 MiB. */
  readonly body?: string
}
```

## Response

```ts
interface Response {
  readonly status: number
  /** Whether the status is 200 to 299. */
  readonly ok: boolean
  /** After redirects. */
  readonly url: string
  /** Names are in lowercase. */
  readonly headers: Readonly<Record<string, string>>
  text(): Promise<string>
  /** Parses the body. The type is not checked, so validate what matters. */
  json<T = unknown>(): Promise<T>
}
```

## Json

```ts
type Json = null | boolean | number | string | readonly Json[] | { readonly [key: string]: Json }
```

What JSON can hold.

## ProjectStorage

```ts
interface ProjectStorage {
  get<T extends Json = Json>(key: string): Promise<T | null>
  set(key: string, value: Json): Promise<void>
  remove(key: string): Promise<void>
}
```

## Annotation

```ts
type Annotation = ({ readonly line: number; readonly range?: never } | { readonly range: Range; readonly line?: never }) & {
  readonly color: Color
  /** Up to 40 characters. The first label on a line appears after the code when there is room. */
  readonly label?: string
}
```

API 5. Tint a whole source line (from 0) or a nonempty UTF-16 range.
