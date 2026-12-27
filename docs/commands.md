# Commands

A command pairs an ID in `quack.json` with a handler in `activate`. Use the ID in code and the title for the command palette.

## Ask for a choice

In the [starter](getting-started.md), replace the `commands` section with these entries and keep its existing permission to read documents.

```json
{
  "commands": {
    "count": { "title": "Count Words", "shortcut": "Ctrl+Alt+K W" },
    "measure": { "title": "Measure Text" }
  }
}
```

Add this registration **inside** `activate`, next to the original `count` handler. It uses the starter's imports.

```ts
commands.register("measure", {
  async run(ctx) {
    const unit = await ctx.pick([
      { label: "Words", value: "words" },
      { label: "Lines", value: "lines" }
    ], { title: "Count what?" })
    if (!unit) return
    const doc = await documents.active()
    if (!doc) return ui.notify("Open a file first", "warning")
    const { text } = await documents.read(doc.path, { signal: ctx.signal })
    const n = unit === "words" ? countWords(text) : text.split("\n").length
    await ui.notify(n + " " + unit)
  }
})
```

Save the files and run **Extensions: Reload**. With `one two` on the first line and `three` on the second, **Measure Text** returns **3 words** or **2 lines**. A trailing newline adds another line.

## Shortcuts

A shortcut is a suggestion. Use Ctrl, Alt or a function key. For `Ctrl+Alt+K W`, press the chord, release it and press W. Quack's bindings, the user's choices and earlier extensions take priority. Make the command easy to find by title too.

## Focus and cancellation

Quack starts the host on demand. Use `activate` to register commands, views and listeners. Put the work inside an action. Pass `ctx.signal` to slow calls and await their results. The signal ends with the command or when the user cancels it.

Only a running user action can take focus. Use [ctx.prompt](api/context.md#ctxprompt) for one line of input. Both prompting and picking can return `undefined` when dismissed. If the user has moved on, let `UserMoved` end the command instead of reopening the prompt. For other long-running work see [cancellation](api/globals.md#abortsignal).

## Run an editor command

To save from an action, add `"commands": ["save"]` **inside permissions** and use `await ctx.run("save")`. The promise resolves when the action starts. A save may still be pending. After an action such as `find` opens a field, end your command.

The [QuackCommand list](api/types.md#quackcommand) contains the allowed IDs. For output, use [ui.notify](api/quack.md#uinotify) for a brief message, [ui.setStatus](api/quack.md#uisetstatus) for a short label, or [ui.setProblems](tools.md) for diagnostics.
