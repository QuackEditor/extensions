# Testing extensions

Run `quack-ext` in the folder containing `quack.json`. Build checks and tests run without opening Quack.

## Check the build

```sh
quack-ext check . --json
quack-ext test .
```

The first command validates the manifest, bundles the code and compares registrations with the manifest. Look for `"types": "passed"`. If types were skipped, install TypeScript locally with `npm install --no-save typescript` or put `tsc` on PATH and check again. Leave `node_modules` out of the published extension.

The second command runs `src/*.test.ts` against a fake editor. Each test starts with fresh state. Use `--json` on either command for automation and check both exit codes.

## Test Count Words

The [starter](getting-started.md) gives you these tests in `src/main.test.ts`. They cover the action as well as the pure function.

```ts
import { assert, editor, run, test } from "quack/test"
import { countWords } from "./words"

test("counts the words of the current document", async () => {
  editor.setDocument("notes.txt", "one two\nthree")
  await run("count")
  assert.equal(editor.notices[0]?.text, "3 words in notes.txt")
})

test("asks for a file when none is open", async () => {
  await run("count")
  assert.equal(editor.notices[0]?.level, "warning")
})

test("ignores extra spaces", () => {
  assert.equal(countWords("  a   b "), 2)
})
```

`run` takes a command ID from your manifest. Compare observable effects with `assert.equal`. Add a test that sets the document to an empty string and expects `0 words in notes.txt`.

## Fake a service

After adding the [Show Stars command](networking.md#read-a-public-repository), append this test. Each response is tied to a method and URL. An unexpected request fails the test.

```ts
test("shows the repository star count", async () => {
  editor.respond("GET", "https://api.github.com/repos/QuackEditor/Quack", {
    body: { stargazers_count: 42 }
  })
  await run("stars")
  assert.equal(editor.notices[0]?.text, "Quack has 42 stars")
})
```

## Test a view

For the [Headings view](views-and-pages.md), import `items` and `openItem` from `"quack/test"` with the other helpers. Add this test.

```ts
test("opens the second heading", async () => {
  editor.setDocument("notes.md", "# One\nText\n# Two")
  const rows = await items("outline")
  assert.equal(rows.map(row => row.label), ["One", "Two"])
  await openItem("outline", rows[1]!.id)
  assert.equal(editor.pages[0]?.markdown, "Found on **line 3**.")
})
```

## Exercise an API 4 command

Pass a target to `run("review", { kind: "file", path: "src/a.ts" })` to simulate invoking a menu command. Use `editor.answer(["First", "Third"])` for a multi-select prompt, `[]` for an empty selection and `undefined` for Escape. Supply report data with `editor.setSymbols`, `editor.setDiagnostics` and `editor.setGitDiff`. The fake records clipboard writes in `editor.copied`, action lists in `editor.pages` and proposed edits in `editor.previews`. Recording a preview leaves the document unchanged.

## Test an inline hint or a WebView

- [`provideHints`](inline-hints.md#providehints) runs the registered provider at the active document's caret (API 6).
- [`editor.webView(id)`](webviews.md#editorwebview) returns a simulated page after its command runs (API 7). Move it and compare object identity, inspect messages and program input, then close it to test cleanup.

## Cover the boundaries

- Use `editor.answer` to pick an item by label, submit text or cancel with `undefined`.
- Use `editor.emit` to exercise edit, save and activation listeners. Inspect `editor.refreshed`.
- Use `editor.setFile` separately from `setDocument` to test a saved file and a different draft.
- Use `assert.rejects` to check an expected error code. See the [test API](api/test.md) for all fixtures.

The fake editor records actions such as `ctx.run`. It cannot verify real focus, process output, approvals or layout. Reload the folder in a disposable local project and check those behaviors before publishing.
