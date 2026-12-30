# Permissions

Declare access in the `permissions` object in `quack.json`. Quack shows the request when someone first uses your extension in a local project. If an update asks for more access, Quack asks again.

## Choose a permission

Count Words needs only `"documents": "read"`. It counts unsaved edits. Reading files on disk would be a different feature and require `project`.

| Permission | Allows |
|---|---|
| `"clipboard": "write"` | Copy up to 1 MiB from a command while Quack has focus (API 4) |
| `"documents": "read"` | List named tabs, read open documents, selections and symbols, and hear about edits and saves |
| `"documents": "edit"` | Also edit the current tab, replace selections, preview edits, insert snippets and create editable drafts |
| `"project": "read"` | Read, find and search project files. Searching drafts and reading current diagnostics also need document read access |
| `"hosts": ["api.example.com"]` | Send https requests to these hosts |
| `"git": "read"` | Read the names of branches and remotes. Listing changed paths and reading diffs also need project read access |
| `"git": "checkout"` | Also fetch a ref into a local branch, switch to it and show the push review |
| `"commands": ["save", "undo"]` | Run these commands of Quack with `ctx.run` |
| `"executables": ["java"]` | [Supply arguments](tools.md#pass-arguments-to-an-executable) to an individually approved executable in this project (API 15) |
| `"programs": { "check": ["make", "check"] }` | Run this program, with exactly these arguments, with `ctx.exec` |
| `"processes": { "echo": ["cat"] }` | Start a fixed interactive program for a [WebView](webviews.md#webprocess), send JSON lines and read its replies (API 7) |
| `"targets": { "file": ["bun", "test", "{file}"] }` | Run a fixed command with a checked project path and optional test names (API 2) |
| `"formatters": [{ "name": "Go", "files": [".go"], "command": ["gofmt"] }]` | Give the editor a command to format drafts with standard input and output (API 2) |
| `"customPrograms": { "build": "Build command" }` | Run a command that the user types in for each project |
| `"accounts": { … }` | Use the user's login for a service |

## Combine permissions

A command that compares a draft to its saved file needs both sources. These fields go inside the manifest.

```json
{
  "permissions": {
    "documents": "read",
    "project": "read"
  }
}
```

Keep the command IDs that you register at the top level, separate from the editor commands that you allow under `permissions.commands`. See the [complete field list](api/manifest.md#permissions).

## Approval and failure

Declaring `webviews` adds packaged pages to the approval prompt. Changing a page declaration or the command in `permissions.processes` invalidates the previous grant. Moving an open page between the sidebar and a tab keeps its existing approval.

Moving to [API 4](on-demand.md) asks for approval again if your permissions now cover Git patches or the Problems panel. Draft patches need document read, Git read and project read. There is no clipboard read permission.

Use **Settings → Extensions → Permissions** to review access for the current project. Extensions are unavailable in SSH projects. If you see `PermissionDenied`, read the message to identify the missing permission, update the manifest and reload. Check [error codes](api/types.md#errorcode) in code because the wording may change.

> A permission to run a program can grant access to the whole machine. Prefer a fixed argument list, document what it does and explain which project files or plugins the tool might run.
