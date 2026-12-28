# Inline hint providers

**API 6.** Offer text at the caret as the user types or when they manually request a hint. Quack runs only the provider chosen for the project. See the [provider types in the SDK](https://github.com/QuackEditor/Quack/blob/20fdefe8b321d4c695dee4bfd01a0bd828ec70cd/extensions/sdk/quack.d.ts).

## Declare a provider

This extension suggests a Go error check from the current line. The manifest needs no command when it declares `inlineHints`.

```json
{
  "id": "example.go-hints",
  "name": "Go Hints",
  "version": "0.1.0",
  "api": 6,
  "main": "src/main.ts",
  "inlineHints": true,
  "permissions": { "documents": "read" }
}
```

## inlineHints.register

Register one provider in `src/main.ts`. Use `ctx.readLines` to read a window of the draft at the requested revision. An untitled draft can have no `ctx.path`.

```ts
import { inlineHints } from "quack"

export function activate(): void {
  inlineHints.register({
    async provide(ctx) {
      if (ctx.language !== "go") return []
      const line = await ctx.readLines({ beforeLines: 0, afterLines: 0 })
      if (!line.beforeCursor.endsWith("if err != nil {") || line.afterCursor) return []
      return [{ text: "\n\treturn err\n}" }]
    },
  })
}
```

In Quack, enable **Settings → Editor → Inline hints** and choose **Go Hints** under **Settings → Project tools → Inline hint provider**. In a Go file, type `if err != nil {` at the end of a line. **Tab** applies the hint and cycles through alternatives. **Escape** dismisses it.

## Read the draft and return suggestions

- `ctx.trigger` is `"automatic"` or `"manual"`. Return `[]` to decline. Pass `ctx.signal` to asynchronous work so it stops when the user moves on.
- `ctx.readLines({ beforeLines, afterLines })` requires document read or edit access. Request up to 500 surrounding lines per side. Each side is limited to 64 KiB, including the current line fragment. Check `truncated` before relying on complete context.
- `prefix` and `suffix` preserve line endings. `beforeLines` and `afterLines` exclude the current line and its fragments, which are in `beforeCursor` and `afterCursor`.
- Return up to 20 hints in priority order. Each `text` can contain up to 16 KiB and 200 line breaks. To replace text, supply a [range](api/types.md#range) touching or containing the caret, within 500 lines and 64 KiB. Quack applies the selected edit.

## provideHints

In a test, set a document and caret with `editor.setDocument`, then use `provideHints` from `"quack/test"`. It defaults to an automatic trigger.

```ts
import { assert, editor, provideHints, test } from "quack/test"

test("completes a Go error check", async () => {
  const text = "if err != nil {"
  const end = { line: 0, character: text.length }
  editor.setDocument("main.go", text, { selection: { start: end, end } })
  assert.equal(await provideHints("go", "manual"), [{ text: "\n\treturn err\n}" }])
})
```
