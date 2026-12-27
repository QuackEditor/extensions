# Quack Extensions

[Browse extensions](https://quackeditor.com/extensions/) · [Submit a repository](https://github.com/QuackEditor/extensions/issues/new?template=submit.yml) · [Download registry.json](https://quackeditor.com/extensions/registry.json)

Authors keep their code in their own Git repositories. This project publishes a searchable index. Quack downloads the selected commit straight from its author. **Extensions run third-party code.** Review the source and permissions before installing. Inclusion carries no security guarantee.

## Publish an extension

1. Put [Quack's manifest](https://github.com/QuackEditor/Quack/blob/main/docs/extensions.md) at the root of your public repository as `quack.json`. Check your own extension with `quack-ext check .`. Keep your publisher ID stable.
2. [Submit the GitHub URL](https://github.com/QuackEditor/extensions/issues/new?template=submit.yml). The automated check posts a link to its result. On success, the summary links to a prefilled pull request entry. You or a maintainer can open it.
3. The registry checks the entry on the pull request. Once the pull request merges into `main`, the next successful build publishes the listing.

For a direct pull request, add `entries/publisher.name.json`, with the filename matching the manifest ID. Use the [entry schema](entry.schema.json).

```json
{"repository":"https://github.com/owner/extension"}
```

The check selects the highest stable numeric tag such as `v1.10.0` or `1.10.0`. Set `version` to the same number in the tagged manifest. Update by publishing a higher tag.

Every five minutes a scheduled job compares the current index with the highest stable tag and commit of each listed extension. A change triggers validation and publication. Quack checks for a new index every five minutes and publishes the website and editor catalog together. GitHub may delay scheduled jobs. No per-extension workflow or extra token is required. The daily build also refreshes metadata and untagged repositories.

For repositories without releases, add an optional `commit` with the full 40-character starting SHA to keep the listing stable until the first tag. Without either, the build resolves the default branch. The generated index always records an exact commit.

### Listing information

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

## Review and delisting

* Require **Validate registry** to pass before merging into `main`. Maintainers decide when to merge. No separate approval is required. Review changes to the generator and workflows separately from submissions.
* The collector reads repository metadata, Git trees and selected blobs through the GitHub API. It never checks out an extension, installs dependencies from it, or runs its build, tests or code. A read-only job validates submissions. Separate jobs post issue results and deploy Pages.
* Look for spoofed publisher IDs, repository transfers, unsafe commands and surprising privileges. Keep the existing repository for a given ID. Check the commit recorded in the build. Report suspected compromise privately to maintainers before disclosing details.
* For an urgent removal, replace the entry with `{"delisted":true}` and merge the change. The next publication removes the listing and reserves its ID. Run **Quack Extensions directory** in Quack to refresh the website immediately. Otherwise it refreshes every four hours. Online editors pick this up on refresh. Offline copies can be stale. Notify affected users to disable and uninstall the extension. The registry cannot delete local code or revoke a direct Git URL.

## Registry format 1

Quack reads the official [JSON index](https://quackeditor.com/extensions/registry.json). It searches locally and never calls the GitHub API for discovery.

```json
{
  "format": 1,
  "extensions": [{
    "id": "pond.tools", "name": "Pond Tools", "version": "1.2.0", "api": 1,
    "description": "Navigate the pond.", "author": "Pond Tools",
    "categories": ["Navigation"], "license": "MIT",
    "repository": "https://git.example.org/pond/tools.git",
    "commit": "0123456789abcdef0123456789abcdef01234567",
    "issues": "https://git.example.org/pond/tools/issues",
    "tag": "v1.2.0", "stars": 12, "readme": "Setup", "readmeMarkdown": "## Setup"
  }],
  "delisted": ["pond.obsolete"]
}
```

* `format` and `extensions` are required. The required entry fields are `id`, `name`, `version`, `api`, `repository` and `commit`. Use a unique lowercase publisher ID and numeric three-part version. Keep metadata on one line. The README may contain line breaks. URLs must use HTTPS and a plain path without credentials, redirects, escapes, query or fragment.
* `readmeMarkdown` contains the original UTF-8 source of the root `README.md` at the listed commit, up to 64 KiB. Quack and the website parse it with the same Markdown renderer. Relative links point to that commit. The `readme` field provides plain text for older clients. An extensionless `README` supplies only plain text.
* Optional `icon` and `screenshots` in the **index** contain a lowercase SHA-256 digest and an array of digests respectively. Serve each PNG at `images/<digest>.png` relative to the index. Keep it within 1200 × 1200 and 2 MiB.
* Optional `screenshots2x` maps each screenshot digest with a higher-resolution variant to that variant’s digest. The directory uses these PNGs on high-density displays and links to them at full size. Keep each within 2400 × 2400 and 2 MiB.
* Limit the index to 8 MiB and 5,000 IDs, including optional `delisted` IDs. An ID can appear only once, including delistings. Changing a listing cannot change an installed repository.

## Build and fork

Use Python 3.10+ and the Go version from Quack's go.mod. From this checkout, with Quack in a sibling folder named `Quack`, run the following commands.

```sh
(cd ../Quack && go build -o ../extensions/quack-registry ./cmd/quack-registry)
python3 -m unittest test_registry
python3 registry.py
./quack-registry validate < public/registry.json
```

Set `GITHUB_TOKEN` to a read-only token for larger builds. Normal validation fails on a bad entry. Publication uses `--publish` to omit unavailable, archived or invalid repositories with a warning. A widespread lookup failure leaves the previous deployment in place. The scheduled job retries. Enable GitHub Actions as the Pages source on a fork. The workflow publishes only the generated `public/` artifact. No service or database is required.
