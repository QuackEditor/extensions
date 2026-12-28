# Build a Quack extension

Quack comes with a little word counter you can build on. Run `quack-ext new duckling` to get its TypeScript source and tests.

[Try Count Words in Quack →](getting-started.md)

## First steps

- [Getting started](getting-started.md) Create and run Count Words in a local project.
- [Manifest](manifest.md) Give an extension its name, entry point and commands.
- [Permissions](permissions.md) Ask for exactly the access your feature needs.

## Inside the editor

- [Commands](commands.md) Register an action, bind a shortcut and ask a question.
- [Project commands](project-commands.md) Search files, inspect tabs and collect results in an editable draft.
- [On-demand tools](on-demand.md) Add context menus, multi-select prompts, reports and edit previews with API 4.
- [Themes, snippets and file associations](packs.md) Publish a pack with only a manifest.
- [Documents](documents.md) Read drafts, work with selections and make undoable edits.
- [Views and pages](views-and-pages.md) Build a sidebar and open a Markdown page.
- [Inline hint providers](inline-hints.md) Suggest code at the caret and test it against a draft with API 6.
- [WebViews and interactive programs](webviews.md) Move a live page between the sidebar and a tab with API 7.
- [Storage](storage.md) Remember a preference across windows and restarts.

## Outside the editor

- [Networking](networking.md) Read a web service and handle failed requests.
- [Accounts](accounts.md) Sign in and confirm writes without handling tokens.
- [Git](git.md) Inspect a branch, check out a review and preview a push.
- [Tools](tools.md) Run programs, report problems, test code and format drafts.
- [Language servers](language-servers.md) Add language support with a single JSON file.

## Test and publish

- [Testing](testing.md) Exercise commands and views with a fake editor.
- [Publishing](publishing.md) Share a Git URL, list your extension and release updates.
- [Troubleshooting](troubleshooting.md) Find logs and recover from common errors.

## API reference

The reference follows the latest stable SDK. For newer builds, see the [API levels](manifest.md#identity-and-versions), [inline hints](inline-hints.md) and [WebView API](webviews.md).

- [Quack API](api/quack.md) Commands, views, documents, project files, services and UI.
- [Command context](api/context.md) Methods available during a command or view action.
- [Types and errors](api/types.md) Data shapes, error codes, icons and editor command names.
- [Manifest fields](api/manifest.md) Every field and constraint in the manifest schema.
- [Host globals](api/globals.md) Cancellation, logging and timers.
- [Test API](api/test.md) Assertions, fixtures, actions and recorded calls.
