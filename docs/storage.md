# Storage

Remember a choice between commands with [storage](api/quack.md#storage). Quack keeps JSON values for your extension across restarts. Windows share the same data.

## Remember the last choice

Import `storage` from `"quack"`. In the [Measure Text command](commands.md#ask-for-a-choice), replace the picker with this code. The last choice comes first the next time.

```ts
const previous = await storage.get("unit")
const choices = [
  { label: "Words", value: "words" },
  { label: "Lines", value: "lines" }
]
if (previous === "lines") choices.reverse()
const unit = await ctx.pick(choices, { title: "Count what?" })
if (!unit) return
await storage.set("unit", unit)
```

Cancel the picker and run it again. The old preference should still be first. To reset it, call `await storage.remove("unit")`. An absent key reads as `null`.

## Remember a choice per project

With API 3, `storage.project` has its own 1 MiB allowance per project. It uses the extension ID and the full project path. Two folders called `app` keep separate values. Moving a project gives it a new store. A missing key returns `null`.

```ts
const tabs = await ctx.listTabs()
if (!tabs.truncated) {
  await storage.project.set("group", tabs.items.map(tab => tab.path))
}
const group = await storage.project.get<string[]>("group")
```

Listing tabs needs document read access. Storage itself needs no extra permission. Call `await storage.project.remove("group")` to forget the group.

## Keep the data small

Store simple preferences or a small cache. The limit is 1 MiB. Check an older value before interpreting it after an update. Two windows can change the same key, so avoid using a read followed by a write as a lock.

Use [accounts](accounts.md) for logins. Never store tokens in preferences or write them to logs. Uninstalling an extension removes its saved data and logins.
