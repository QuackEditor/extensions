# Themes, snippets and file associations

An API 3 pack can contain just `quack.json`. Omit either `themes` or `snippets` to publish one kind. The two pickers read the manifest without starting extension code or asking for project access.

```json
{
  "id": "example.lagoon",
  "name": "Lagoon",
  "version": "1.0.0",
  "api": 3,
  "themes": {
    "lagoon": {
      "name": "Lagoon",
      "base": "Nord",
      "colors": {
        "bg": "#19232D",
        "pane": "#141D26",
        "function": "#7ADFCF"
      }
    }
  },
  "snippets": {
    "*": { "Note": "NOTE: ${1:description}$0" },
    "sql": { "Select": "SELECT ${1:*}\nFROM ${2:table}$0" }
  }
}
```

Run `quack-ext check . --json` in the folder. Choose **Extensions: Load Folder** in Quack, then **Extensions: Reload** after edits. Keep the manifest within 64 KiB, excluding the value of `themes`. The whole file including themes must fit in 512 KiB.

## Choose a palette

Use **Settings > Appearance > Installed themes** to try a palette. Installing a pack only adds choices. A user who selects your theme follows its installed colors across updates. Keep the key stable when renaming a theme. Removing that key or uninstalling its pack restores Quack. A failed read keeps the last working palette. Other windows refresh when they next scan extensions.

Quack 0.41.0 and later accept up to 512 themes. Earlier releases with theme support accept up to 32 themes and 64 KiB for the entire manifest.

Each theme needs a display name, a built-in base (`Quack`, `Monokai`, `Nord` or `Daylight`) and at least one `#RRGGBB` override. Unspecified colors come from the base. Keys are case sensitive. You can reuse a color or use pure black.

| Area | Color keys |
|---|---|
| Surfaces | `bg`, `pane`, `top`, `border`, `hover`, `active`, `lineBG`, `selection` |
| Text and syntax | `fg`, `dim`, `muted`, `blue`, `teal`, `purple`, `green`, `gold`, `red`, `function` |
| Matches and scrollbar | `match`, `searchHit`, `thumb` |
| Changes | `gitNew`, `gitChanged`, `incoming` |

## Expand a template

Open a SQL file and choose **Insert Snippet**. Select **Select · example.lagoon**, type a column and press **Tab** to fill the table. Use **Shift+Tab** to go back. `$0` marks the final caret.

Use `*` for all files or a lowercase extension without the dot. A file-specific entry overrides the same name under `*` in the same pack. Quack appends the extension ID to distinguish packages. A user's `snippets.json` entry with the same name or picker label takes precedence.

Use `ctx.insertSnippet("SELECT ${1:*} FROM ${2:table}$0")` in a [command](project-commands.md) to generate a template dynamically. This needs document edit access. Both paths use one caret or selection, adapt tabs and newlines to the file, and accept up to 1,000 fields and 64 KiB after indentation.

## Associate file extensions

An API 4 pack can map unfamiliar suffixes to [built-in syntax names](api/manifest.md#fileassociations). This complete `quack.json` needs no entry point or permissions.

```json
{
  "id": "example.templates",
  "name": "Templates",
  "version": "1.0.0",
  "api": 4,
  "fileAssociations": { ".templ": "html", ".note": "markdown" }
}
```

Use up to 100 lowercase suffixes including the dot. Matching ignores case and uses the last suffix. The first loaded pack wins a conflict and Quack reports the duplicate. Reloading or removing a pack updates open documents. Associations select an existing syntax and leave language servers alone.
