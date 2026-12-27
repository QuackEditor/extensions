# Troubleshooting

Start with `quack-ext check . --json` and `quack-ext test .`. Run both from the folder that contains `quack.json`. Then open **Settings → Extensions** in the project where the problem occurs.

## A command is missing

Use a local project. Check that the extension is loaded and that the ID under `commands` matches `commands.register` exactly. Search by title in the command palette. A shortcut may already belong to another command.

Save your changes and choose **Extensions: Reload**. A stale `.quack/` directory can show a different API in your editor. Run `quack-ext types .` with the helper from your installed Quack.

## Find the log

`console.log` and the other [console methods](api/globals.md#console) write to `quack/extensions/<id>/log.txt` under the state directory, typically `~/.local/state` on Linux. Log a step name, error code or count. Keep tokens and private document text out of logs.

## Recover from an error

Catch `QuackError` and compare its `code`. Read the message for context. See [all error codes](api/types.md#errorcode).

| Code | What to try |
| --- | --- |
| `PermissionDenied` | Check the manifest and the current project's grants. |
| `StaleDocument` | Read a new revision and recalculate every edit. |
| `UserMoved` | End the command. The user has changed focus. |
| `Cancelled` | Stop pending work and let the user start again. |
| `NotFound` | Recheck the file, active tab, repository or installed executable. |
| `TooLarge` | Limit the input before sending it. Check the method's size limit. |
| `Busy` | Await pending calls and bound parallel work. |
| `SignedOut` | Offer to sign in again from a command. |
| `Network` | Check the exact host and connection. Inspect HTTP status separately. |

## The extension stops

Use **Extensions: Cancel Running Commands** to stop a long operation. Code that runs for over a second without yielding can be stopped. Split large loops into chunks and yield with `await new Promise<void>(done => setTimeout(done, 0))`. Check `ctx.signal.throwIfAborted()` between chunks.

All extensions in a window share a 256 MiB memory budget. A host failure can affect other extensions too. After three crashes, reload extensions to try again. Reduce retained data and reproduce with a small project.

## An update is missing

Compare the registered repository, tag and manifest version. The registry needs a stable numeric tag and a matching version. Allow time for both scheduled jobs and refresh **Settings → Extensions**. See [release updates](publishing.md#release-updates).
