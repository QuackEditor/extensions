# Programs, tests and formatters

Use a fixed program for a project check, a test target for a selected file or test name, and a formatter for a draft. Declare each under `permissions` in `quack.json`.

## Run a program

Declare `"programs": { "check": ["go", "vet", "./..."] }` and import `ui` from `"quack"`. Inside a command, convert simple Go diagnostics to zero-based positions.

```ts
const { code, output, truncated } = await ctx.exec("check")
const problems = output.split("\n").flatMap(line => {
  const match = /^(.+?):(\d+):(\d+): (.+)$/.exec(line)
  if (!match) return []
  return [{ path: match[1]!, position: { line: Number(match[2]) - 1,
    character: Number(match[3]) - 1 }, message: match[4]! }]
})
await ui.setProblems(problems)
if (truncated || (code !== 0 && !problems.length)) await ui.notify("Check the tool output", "warning")
```

`ctx.exec` runs a program in the project's folder and returns its exit code and output. `ui.setProblems` lists errors in the Problems panel, where a click goes to the place. Each list replaces the extension's last one. Problems of language servers stay. See the [TypeScript Check](https://github.com/QuackEditor/quack-ext-template/blob/main/examples/typescript-check/src/main.ts) and [Build](https://github.com/QuackEditor/quack-ext-template/blob/main/examples/build/src/main.ts) examples.

- With `programs` the extension chooses a program by name and can't change its arguments. The user sees the whole command, and Quack asks again if it changes.
- With `customPrograms`, Quack asks for the command the first time and shows what will run. It keeps the command for the project outside of the project's folder, and the extension can't read or change it. **Extensions: Change Project Commands** changes or forgets it.
- There is no shell, so `&&`, `|`, `*` and `$NAME` don't work. Put those in a script. Quotes work as usual.
- Saves in progress finish first. Editing never waits for a program.
- A program stops after 10 minutes, with **Extensions: Cancel Running Commands**, when the project closes or when the command ends. So does everything that it has started, except for daemons that detach themselves, such as Gradle's.

> A program runs with your full access to the computer, like in a terminal. A command such as `npm run build` runs whatever the project says, so allow it only in projects that you trust.

## Pass arguments to an executable

Use API 15 when the extension must supply arguments. Declare simple names in `quack.json`.

```json
{ "api": 15, "permissions": { "executables": ["java", "javac"] } }
```

```ts
const result = await ctx.exec("javac", ["-d", "build", "src/Main.java"])
if (result.code === 0) await ctx.exec("java", ["-cp", "build", "Main"])
```

An array, even `[]`, requests permission to supply arbitrary arguments. Omitting it keeps the existing program ID behavior. Each executable needs separate approval for that extension and project. The editor asks on first use and when the path or symlink target changes. Handle `PermissionDenied` and `NotFound` without retrying in a loop.

Quack resolves names and launches the chosen file directly. Extensions cannot supply a path, working directory or environment. An interpreter can run arbitrary code with the user’s privileges. Prefer a fixed command when possible.

In **Settings > Project tools > Executables and search paths**, users can add `~/.orz/bin` globally and select `/opt/jdk-17/bin/java` for one extension. A server such as JDTLS can have its own `/opt/jdk-21/bin` search path and `JAVA_HOME=/opt/jdk-21`. Only the server gets those environment changes.

## Test targets and drafts

Use API 2 or later for `targets` and `formatters`. Earlier editors show an incompatible listing before installation. Put these targets under `permissions`.

```json
{ "targets": {
  "file": ["bun", "test", "{file}"],
  "one": ["go", "test", "-json", "-run", "{segments}", "{directory}"]
} }
```

```ts
const source = await ctx.prepareRun()
const result = await ctx.exec("one", { path: "cart", names: ["TestShipping", "free_at_threshold"] })
```

Declare exactly one `{file}` or `{directory}` as a separate argument. Supply a slash-separated project path without a leading `./`, or `.` for the root directory. Quack checks the target inside the project after pending saves finish. `{names}` matches any one literal name. `{segments}` matches a Go test path one level at a time. Quack escapes and anchors each name. Supply up to 500 names totalling at most 8 KiB. Every other argument stays fixed.

`ctx.prepareRun()` waits for saves and returns `"clean"` when no named files have unsaved edits. Otherwise the user chooses **Save All and Run** (`"saved"`), **Run Saved Files** (`"disk"`) or **Cancel**. Untitled tabs stay untouched. Cancelling throws `Cancelled`. A failed write throws `Failed` and identifies the file. Only an explicit “Always” choice persists. Call `ctx.prepareRun(true)` to forget it for this extension in this project. Read the resulting file from disk and ask before expanding an uncertain target.

## Formatters

Add the formatter list under `permissions`. The user installs the formatting tools.

```json
{ "formatters": [
  { "name": "Go", "files": [".go"], "command": ["gofmt"], "fragment": true },
  { "name": "dprint", "files": [".ts", ".js"], "config": ["dprint.json", "dprint.jsonc"],
    "command": ["dprint", "fmt", "--stdin", "{path}"], "local": true }
] }
```

Use `ctx.format("document")`, `ctx.format("selection")` or `ctx.format("toggleOnSave")` from a command. Quack chooses among matching suffixes by searching for the closest declared config, starting beside the file. A spec like `package.json#prettier` requires that JSON key. Declaration order breaks ties and sets the order for installed tools when there is no config. The legacy `local` flag no longer enables automatic discovery. Users must select project executables explicitly. Only approve projects whose tools and plugins you trust.

A tool reads the draft on stdin and writes the replacement on stdout. Send messages to stderr. `{path}` expands to the absolute filename. With `fragment` it receives just the selected text. Alternatively `range` appends arguments to a full-document call. Use `{start}` and `{end}` for zero-based UTF-16 offsets, `{startByte}` and `{length}` for byte offsets and lengths, or `{first}` and `{last}` for one-based inclusive lines. Quack rejects changes outside the selection. Without either mode a formatter supports only whole documents.

Manual formatting has a ten-second limit and one undo step. Save and Save All share a four-second formatting budget, enabled per project and suffix. Input and output are limited to 1 MiB. On failure Quack warns and writes the captured draft. If typing continues it discards stale output and keeps new edits dirty. Git saves skip formatting. In `quack-ext test`, inspect `editor.formats` and `editor.targets` without starting processes.

## Test the integration

In a [fake editor](testing.md), set the program result with `editor.setProgram` and inspect `editor.problems`. Try a failing exit code and a truncated response. For real projects, check file paths and convert any tool-specific byte columns to UTF-16 before displaying diagnostics.

See the [Go Tests](https://github.com/QuackEditor/quack-ext-go-tests), [Bun Tests](https://github.com/QuackEditor/quack-ext-bun-tests) and [Quack Format](https://github.com/QuackEditor/quack-ext-format) sources.
