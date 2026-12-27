# Language servers

An extension can add a language server with `quack.json` alone. Save this complete example as `quack.json` in an empty folder.

```json
{
  "id": "example.zig",
  "name": "Zig",
  "version": "1.0.0",
  "api": 1,
  "languageServers": {
    "zls": {
      "title": "Zig Language Server",
      "command": ["zls"],
      "languages": { "zig": [".zig", ".zon"] },
      "projectFiles": ["zls.json"]
    }
  }
}
```

Files of that language then get what the server supports, including problems, hover, definitions, references, rename and semantic colors. `languages` maps a [language ID](https://microsoft.github.io/language-server-protocol/specifications/lsp/3.17/specification/#textDocumentItem) to extensions or whole file names. The server hears when those files or the `projectFiles` change on disk. `initializationOptions` goes to the server when it starts, and `settings` answers its questions about configuration.

- The user installs the server and turns on [LSP](https://github.com/QuackEditor/Quack/blob/main/docs/guide.md#language-servers). The language in the status bar is amber until they click it and allow the extension, which shows the whole command. Quack asks again if anything about the server changes.
- The server starts when the user opens one of its files, never earlier.
- Quack's [own language servers](https://github.com/QuackEditor/Quack/blob/main/docs/guide.md#language-servers) can't be replaced yet. If two extensions want the same files, the first one gets them. `quack-ext check` and **Settings > Extensions** say so.
- Syntax colors are part of Quack. For a language that it doesn't know, there are only the colors that the server sends.
- One server runs at a time, as with Quack's own.

An extension with code can add servers too, beside its commands and views.

## Try the server

Install `zls` so Quack can find it on PATH. Run `quack-ext check .` in the extension folder, then use **Extensions: Load Folder**. Open a Zig file in a local project with LSP enabled and approve the server from the status bar. Try hovering a symbol.

If it does not start, check the exact executable, language mapping and status message. Some servers require `--stdio` as a separate argument in `command`. A server is a local executable with the user's permissions. See the [language server fields](api/manifest.md#languageservers) for configuration.
