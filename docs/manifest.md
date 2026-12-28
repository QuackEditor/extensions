# The extension manifest

Quack reads `quack.json` at the root of your extension to discover its commands and views before it starts your code. Here is the manifest from `quack-ext new duckling`.

```json
{
  "$schema": "./.quack/manifest.schema.json",
  "id": "example.duckling",
  "name": "duckling",
  "version": "0.1.0",
  "api": 1,
  "main": "src/main.ts",
  "commands": {
    "count": { "title": "Count Words" }
  },
  "permissions": {
    "documents": "read"
  }
}
```

## Identity and versions

Pick your own lowercase `publisher.name` before you publish. Keep it stable. Quack uses the ID for stored data and settings. The repository address also matters for upgrades and trust.

- `name` appears in the UI. Use a short, recognizable name.
- `version` is your extension release, for example `1.2.0`. Match it to the [release tag](publishing.md).
- `api` is the minimum Quack extension API your code needs. Choose the lowest level that includes your features. An older editor can show a listing as incompatible before installation.

| API | Features added |
| --- | --- |
| 1 | [Commands](commands.md), [views and pages](views-and-pages.md), documents and services |
| 2 | [Test targets and formatters](tools.md) |
| 3 | [Project commands](project-commands.md), project storage, [themes and snippets](packs.md) |
| 4 | [On-demand tools](on-demand.md), clipboard writes and file associations |
| 5 | [Document annotations](documents.md#annotate-a-draft) |
| 6 | [Inline hint providers](inline-hints.md) |
| 7 | [Packaged WebViews and interactive programs](webviews.md) |

Check the [stable manifest schema](api/manifest.md#api) for released levels. For a development build, run `quack-ext types .` from that build and check the `api` values in `.quack/manifest.schema.json`.

## Entry points

With `main`, point to a TypeScript file that exports a synchronous `activate` function. Declare a command, a view or an inline hint provider. A WebView needs a command or another action to open it. Match every ID exactly in the code. A language server can live alongside them.

For a [language server](language-servers.md), [theme, snippet or file association pack](packs.md) without a script, omit `main`, `commands`, `views` and `permissions`. Quack reads the declarations from the manifest.

## Files and imports

Keep your implementation under `src/` and use relative imports for your own files. Import the editor API from `"quack"` and test helpers from `"quack/test"` in tests. The host has no Node.js, DOM, npm packages, `Intl` or global `fetch`. If a small library runs in that environment, include its source and license.

## Keep the types current

Run `quack-ext types .` after updating Quack to refresh `.quack/`. Edit your manifest and source files directly. The next refresh replaces the generated SDK files.

Use [manifest fields](api/manifest.md) for all constraints, [permissions](permissions.md) for access and [publishing](publishing.md#listing-details) for icons, categories and screenshots.
