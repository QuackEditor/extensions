# Your first extension

Build **Count Words**, a command that counts words in the current draft. You can try it before writing any code.

## Find the tools

[Install Quack](https://quackeditor.com/). The `quack-ext` helper ships beside `quack`. On macOS look in `/Applications/Quack.app/Contents/MacOS`. The deb and rpm packages put it in `/usr/lib/quack`. Use the full path if your shell cannot find it.

Quack can build TypeScript extensions out of the box. Node.js and a package manager are optional. A local or global `tsc` adds static type checking.

## Create the project

Run these commands where you want Quack to create a new folder.

```sh
quack-ext new duckling
cd duckling
quack-ext check .
quack-ext test .
```

You should see three passing tests. They cover a document, an empty editor and extra spaces between words. If the check reports **Types not checked**, the build succeeded without a TypeScript compiler. [Enable type checking](testing.md#check-the-build) before shipping.

| File | What to change |
| --- | --- |
| `quack.json` | The name, command title and requested permissions |
| `src/main.ts` | How the command talks to the editor |
| `src/words.ts` | The word counting function |
| `src/main.test.ts` | Examples of the behavior you expect |
| `tsconfig.json` and `.quack/` | Editor setup, generated declarations and schema |
| `.github/workflows/release.yml` | [Automatic checks and releases](publishing.md#automatic-releases) on GitHub |
| `AGENTS.md` | Project instructions for coding assistants |

## Try it in Quack

1. Open a local project. Make a file called `notes.txt` in the root. Type `one two three`.
2. Open the command palette, choose **Extensions: Load Folder** and select the **duckling** folder containing `quack.json`.
3. Return to `notes.txt`, run **Count Words** from the palette and allow the extension to read open documents.
4. Look for **3 words in notes.txt**. Add a fourth word without saving and run the command again.

The new count includes your unsaved word. [Documents](documents.md) explains when to read the editor and when to read the file on disk.

## How it works

The manifest declares `count`. The matching registration in `src/main.ts` tells Quack what to do when you run it.

```ts
import { commands, documents, ui } from "quack"
import { countWords } from "./words"

export function activate(): void {
  commands.register("count", {
    async run({ signal }) {
      const doc = await documents.active()
      if (!doc) {
        await ui.notify("Open a file first", "warning")
        return
      }
      const { text } = await documents.read(doc.path, { signal })
      await ui.notify(`${countWords(text)} words in ${doc.path}`)
    },
  })
}
```

## Make it yours

Change `"Open a file first"` to `"Choose a text file to count"`. Save, run `quack-ext test .` and choose **Extensions: Reload** in Quack. Close the document and run the command to see the new warning.

For a bigger change, [add a shortcut](commands.md#shortcuts) or turn the result into a [sidebar view](views-and-pages.md). The [template repository](https://github.com/QuackEditor/quack-ext-template#examples) has more examples with tests.
