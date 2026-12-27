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
- `api` is the Quack API level. Quack accepts levels 1 through 4. Use at least 2 for test targets and formatters. Use 3 for [project commands](project-commands.md), project storage and [theme and snippet packs](packs.md). Use 4 for [on-demand tools](on-demand.md) and file associations. An older editor can show a listing as incompatible before installation.

## Entry points

With `main`, point to a TypeScript file that exports a synchronous `activate` function. Declare at least one command or view. Match every ID exactly in the code. A language server can live alongside them.

For a [language server](language-servers.md), [theme, snippet or file association pack](packs.md) without a script, omit `main`, `commands`, `views` and `permissions`. Quack reads the declarations from the manifest.

## Files and imports

Keep your implementation under `src/` and use relative imports for your own files. Import the editor API from `"quack"` and test helpers from `"quack/test"` in tests. The host has no Node.js, DOM, npm packages, `Intl` or global `fetch`. If a small library runs in that environment, include its source and license.

## Keep the types current

Run `quack-ext types .` after updating Quack to refresh `.quack/`. Edit your manifest and source files directly. The next refresh replaces the generated SDK files.

Use [manifest fields](api/manifest.md) for all constraints, [permissions](permissions.md) for access and [publishing](publishing.md#listing-details) for icons, categories and screenshots.
