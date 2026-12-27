# Publishing an extension

You can share a Git URL directly or list your extension in the [Quack directory](https://quackeditor.com/extensions/). Keep the source in your own repository.

## Prepare a release

1. Put [quack.json](manifest.md) at the root. Pick a stable publisher ID, a short description and a three-part `version`.
2. Run `quack-ext types .`, `quack-ext check .` and `quack-ext test .`. [Load the folder](getting-started.md#try-it-in-quack) and try the release locally.
3. Commit the manifest, TypeScript sources and assets. Leave out `node_modules`. Quack builds from the files you publish. `.quack/` holds editor types and the schema.
4. Push your release commit. For version `1.2.0`, tag that commit with `git tag v1.2.0` and run `git push origin v1.2.0`.

## Share a Git URL

Send the repository address to someone who can access it. They can choose **Extensions: Install from Git** and paste the address. Direct installs use the default branch, so keep unfinished changes on another branch.

## Listing details

The generator reads the existing manifest, including `id`, `name`, `description`, `version` and `api`. Here are the optional listing fields.

```json
{
  "author": "Pond Tools",
  "license": "MIT",
  "categories": ["Git", "Review"],
  "icon": "assets/icon.png",
  "screenshots": ["assets/sidebar.jpg"]
}
```

Use a PNG or JPEG under 4 MiB for each file, up to six screenshots. For sharp previews, capture at 2× scale with a long edge of up to 2400 pixels. The generator resizes and re-encodes images. Missing metadata falls back to repository owner, license, description and topics. The API number describes compatibility. Put documentation in a root README.md of at most 64 KiB. Quack displays Markdown headings, lists, tables, quotes, code, emphasis and web links. The editor and website ignore embedded HTML and show only declared screenshots.

## Submit to the directory

1. Make your GitHub repository public. [Submit the GitHub URL](https://github.com/QuackEditor/extensions/issues/new?template=submit.yml). The automated check posts a link to its result. On success, the summary links to a prefilled pull request entry. You or a maintainer can open it.
2. The registry checks the entry on the pull request. Once the pull request merges into `main`, the next successful build publishes the listing.

For a direct pull request, add `entries/publisher.name.json`, with the filename matching the manifest ID. Use the [entry schema](https://github.com/QuackEditor/extensions/blob/main/entry.schema.json).

```json
{"repository":"https://github.com/owner/extension"}
```

## Release updates

The check selects the highest stable numeric tag such as `v1.10.0` or `1.10.0`. Set `version` to the same number in the tagged manifest. Update by publishing a higher tag.

Every five minutes a scheduled job compares the current index with the highest stable tag and commit of each listed extension. A change triggers validation and publication. Quack checks for a new index every five minutes and publishes the website and editor catalog together. GitHub may delay scheduled jobs. No per-extension workflow or extra token is required. The daily build also refreshes metadata and untagged repositories.

For repositories without releases, add an optional `commit` with the full 40-character starting SHA to keep the listing stable until the first tag. Without either, the build resolves the default branch. The generated index always records an exact commit.

Keep your ID and repository address. A new identity starts without the old grants and logins. If an update requests different permissions, tell people why and expect another approval prompt.
