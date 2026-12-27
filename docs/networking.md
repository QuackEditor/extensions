# Networking

Use `http.fetch` from `"quack"` to talk to a web service. Quack checks the destination, limits the response and can cancel the request when the command ends.

## Allow a service

Add `"hosts": ["api.github.com"]` under `permissions` in the starter. Use an exact lowercase host name. A URL, port, path or wildcard will not work. List the destination of any redirects too.

## Read a public repository

Add `"stars": { "title": "Show Stars" }` to `commands`. Import `http` from `"quack"` and register this handler inside `activate`. The example uses a public endpoint and sends no project contents.

```ts
commands.register("stars", {
  async run(ctx) {
    const url = "https://api.github.com/repos/QuackEditor/Quack"
    const response = await http.fetch(url, { signal: ctx.signal })
    if (!response.ok) return ui.notify("GitHub returned " + response.status, "warning")
    const data = await response.json<{ stargazers_count?: number }>()
    if (typeof data?.stargazers_count !== "number") {
      return ui.notify("No star count in the response", "warning")
    }
    await ui.notify("Quack has " + data.stargazers_count + " stars")
  }
})
```

Run **Show Stars**. To test offline, use [editor.respond](testing.md#fake-a-service) with the same method and URL.

## Handle failures

An HTTP 404 or 429 returns a response. Inspect `ok`, `status` and the lowercased header names. A network failure rejects the call. A cancelled action should end without another prompt. The type argument of `json<T>()` helps your compiler but does not check the payload at runtime.

The [HTTP API](api/quack.md#httpfetch) limits requests to 30 seconds and replies to 3 MiB. Keep request bodies under 1 MiB. Use [accounts](accounts.md) for private data and confirmed writes.
