# Publishing an extension

You can share a Git URL directly or list your extension in the [Quack directory](https://quackeditor.com/extensions/). Keep the source in your own repository.

## Prepare a release

1. Put [quack.json](manifest.md) at the root. Pick a stable publisher ID, a short description and a three-part `version`.
2. Run `quack-ext types .`, `quack-ext check .` and `quack-ext test .`. [Load the folder](getting-started.md#try-it-in-quack) and try the release locally.
3. Commit the manifest, TypeScript sources and assets. Leave out `node_modules`. Quack builds from the files you publish. `.quack/` holds editor types and the schema.
4. Push to GitHub. Both starters include a release workflow. If you prefer to publish by hand, remove `.github/workflows/release.yml` and [tag the commit yourself](#manual-releases).

If the extension declares [WebViews](webviews.md), include the built HTML in the published commit. Keep its scripts and styles inline. The registry collects files directly from Git and does not run your frontend build.

## Automatic releases

Projects created with `quack-ext new` or the [GitHub template](https://github.com/QuackEditor/quack-ext-template) include the same workflow. To add it to an existing project, copy [release.yml](https://github.com/QuackEditor/quack-ext-template/blob/main/.github/workflows/release.yml) to `.github/workflows/release.yml`. It uses the repository's built-in GitHub token. Leave Actions enabled and allow the workflow to write repository contents.

Replace the `example.` publisher in `quack.json` and choose your first version, such as `0.1.0`. Commit a change like `feat: count words`. On pull requests and pushes to your default branch, the workflow builds `quack-ext` from Quack's `main` branch and runs `check` and `test`. Only a passing default branch build can publish a GitHub release.

The first release uses the manifest version. After that, the workflow looks at commits since the highest stable tag and picks the largest increase.

| Commit message | From `0.1.2` |
| --- | --- |
| `fix: handle empty files`, `perf: reduce allocations` or `revert: restore sorting` | `0.1.3` |
| `feat(menu): add a command`, `fix!: change the output` or a `BREAKING CHANGE:` footer | `0.2.0` |
| Only documentation, tests, CI or other changes without a release prefix | No release |

Use the prefix in the final commit message when squash merging. A higher version set in the manifest takes precedence on the next release. When the workflow needs to update `quack.json`, it commits the tested version to the default branch and tags that same commit. Folder and direct Git installs then show the published version. Branch rules must allow the workflow to push the version commit. If another push gets there first, the workflow leaves the newer commits in place and the next run checks them.

To retry a failed build, run **Release** from the Actions tab on your default branch. The workflow checks for an existing tag before publishing again. Listing a repository in the directory still requires a [submission](#submit-to-the-directory).

## Manual releases

Set `version` in `quack.json` and push the matching commit. For version `1.2.0`, tag that commit with `git tag v1.2.0` and run `git push origin v1.2.0`.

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

Use a PNG or JPEG under 4 MiB for each file, up to three screenshots. For sharp previews, capture at 2× scale with a long edge of up to 2400 pixels. The generator resizes and re-encodes images. Missing metadata falls back to repository owner, license, description and topics. The API number describes compatibility. Put documentation in a root README.md of at most 64 KiB. Quack displays Markdown headings, lists, tables, quotes, code, emphasis and web links. The editor and website show the screenshots listed in `quack.json` as a small gallery above the README. Use `![Description](assets/sidebar.jpg)` to show the same image or additional images inline. Standalone `<img>` tags also work in listing READMEs.

## Submit to the directory

1. Make your GitHub repository public. [Submit the GitHub URL](https://github.com/QuackEditor/extensions/issues/new?template=submit.yml). The automated check posts a link to its result. On success, the summary links to a prefilled pull request entry. You or a maintainer can open it.
2. The registry checks the entry on the pull request. Once the pull request merges into `main`, the next successful build publishes the listing.

For a direct pull request, add `entries/publisher.name.json`, with the filename matching the manifest ID. Use the [entry schema](https://github.com/QuackEditor/extensions/blob/main/entry.schema.json).

```json
{"repository":"https://github.com/owner/extension"}
```

## Release updates

The check selects the highest stable numeric tag such as `v1.10.0` or `1.10.0`. Set `version` to the same number in the tagged manifest. Update by publishing a higher tag.

Both starters include [notify.yml](https://github.com/QuackEditor/quack-ext-template/blob/main/.github/workflows/notify.yml). Copy it alongside `release.yml` to upgrade an existing project. GitHub signs a short-lived identity token for the notification job. You do not need to configure secrets. The job sends the extension ID and signed identity to Quack's notification service. Only a repository already approved in the directory can trigger a build. Submitting a new extension still requires manual review.

Scheduled tag checks cover projects without the workflow and missed notifications. GitHub can delay scheduled runs. A daily build also refreshes metadata and untagged repositories.

After publication, the registry waits for the new index to be available, then requests a website build. The website and editor catalog update together. Quack also checks for changed indexes and guides on a schedule.

For repositories without releases, add an optional `commit` with the full 40-character starting SHA to keep the listing stable until the first tag. Without either, the build resolves the default branch. The generated index always records an exact commit.

Keep your ID and repository address. A new identity starts without the old grants and logins. If an update requests different permissions, tell people why and expect another approval prompt.
