# WebViews and interactive programs

**API 7 · Linux · local projects.** Use a WebView for an HTML interface that can move between an editor tab and the right sidebar. [Codex for Quack](https://github.com/QuackEditor/quack-ext-codex) keeps a conversation running while you move the chat. For a tree or a Markdown report, see [views and pages](views-and-pages.md).

This guide uses the [API 7 SDK](https://github.com/QuackEditor/Quack/blob/20fdefe8b321d4c695dee4bfd01a0bd828ec70cd/extensions/sdk/quack.d.ts). Use matching builds of `quack`, `quack-ext` and `quack-webview`. The [generated reference](api/quack.md) follows stable Quack releases.

## Declare a page and a program

Try a round trip without an account or model. The example runs `cat` in the project directory. It echoes each line of JSON so you can watch messages travel through the extension. Start with `quack-ext new echo`, replace `quack.json` and `src/main.ts`, add `chat.html` at the root and replace the starter test with the [test below](#editorwebview).

```json
{
  "id": "example.echo",
  "name": "Echo",
  "version": "0.1.0",
  "api": 7,
  "main": "src/main.ts",
  "commands": {
    "side": { "title": "Open Chat" },
    "tab": { "title": "Open Chat in Tab" }
  },
  "webviews": {
    "chat": { "title": "Echo", "entry": "chat.html" }
  },
  "permissions": {
    "processes": { "echo": ["cat"] }
  }
}
```

A manifest can declare up to 20 WebViews and 10 interactive programs. A view needs a title of up to 40 characters and a relative `.html` path inside the extension. Omit `permissions.processes` if the page needs no child program. Use [`ctx.exec` for one-shot commands](tools.md).

## webviews.register

Put this in `src/main.ts`. Register the provider in `activate`. Keep state on the live `WebView` or in a map keyed by it. A command ends as soon as it has shown the view.

```ts
import { commands, webviews, type WebProcess, type WebView } from "quack"

export function activate(): void {
  const running = new Map<WebView, WebProcess>()

  webviews.register("chat", {
    async onOpen(_, view) {
      if (!running.has(view)) {
        const child = await view.startProcess("echo", {
          onMessage: reply => view.postMessage(reply),
          onExit(reason) {
            running.delete(view)
            return view.postMessage({ error: reason })
          },
        })
        running.set(view, child)
        view.onDispose(() => running.delete(view))
      }
      await view.postMessage({ ready: true })
    },
    async onMessage(_, view, message) {
      if (typeof message === "string" && message.length <= 2048) {
        await running.get(view)?.send(message)
      }
    },
  })

  commands.register("side", {
    async run(ctx) { await ctx.showWebView("chat", { location: "right" }) },
  })
  commands.register("tab", {
    async run(ctx) { await ctx.showWebView("chat", { location: "tab" }) },
  })
}
```

## ctx.showWebView

`await ctx.showWebView(id, { location })` returns the live `WebView`. The default location is `"right"`. Pass `"tab"` with the same ID to move it. Each position holds one WebView. If a different page occupies the destination, Quack returns `Busy` and leaves both views in place.

- **Open** starts the browser asynchronously. Wait for `onOpen(ctx, view)` to send initial state. The first use may offer a WebView runtime download.
- **Move to Tab** and **Dock Right** preserve the page, draft, process and pending requests. Switching editor tabs also leaves the view alive.
- **Recover** a restarted renderer by sending a fresh snapshot in `onOpen`. Reuse the existing child if it is still running.
- **Close** releases the browser and stops its child. Use `view.onDispose(handler)` to clear timers and references. Reloading extensions, revoking permission and quitting also end the session.

## window.quack

Put this in `chat.html`. Use a self-contained UTF-8 page up to 1 MiB. Inline the CSS and JavaScript. The browser has a DOM, while the TypeScript extension runs separately in the extension host.

```html
<title>Echo</title>
<style>
  body {
    background: var(--quack-background);
    color: var(--quack-foreground);
    font: var(--quack-size) var(--quack-font);
  }
  input, button { font: inherit }
  button { background: var(--quack-accent) }
</style>
<form>
  <input aria-label="Message" maxlength="2048" required>
  <button disabled>Send</button>
</form>
<pre aria-live="polite"></pre>
<script>
  const input = document.querySelector("input")
  const button = document.querySelector("button")
  const output = document.querySelector("pre")
  window.quack.onMessage(message => {
    if (message.ready) button.disabled = false
    else if (message.error) {
      output.textContent = message.error
      button.disabled = true
    } else output.textContent = message
  })
  document.querySelector("form").onsubmit = event => {
    event.preventDefault()
    if (button.disabled) return
    window.quack.postMessage(input.value)
    input.value = ""
  }
</script>
```

Register the listener before `DOMContentLoaded`. Only packaged pages get this bridge. Quack blocks remote navigation and external resources. Use text nodes for untrusted output.

| Direction | Send | Receive | JSON limit |
| --- | --- | --- | --- |
| Page to extension | `window.quack.postMessage(value)` | `onMessage(ctx, view, value)` | 64 KiB |
| Extension to page | `await view.postMessage(value)` | `window.quack.onMessage(handler)` | 256 KiB |

The page listener returns a disposable. Call its `dispose()` method to unsubscribe. Each incoming page action gets a fresh command context. Validate the action before using an editor capability. Keep credentials, process handles and protocol decisions in the host.

Theme changes update the CSS variables `--quack-background`, `--quack-panel`, `--quack-foreground`, `--quack-muted`, `--quack-border`, `--quack-accent`, `--quack-error`, `--quack-success`, `--quack-font`, `--quack-mono` and `--quack-size`.

## WebProcess

`await view.startProcess(id, { onMessage, onExit })` starts one declared program per live WebView. The array in `permissions.processes` fixes the executable and arguments. The program runs with the user's account access. Quack shows the exact command during project approval. Explain what data it can read and send.

- `await child.send(value)` writes one JSON value followed by a newline. Await each send to preserve order.
- `onMessage(value)` receives one parsed JSON value at a time from standard output. Keep logs on standard error. Each JSON line can be up to 1 MiB. Invalid output ends the program.
- `await child.stop()` requests termination. The optional `onExit(reason)` reports an exit while the view remains open.

For a real agent, translate specific page actions into protocol requests. [Codex's session code](https://github.com/QuackEditor/quack-ext-codex/blob/main/src/chat.ts) handles streaming, cancellation and approvals. It keeps the thread ID in the extension and sends presentation state to the page.

## editor.webView

Put this test in `src/main.test.ts`. The fake editor starts no browser or executable. Use `page.postMessage` to simulate page input and `page.output` to simulate a reply from the program.

```ts
import { assert, editor, run, test } from "quack/test"

test("moving chat preserves the child", async () => {
  await run("side")
  const page = editor.webView("chat")!
  assert.equal(page.program, "echo")
  await page.postMessage("Hello")
  assert.equal(page.input, ["Hello"])
  await run("tab")
  assert.ok(page === editor.webView("chat"))
  assert.equal(page.location, "tab")
  await page.output("Hello")
  assert.equal(page.messages, [{ ready: true }, "Hello"])
  page.close()
  assert.equal(editor.webView("chat"), undefined)
})
```

Run `quack-ext check .` and `quack-ext test .` in the extension folder. Load it in Quack, choose **Echo: Open Chat**, send a message and type a second draft. Choose **Move to Tab**, send the draft and **Dock Right**. Both moves should preserve the running session.
